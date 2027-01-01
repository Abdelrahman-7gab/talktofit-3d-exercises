"""Equipment that fits itself to a movement: pads touch the skin, cables and levers end in the hands."""
import numpy as np
from body import V, X, Y, Z, unit, rot
from flow import skin_part, SIDES
from gym import Piece, places
from shapes import Mesh, rounded_box, placed, beam, tube, lathe, ball, torus, plate, STEEL, RUBBER, DARK, PAD, FRAME

ROPE, BAND, STRAP, WOOD, BLUE = 0x4A4F57, 0xD9A441, 0x2B2F36, 0xC9A67B, 0x6F93B8
UP = V(0, 1, 0)
yaw_ = lambda a: rot(Y, a)

class Gear:
    """Fixed things are placed by the good form. Moving things follow `live`, which is another form of the exercise when a mistake is built."""
    def __init__(self, b, Ms, Ws, bars, live=None):
        self.b, self.M, self.W, self.bars, self.S = b, Ms, Ws, bars, b.h / 1.82; self.n = len(Ms); self.mesh = Mesh(); self.fixed, self.moving, self.ends = [], [], []; self.J = b.rig.joints
        self.live = live or (Ms, Ws, bars); self.pieces, self.rigid, self.ways, self.towers = [], [], [], []; self.water = None; self.piece = None      # piece: the bench of the body, if it is a finished model
    def over(self, f):
        """f(i) for every key of the live form."""
        old = self.M, self.W, self.bars, self.n; self.M, self.W, self.bars = self.live; self.n = len(self.M)
        try: return [f(i) for i in range(self.n)]
        finally: self.M, self.W, self.bars, self.n = old
    # --- what the body does
    def skin(self, names, every=None, step=3):
        p = skin_part(self.b, (names,) if isinstance(names, str) else names, step); return np.concatenate([p.pose(self.M[i]) for i in range(0, self.n, every or max(1, self.n // 12))])
    def at(self, name, i=0): return self.W[i][name]
    def grip(self, k, i): return self.W[i]['grip' + k]
    def across(self, k, i): return self.M[i][self.J.index('grip' + k)][:, :3] @ X
    def mid(self, i): return (self.grip('L', i) + self.grip('R', i)) / 2
    def bone(self, name, p, i): return self.M[i][self.J.index(name)] @ np.append(p, 1)
    def limb(self, k, f, off=0., i=0, bone='shin'):
        """Point on the shin or thigh, f of the way down, `off` in front of the bone."""
        a, c = ('knee', 'ankle') if bone == 'shin' else ('hip', 'knee'); w = self.W[i]; return w[a + k] * (1 - f) + w[c + k] * f + self.M[i][self.J.index(bone + k)][:, :3] @ Z * off
    def sole(self, k, i, up=0., fwd=.0): F = self.M[i][self.J.index('foot' + k)][:, :3]; return self.W[i]['ankle' + k] + F @ V(0, -self.b.p['ankle' + k][1] - up, .06 + fwd)
    # --- fixed things
    def box(self, c, size, color=FRAME, r=.012): rounded_box(self.mesh, c, size, r, color, 3)
    def beam(self, a, b, w=.05, d=None, color=FRAME): np.linalg.norm(np.asarray(b, float) - np.asarray(a, float)) > .004 and beam(self.mesh, a, b, w, d or w, color)
    def tube(self, a, b, r=.016, color=STEEL): tube(self.mesh, a, b, r, color)
    def slab(self, c, n, size, color=PAD, r=.028, x=X):
        """Pad with its top face centred on c, looking along n. size: width, length, thickness."""
        n = unit(np.asarray(n, float)); x = unit(x - n * (x @ n)); w, l, t = size
        placed(self.mesh, np.stack([x, n, np.cross(x, n)], 1), np.asarray(c, float) - n * t / 2, lambda m: rounded_box(m, [0, 0, 0], [w, t, l], r, color))
    def pad(self, names, n, size=(.3, .5, .07), slide=0., sideways=0., press=.008, color=PAD, x=X, centre=None):
        """Pad that touches the skin of `names` from the side opposite to n. Returns the middle of its face."""
        n = unit(np.asarray(n, float)); q = self.skin(names); d = np.sort(q @ n)[max(2, len(q) // 400)] + press; x = unit(x - n * (x @ n)); z = np.cross(x, n)
        near = q[q @ n < d + .05]; c = near.mean(0) if centre is None else np.asarray(centre, float)
        c = n * d + z * (c @ z + slide) + x * ((c @ x if x is not X else 0) + sideways); self.slab(c, n, size, color, x=x); return c
    def feet(self, c, z0, z1, wide=.5):
        """Legs of a bench under a pad."""
        for z in (z0, z1): self.beam([c[0], .03, z], [c[0], c[1] - .06, z], .06); self.box([c[0], .025, z], [wide, .05, .06])
        self.beam([c[0], .10, z0], [c[0], .10, z1], .045)
    def flat_bench(self, length=1.22, slide=0, names=('pelvis', 'chest'), wide=.30):
        if self.piece: return self.rest_on()[0]
        c = self.pad(names, UP, (wide, length, .08), slide); L = length / 2 - .16; self.beam(c - V(0, .10, L), c - V(0, .10, -L), .06, .05); self.feet(c, c[2] - L, c[2] + L); return c
    def rest_on(self):
        """The finished bench: middles of the faces of its back and seat pads."""
        P = self.piece; self.place(P); s = P.spot('back|^pad', 'uphol'); q = P.spots('seat', 'uphol'); a = P.face(s, UP + .01 * Z)[0]; return a, P.face(max(q, key=lambda t: t['area']), UP)[0] if q else a
    def bench(self, rack=True):
        """Bench under a body that lies along it at any slope, with a seat when it is upright, and uprights for the bar."""
        if self.piece: return self.rest_on()[0]
        n = self.M[0][1][:, :3] @ Z; n = unit(n * V(0, 1, 1)); flat = n[1] > .985; h = self.at('hips'); t = np.cross(X, n)      # t: towards the head
        if flat: c = self.flat_bench()
        else:
            c = self.pad(('chest',), n, (.30, .82, .08), centre=self.at('waist') + self.M[0][1][:, :3] @ Y * .20); down = n[2] > 0; a, z = c - n * .11, c - n * .11 + t * .30
            if down: s = self.pad(('pelvis',), UP, (.30, .34, .08), centre=h + V(0, 0, .06)); self.beam([0, .03, s[2]], [0, s[1] - .07, s[2]], .06); self.beam([0, s[1] - .10, s[2]], a - t * .25, .05)
            else: s = c; f = c - t * .55; self.beam([0, .03, f[2]], [0, f[1] - .06, f[2]], .06); r = (self.at('ankleL') + self.at('ankleR')) / 2; r = r + V(0, .09, .06); self.tube([-.20, r[1], r[2]], [.20, r[1], r[2]], .045, PAD); self.beam([0, f[1] - .08, f[2]], [0, r[1], r[2] + .03], .045); s = f
            self.beam(a - t * .34, a + t * .34, .06); self.beam([0, .03, z[2]], z, .06); self.beam([0, .03, z[2]], [0, .03, s[2]], .05); [self.box([0, .025, q], [.5, .05, .06]) for q in (z[2], s[2])]
        if rack:
            i = int(np.argmax(self.bars[:, 1])); b = self.bars[i]; z = b[2] - .20
            for x in (-.54, .54): self.beam([x, 0, z], [x, b[1] - .02, z], .06); self.box([x, .025, z + .1], [.07, .05, .60]); self.box([x, b[1] - .115, z + .055], [.05, .03, .08], DARK); self.box([x, b[1] - .09, z + .09], [.05, .06, .014], DARK)
            self.beam([-.54, .16, z], [.54, .16, z], .05)
        return c
    def seat(self, size=(.34, .36, .07), names=('pelvis', 'thigh'), slide=0): return self.pad(names, UP, size, slide)
    def post(self, c, z=None):
        """Column under a point down to a foot on the floor."""
        self.beam([c[0], .03, c[2]], [c[0], c[1] - .05, c[2]], .07); self.box([c[0], .025, c[2]], [.5, .05, .07]); self.box([c[0], .025, c[2]], [.07, .05, .6])
    def place(self, piece, skip=(), cables=True, **drive):
        """Puts a machine into the room. drive: {sweep: f(i) or the values for all keys}"""
        way = {k: (self.over(f) if callable(f) else f) for k, f in drive.items()}; n = len(self.live[0]); at = lambda i: {k: v[i] for k, v in way.items()}
        for g, q in enumerate(piece.d['groups']):
            if g in skip: continue
            M = [piece.group(g, **at(i)) for i in range(n)]
            if q['still'] or max(np.abs(m - M[0]).max() for m in M) < 1e-5 and not way: self.pieces.append([q['mesh'], *places(M[:1])[0]])
            else: self.rigid.append(q['mesh']); self.ways.append(places(M))
        for j in range(len(piece.d['cables']) if cables else 0): self.line([piece.cable(j, **at(i)) for i in range(n)], piece.d['cables'][j]['sweeps'], way)
        return way
    def carry(self, mesh, f):
        """A machine part that goes where f(i) -> (turn, position) says."""
        self.rigid.append(mesh); self.ways.append(places(self.over(lambda i: (lambda R, t: np.concatenate([R, t[:, None]], 1))(*f(i)))))
    def line(self, L, sweeps=(), way=()):
        """A cable through corners that may move."""
        L = np.array(L); moves = [any(np.abs(sweeps[k][:, j] - sweeps[k][0, j]).max() > 1e-4 for k in way) for j in range(L.shape[1])] if way else np.abs(L - L[0]).max((0, 2)) > 1e-4
        for j in range(L.shape[1] - 1):
            if np.linalg.norm(L[0, j + 1] - L[0, j]) < .004 and not (moves[j] or moves[j + 1]): continue
            if moves[j] or moves[j + 1]: self.moving.append([0, .007, .007, DARK]); self.ends.append(np.concatenate([L[:, j], L[:, j + 1]], 1))
            else: tube(self.mesh, L[0, j], L[0, j + 1], .0035, DARK)
    def tower(self, z, y=2.0, x=0, wide=.26, height=2.15, stack=True, back=-1, turn=None, up=False):
        """Cable column with its pulley at x, y, z. back: on which side of the pulley it stands. Its stack rises as far as the cable is pulled out,
        or with the largest lever of the machine when no cable leaves it. up: a lever that begins with the weight lifted."""
        p = V(x, y, z); self.towers.append(dict(p=p, turn=(0 if back < 0 else 180) if turn is None else turn, up=up, to=None, mark=len(self.moving))); self.pulley = p; return p
    def side_tower(self, x, y=2.0, z=0, **kw):
        """Cable column to the left or right of the body, its pulley at x."""
        return self.tower(z, y, x, turn=-90 if x > 0 else 90)
    def finish(self):
        """Builds the cable columns, now that it is known what hangs on them."""
        for t in self.towers:
            p, turn = t['p'], t['turn']; face = rot(Y, turn); n = len(self.live[0]); k_ = .86; hinge, out = V(0, 1.84023, .22987) * k_, V(0, 0, .142) * k_
            if t['to'] is None:      # a lever moves the stack
                far = max((np.ptp(e[:, 3 * h:3 * h + 3], axis=0).max(), j, h) for j, e in enumerate(self.ends) for h in (0, 1)); e = self.ends[far[1]][:, 3 * far[2]:3 * far[2] + 3]; ref = self.good.setdefault(('lever', len(self.pieces)), (far[1], far[2], e[0].copy(), np.linalg.norm(e - e[0], axis=1).max())) if self.good is not None else None
                if ref: e, e0, top = self.ends[ref[0]][:, 3 * ref[1]:3 * ref[1] + 3], ref[2], ref[3]
                else: e0, top = e[0], np.linalg.norm(e - e[0], axis=1).max()
                d = np.linalg.norm(e - e0, axis=1) / top; lift = .30 * np.clip(1 - d if t['up'] else d, 0, 1.3); q = Piece('cable-column', p - face @ V(0, p[1], .10), turn); self.place(q, (2, 3, 4, 5), False, pull=lift / (.618745 * k_)); continue
            to = np.array(self.over(t['to'])); d = (to - p) @ face; yw = np.degrees(np.arctan2(d[:, 0], np.maximum(d[:, 2], .02))); mid = self.keep(('yaw', len(self.pieces)), lambda: float(np.clip((yw.min() + yw.max()) / 2, -88, 88)))
            o = p - face @ (hinge * V(1, 0, 1) + yaw_(mid) @ out) - V(0, p[1], 0); y = max(p[1], .225); dy = y - hinge[1]; yw = np.clip(yw, -88, 88)
            exit_ = np.array([o + face @ (hinge + V(0, dy, 0) + yaw_(a) @ out) for a in yw]); L = np.linalg.norm(to - exit_, axis=1); L0 = self.keep(('rope', len(self.pieces)), lambda: float(L.min())); top = self.keep(('top', len(self.pieces)), lambda: float(max(L.max() - L0, .1))); lift = np.clip((L - L0) / 2 * min(1, .98 / top), 0, .53)
            q = Piece('cable-column', o, turn); g = q.d['groups']; self.pieces.append([g[0]['mesh'], *places([q.group(0)])[0]]); c = q.group(3); c[:, 3] += V(0, dy, 0); self.pieces.append([g[3]['mesh'], *places([c])[0]])
            self.rigid.append(g[1]['mesh']); self.ways.append(places([q.group(1) + np.pad(V(0, h, 0)[:, None], ((0, 0), (3, 0))) for h in lift]))
            head = [np.concatenate([face @ yaw_(a), (o + face @ (hinge + V(0, dy, 0) - yaw_(a) @ hinge))[:, None]], 1) for a in yw]; self.rigid.append(g[2]['mesh']); self.ways.append(places(head))
            self.moving.append([0, .007, .007, DARK]); self.ends.append(np.concatenate([exit_, to], 1))
            c = q.d['cables'][0]; k0 = int(np.argmax(c['rest'][:, 1] > 2.6 * k_)); up_, hd = c['sweeps']['pull'], c['sweeps']['height']; rest = c['rest'].copy(); rides = np.abs(hd[0] - hd[-1])[:, 1] > .5; rest[rides, 1] = c['rest'][rides, 1] + dy; low = np.abs(up_[0] - up_[-1])[:, 1] > .05
            self.line([[o + face @ (r + V(0, h if m else 0, 0)) for r, m in list(zip(rest, low))[max(0, k0 - 1):]] for h in lift])
    def keep(self, key, make):
        """A value of the good form, also when a mistake is built."""
        if self.good is None: self.good = {}
        if key not in self.good: self.good[key] = make()
        return self.good[key]
    good = None
    def cuff(self, k, bone='ankle'):
        self.move(0, .125 if bone == 'ankle' else .09, .125 if bone == 'ankle' else .09, STRAP, lambda i: self.limb(k, .84, 0, i), lambda i: self.limb(k, .97, 0, i)); return lambda i: self.limb(k, .92, 0, i)
    def mat(self, z0, z1, wide=.62): self.box([0, -.004, (z0 + z1) / 2], [wide, .012, abs(z1 - z0)], BLUE, .005)
    # --- moving things
    def move(self, shape, w, d, color, a, b):
        self.moving.append([shape, w, d, color]); self.ends.append(np.array(self.over(lambda i: np.concatenate([a(i), b(i)]))))
    def fix(self, shape, w, d, color, a, b): self.fixed.append([shape, w, d, color, *map(float, a), *map(float, b)])
    def rod(self, a, b, r=.014, color=STEEL): self.move(0, 2 * r, 2 * r, color, a, b)
    def cable(self, a, b, r=.0035):
        for t in self.towers:
            for p, q in ((a, b), (b, a)):
                if not callable(p) and np.allclose(p, t['p'], atol=1e-6): t['to'] = q if callable(q) else (lambda i: q); return
        a0 = a if callable(a) else (lambda i: a); b0 = b if callable(b) else (lambda i: b); self.move(0, 2 * r, 2 * r, DARK, a0, b0)
    def stretch(self, a, b, w=.022, color=BAND): a0 = a if callable(a) else (lambda i: a); b0 = b if callable(b) else (lambda i: b); self.move(1, w, .006, color, a0, b0)
    def lay(self, p, d, names, half, r, axis=X, press=.006):
        """The middle of a round bar or pad that lies on the skin: from p it is moved along d until it no longer goes into the body."""
        q = skin_part(self.b, names, 1); ax = unit(np.asarray(axis, float))
        def at(i):
            c = np.asarray(p(i), float); e = np.asarray(d(i) if callable(d) else d, float); e = unit(e - ax * (e @ ax)); v = q.pose(self.M[i]) - c; side = v @ np.cross(ax, e); k = (abs(v @ ax) < half) & (abs(side) < r)
            return c + e * max(0., float(np.sort(v[k] @ e + np.sqrt(r * r - side[k] ** 2))[-4:].min() - press)) if k.sum() > 4 else c
        return at
    def loop(self, bone, f, w=.045, color=BAND, n=14, gap=.006):
        """A band pulled tight around both legs, f of the way down the bone: three cords side by side."""
        q = [skin_part(self.b, (bone + k,), 1) for k in 'LR']
        def ring(i, off):
            l, r = (self.limb(k, f, 0, i, bone) for k in 'LR'); u = unit(r - l); m = sum(self.limb(k, 1, 0, i, bone) - self.limb(k, 0, 0, i, bone) for k in 'LR'); m = unit(m - u * (m @ u)); t = np.cross(m, u); c = (l + r) / 2
            v = np.concatenate([w[np.linalg.norm(w - e, axis=1) < .125] for x, e in zip(q, (l, r)) for w in (x.pose(self.M[i]),)]) - c; v = v[abs(v @ m - off) < .012]; c = c + m * off; P = sorted(map(tuple, np.stack([v @ u, v @ t], 1).round(5))); hull = []
            for run in (P, P[::-1]):
                h = []
                for p in run:
                    while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
                    h.append(p)
                hull += h[:-1]
            H = np.array(hull); H = H + gap * H / np.linalg.norm(H, axis=1)[:, None]; H = np.roll(H, -int(H[:, 0].argmax()), 0); H = np.concatenate([H, H[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]); a = np.linspace(0, s[-1], n + 1)
            return c + np.interp(a, s, H[:, 0])[:, None] * u + np.interp(a, s, H[:, 1])[:, None] * t
        for off in (-w / 3, 0, w / 3):
            R = np.array(self.over(lambda i: ring(i, off)))
            for j in range(n): self.moving.append([0, w / 3, w / 3, color]); self.ends.append(np.concatenate([R[:, j], R[:, j + 1]], 1))
    def underfoot(self, k, w=.03):
        """A band under the foot. Returns the outer edge of the sole, where it goes up."""
        s = -1 if k == 'L' else 1; e = lambda t: (lambda i: self.sole(k, i, .004, .01) + V(t * s * .056, 0, 0)); self.stretch(e(-1), e(1), w); return e(1)
    def wrap(self, a, b, out, w=.022, color=BAND, n=10, gap=.006):
        """A band from a to b that lies on the skin where the straight way would go through the body. out: the side it gives way to."""
        a0 = a if callable(a) else (lambda i: a); b0 = b if callable(b) else (lambda i: b); t = np.linspace(0, 1, 4 * n + 1); parts = [skin_part(self.b, q, 2) for q in (('pelvis', 'chest'), ('thighL',), ('thighR',), ('shinL',), ('shinR',), ('footL',), ('footR',), ('head', 'neck'), ('fore0L', 'fore1L', 'fore2L'), ('fore0R', 'fore1R', 'fore2R'), ('upperL',), ('upperR',))]
        def way(i):
            p, q = a0(i), b0(i); L = np.linalg.norm(q - p); u = (q - p) / L; o = np.asarray(out(i) if callable(out) else out, float); e = unit(o - u * (o @ u)); f = np.cross(u, e); push = np.zeros(len(t))
            for part in parts:
                v = part.pose(self.M[i]) - p; at, y, x = v @ u, v @ e, v @ f; k = abs(x) < .16; at, y, x = at[k], y[k], x[k]
                for j in range(1, len(t) - 1):
                    m = abs(at - t[j] * L) < .022
                    if m.sum() < 5: continue
                    c = m & (abs(x) < w / 2 + .018)
                    if c.any() and x[m].min() < 0 < x[m].max() and y[m].min() < 0 and y[c].max() + gap > 0: push[j] = max(push[j], y[c].max() + gap)
            hull = [0]      # pulled tight over what is in the way
            for j in range(1, len(t)):
                while len(hull) > 1 and (push[hull[-1]] - push[hull[-2]]) * (t[j] - t[hull[-2]]) <= (push[j] - push[hull[-2]]) * (t[hull[-1]] - t[hull[-2]]): hull.pop()
                hull.append(j)
            return p, q, e, np.interp(t[::4], t[hull], push[hull])
        ways = self.over(way); H = np.array([z[3] for z in ways]); wide = np.max([H[np.clip(np.arange(len(H)) + d, 0, len(H) - 1)] for d in (-2, -1, 0, 1, 2)], 0); soft_ = wide.copy()
        for _ in range(3): soft_[1:-1] = (soft_[:-2] + 2 * soft_[1:-1] + soft_[2:]) / 4
        H = np.maximum(H, soft_); P = np.array([p + (q - p) * t[::4, None] + e * h[:, None] for (p, q, e, _), h in zip(ways, H)])
        for j in range(n): self.moving.append([1, w, .006, color]); self.ends.append(np.concatenate([P[:, j], P[:, j + 1]], 1))
    def roller(self, f, off, sides='LR', r=.045, bone='shin', out=.10, inn=None):
        """Round pad across the legs. Returns its middle."""
        at = self.lay(lambda i: np.mean([self.limb(k, f, 0, i, bone) for k in sides], 0), lambda i: self.M[i][self.J.index(bone + sides[0])][:, :3] @ Z * np.sign(off), tuple(b + k for k in sides for b in ((bone, 'foot') if bone == 'shin' else (bone,))), .3, r, press=.010)
        lo = lambda i: at(i) * V(0, 1, 1) + V(min(self.limb(k, f, off, i, bone)[0] for k in sides) - out, 0, 0); hi = lambda i: at(i) * V(0, 1, 1) + V(max(self.limb(k, f, off, i, bone)[0] for k in sides) + out, 0, 0)
        self.rod(lo, hi, r, PAD); return at
    def lever(self, a, b, x=.26, w=.04):
        """Machine arm in the plane at x, from the axle a to the moving point b."""
        a0 = a if callable(a) else (lambda i: a); f = lambda p: V(x, p[1], p[2]); self.move(1, w, w, FRAME, lambda i: f(a0(i)), lambda i: f(b(i))); self.rod(lambda i: f(b(i)), lambda i: b(i) * V(1, 1, 1), .012, STEEL); c = f(a0(0)); lathe(self.mesh, c - V(.03, 0, 0), X, [(0, 0), (0, .04), (.06, .04), (.06, 0)], DARK, 24)
    def plate_on(self, c, d=.40, w=.04, axis=X): plate(self.mesh, c, axis, d, w)
    def handles(self, k='LR', r=.015):
        for q in k: a = self.across(q, 0); self.tube(self.grip(q, 0) - a * .07, self.grip(q, 0) + a * .07, r, RUBBER)
    def handle(self, k, half=.062, color=RUBBER, r=.015): self.rod(lambda i: self.grip(k, i) - self.across(k, i) * half, lambda i: self.grip(k, i) + self.across(k, i) * half, r, color)
    def bar(self, more=.07, r=.0135, color=STEEL):
        """Straight bar through both fists."""
        d = lambda i: unit(self.grip('R', i) - self.grip('L', i)); self.rod(lambda i: self.grip('L', i) - d(i) * more, lambda i: self.grip('R', i) + d(i) * more, r, color)
    def d_handle(self, k, to):
        """Single handle with straps that meet towards `to`. Returns the point where the cable is clipped."""
        self.handle(k); t = to if callable(to) else (lambda i: to); clip = lambda i: self.grip(k, i) + unit(t(i) - self.grip(k, i)) * .12
        for s in (-1, 1): self.move(1, .02, .006, STRAP, lambda i, s=s: self.grip(k, i) + self.across(k, i) * s * .058, clip)
        return clip
    def rope(self, to, knot=.16):
        t = to if callable(to) else (lambda i: to); clip = lambda i: self.mid(i) + unit(t(i) - self.mid(i)) * knot
        for k in 'LR':
            self.rod(clip, lambda i, k=k: self.grip(k, i), .0135, ROPE); end = lambda i, k=k: self.grip(k, i) + (self.grip(k, i) - clip(i)) * (.075 / max(.05, np.linalg.norm(self.grip(k, i) - clip(i))))
            self.rod(lambda i, k=k: self.grip(k, i), end, .0135, ROPE); self.move(2, .042, .042, ROPE, lambda i, e=end: e(i) - V(0, .021, 0), lambda i, e=end: e(i) + V(0, .021, 0))
        return clip
    def arrays(self):
        head = {}; arr = {}
        if self.moving: arr['goodParts'] = np.stack(self.ends, 1).astype('<f4')
        if self.moving or self.fixed: head['parts'] = [[float(x) if j else int(x) for j, x in enumerate(p[:3])] + [int(p[3])] + p[4:] for p in self.moving + self.fixed]
        if self.pieces: head['pieces'] = [[p[0], *[round(float(x), 5) for x in p[1:]]] for p in self.pieces]
        if self.water is not None: head['water'] = round(float(self.water), 4)
        if self.rigid: head['rigid'] = self.rigid; arr['goodRigid'] = np.stack(self.ways, 1).astype('<f4')
        return head, arr
    def shift(self, dz):
        for p in self.pieces: p[3] += dz
        for w in self.ways: w[:, 2] += dz
        self.fixed = [p[:4] + [p[4], p[5], p[6] + dz, p[7], p[8], p[9] + dz] for p in self.fixed]
        for e in self.ends: e[:, [2, 5]] += dz
        for v in self.mesh.v: v[:, 2] += dz
