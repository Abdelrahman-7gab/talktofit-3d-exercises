"""Exercises as key poses. Each key names a few angles and places; everything between is solved per frame.

Directions are (out, up, forward) and are mirrored for the other side. Lengths are for a 1.82 m body and scale with height.
A name with L or R at the end sets one side only. L is negative x, the right hand of the body.

Trunk   lean, bend (chest on pelvis), side, twist, pside, pturn, turn, nod, look, tilt (head to the side)
Root    bal: height from `drop` (share of height below standing), weight over the feet
        fix: hips at `hip`      pin: a named point stays at `pin`      rest: the lowest skin of `on` lies at `floor`
        sit: the skin lies against the pads of a machine. sit=[(names of the skin, f(sw, p) -> point on the pad, way out of it)], or a point of the body
             that is held at a value: (name, f -> point, direction). still=True keeps the hips of the first pose
Ground  ground=[(part, name, which, height)]: `name` is changed on every body until the lowest skin of the part is at this height, see `ground`
Legs    plant: fw half width (share of height), fo toes out, fz forward, fy up, fp heel up (+) or toes up (-), kn knee direction
        follow: ankle at ft (out, up, forward) from the hips, knee towards kn, the foot in line with the shin
        on: the foot is on a machine. step(k, sw, p) gives the middle of the sole, the way out of the plate, and where the toes point
        fk: hf hip bend, ha out, hr knee outwards, kb knee bend, ap toes down, ar toes out
Arms    fk: u upper arm, el where the point of the elbow looks, eb elbow bend, tw forearm (0 palm up, 90 thumb up, 180 palm down), wr wrist
        ik: h place of the fist from the shoulder, th thumb end, el
        bar: bar (up, forward), gw half grip (share of height), th, el
        hang: straight arms down to a bar, bz forward of the shoulder, never inside the legs
        mix: like ik, but where fl is 1 the hand is at the place hw in the room (with palm=True lying flat on the floor)
        on: the hand is on a machine. hold(k, sw, p) gives the place of the fist and the direction of the thumb, in metres of the room
        own: own_arm(flow, k, sd, shoulder, p, axes) gives the place of the grip joint, the turn of the hand as a function of the forearm, and the direction of the elbow
        rail: how far a bar on rails moves forward for every metre up
        flat: open hand on the floor at h (out, up, forward), hy fingers inwards
"""
import numpy as np
from body import V, X, Y, Z, unit, pitch, yaw, roll, rot, ease, around, two_bone, turn, cross, length

SIDES = ((-1, 'L'), (1, 'R'))
SIDED = dict(u=(.14, -1, .03), el=(.3, 0, -1), eb=9, tw=85, wr=0, h=(0, -.6, .1), th=(-1, 0, 0), hy=0, sh=(0, 0, 0),
             fw=.072, fo=9, fz=0, fy=0, fp=0, kn=(.12, 0, 1), hf=0, ha=2, hr=0, kb=5, ap=0, ar=0, ft=(.12, -.8, 0), hw=(.19, 0, .3), fl=0, sw=0)
ONE = dict(lean=0, bend=0, side=0, twist=0, pside=0, pturn=0, turn=0, nod=0, look=0, tilt=0, drop=.004, hip=(0, 0, 0), bar=(0, 0), gw=.14, bz=.0, pin=(0, 0, 0), floor=0)
AIM = {'u', 'el', 'th', 'kn'}
FLIP = ('side', 'twist', 'pside', 'pturn', 'turn', 'look', 'tilt')

def spread(key):
    """Both sides by name."""
    out = {}
    for n, v in key.items():
        if n in SIDED: out[n + 'L'] = out[n + 'R'] = v
    out.update({n: v for n, v in key.items() if n not in SIDED}); return out

def mirror(key):
    key = spread(key); out = {}
    for n, v in key.items():
        if n[-1] in 'LR' and n[:-1] in SIDED: out[n[:-1] + ('R' if n[-1] == 'L' else 'L')] = v
        elif n in FLIP: out[n] = -v
        elif n in ('hip', 'pin') and v is not None: out[n] = (-v[0], v[1], v[2])
        else: out[n] = v
    return out

def slerp(a, b, t):
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); c = np.clip(a @ b, -1, 1); w = np.arccos(c)
    if w < 1e-4: return a
    if w > np.pi - .02: b = unit(b + V(.03, .02, .05)); w = np.arccos(np.clip(a @ b, -1, 1))
    return (np.sin((1 - t) * w) * a + np.sin(t * w) * b) / np.sin(w)

REP = (.05, .42, .49, .94)           # leave the start, reach the end, leave it, back
LOWER = (.05, .50, .55, .92)         # for lifts that begin with the way down

def frames(base, keys, times, n, flow=False, stepping=False, lift=.09, box=False):
    """Full parameters for n poses of one loop. keys[0] is also the end."""
    full = [{**{k + s: v for k, v in SIDED.items() for s in 'LR'}, **ONE, **spread(base), **spread(k)} for k in keys]
    names = full[0].keys(); out = []
    for i in range(n):
        t = i / n
        if flow:      # through all keys without a stop
            m = len(keys); T = list(times) if times else [j / m for j in range(m)]; T = T + [1.]
            j = max(q for q in range(m) if T[q] <= t + 1e-9); a, b = T[j], T[j + 1]; s = (t - a) / (b - a); p = {}
            K = [full[(j + d) % m] for d in (-1, 0, 1, 2)]
            for q in names:
                c = [np.asarray(k[q], float) for k in K]
                if q[:-1] in AIM: c = [unit(x) for x in c]
                p[q] = .5 * (2 * c[1] + (c[2] - c[0]) * s + (2 * c[0] - 5 * c[1] + 4 * c[2] - c[3]) * s * s + (3 * c[1] - c[0] - 3 * c[2] + c[3]) * s ** 3)
                if q[:-1] == 'hw': p[q][1] = max(p[q][1], min(c[1][1], c[2][1]))
                if q[:-1] == 'fy': p[q] = np.maximum(p[q], min(c[1], c[2]))
            out.append(p); continue
        T = times; a = None
        for (t0, k0), (t1, k1) in zip(T, T[1:]):
            if t0 <= t <= t1: x = (t - t0) / (t1 - t0) if t1 > t0 else 1.; s0 = float(ease(x)); a, b = full[k0], full[k1]; break
        p = {}
        for q in names:
            s = s0
            if stepping:      # out: the foot lands before the body sinks. back: the body rises first
                out_ = b['drop'] >= a['drop']; foot = q[:-1] in ('fz', 'fw', 'fy', 'fp', 'fo'); s = float(ease(x / .62) if foot else ease((x - .16) / .84)) if out_ else float(ease((x - .30) / .70) if foot else ease(x / .86))
            if q[:-1] in ('fz', 'fw', 'fy') and abs(b['fy' + q[-1]] - a['fy' + q[-1]]) > .1 and box:      # onto a box: up first, then over it. down: off it first
                up = b['fy' + q[-1]] > a['fy' + q[-1]]; first = (q[:-1] == 'fy') == up; s = float(ease(min(1, x / .66)) if first else ease(max(0, (x - .34) / .66)))
            if q[:-1] in AIM: p[q] = slerp(a[q], b[q], s)
            else: u, y = np.asarray(a[q], float), np.asarray(b[q], float); p[q] = u + (y - u) * s
        for k in 'LR':        # a foot that travels is lifted
            d = abs(b['fz' + k] - a['fz' + k]) + 1.8 * abs(b['fw' + k] - a['fw' + k])
            if d > .05:
                g = (p['fz' + k] + 1.8 * p['fw' + k] - a['fz' + k] - 1.8 * a['fw' + k]) / (b['fz' + k] + 1.8 * b['fw' + k] - a['fz' + k] - 1.8 * a['fw' + k] or 1) if abs(b['fz' + k] + 1.8 * b['fw' + k] - a['fz' + k] - 1.8 * a['fw' + k]) > .02 else s0
                p['fy' + k] = p['fy' + k] + min(lift, .16 * d + .02) * np.sin(np.pi * np.clip(g, 0, 1)) ** 1.2
        out.append(p)
    return out

def blend(A, B, t):
    """Between two rotations."""
    if t <= 0: return A
    if t >= 1: return B
    R = B @ A.T; w = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if w < 1e-5: return B
    return rot(unit(V(R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1])), np.degrees(w) * t) @ A

def probe(meshes, step=.035, most=260, near=None):
    """Points all over the things that are held: list of (vertices, triangles)."""
    from gym import spread
    q = np.concatenate([spread(v, i.reshape(-1, 3), step) for v, i in meshes])
    if near is not None: q = q[np.linalg.norm(q * V(1, 0, 0), axis=1) < near]
    return q[np.random.default_rng(1).permutation(len(q))[:most]] if len(q) > most else q

def rep(times=REP): a, b, c, d = times; return [(0, 0), (a, 0), (b, 1), (c, 1), (d, 0), (1, 0)]

import fast

class Part:
    """Some vertices of the skin, posed quickly."""
    def __init__(self, rig, verts):
        keep = np.isin(rig.owner, verts); index = np.full(len(rig.spans), -1); index[verts] = np.arange(len(verts))
        self.owner, self.bones, self.bind, self.n = index[rig.owner[keep]], rig.bones[keep], rig.bind[keep], len(verts)
    def pose(self, M):
        return fast.skin(M, self.owner, self.bones, self.bind, self.n)

def skin_part(b, names, step=3):
    cache = b.__dict__.setdefault('parts', {}); key = (tuple(names), step)
    if key not in cache:
        J = b.rig.joints; own = b.rig.weight.argmax(1); m = np.array([any(J[o].startswith(n) for n in names) for o in range(len(J))])
        cache[key] = Part(b.rig, np.nonzero(m[own])[0][::step])
    return cache[key]

def chest_front(b, y):
    """How far the chest stands out in front of the shoulder joints, y above them."""
    q = b.rig.rest; own = b.rig.weight.argmax(1) == b.rig.joints.index('chest'); s = b.p['shoulderR']; m = own & (abs(q[:, 1] - s[1] - y) < .014) & (abs(q[:, 0]) < .10); return q[m, 2].max() - s[2]

def settle(b, spec):
    """fit={key: (point, height)}: the drop of that key is found so that the point is at the height (in m, not scaled)."""
    fit = spec['modes'].get('fit')
    if not fit: return spec
    keys = [dict(k) for k in spec['keys']]
    for j, (name, y) in fit.items():
        one = {**spec, 'keys': [keys[j]], 'times': [0], 'flow': True, 'modes': {**{k: v for k, v in spec['modes'].items() if k != 'fit'}}}; d = keys[j].get('drop', .1)
        for _ in range(8):
            one['keys'][0]['drop'] = d; f = Flow(b, one, 1); M, w, q = f.run(); h = f.point(name, w[0], M[0], w[0]['pose'])[1]
            if abs(h - y) < 5e-4: break
            d += (h - y) / b.h
        keys[j]['drop'] = d
    return {**spec, 'keys': keys}

def ground(b, spec):
    """ground=[(part, name, which, height)]: the value of that name (its place `which` for a direction or a point) is found in every key so that the lowest
    skin of the part is at the height, in m, whatever the build of the body. A fifth entry names the only keys it is for: a mistake may leave the floor there."""
    wanted = spec['modes'].get('ground')
    if not wanted: return spec
    keys = [dict(k) for k in spec['keys']]; modes = {k: v for k, v in spec['modes'].items() if k != 'ground'}
    for part, name, which, y, *only in wanted:
        for j in (only[0] if only else range(len(keys))):
            all_ = {**spec['base'], **keys[j]}; names = [name] if name in all_ or name + 'L' not in all_ else [name + 'L', name + 'R']; start = all_.get(names[0], 0)
            put = lambda v: v if which is None else tuple(v if n == which else x for n, x in enumerate(start)); skin = skin_part(b, (part,), 1)
            def height(v): keys[j].update({n: put(v) for n in names}); return skin.pose(Flow(b, {**spec, 'keys': [keys[j]], 'times': [0], 'flow': True, 'modes': modes}, 1).run()[0][0])[:, 1].min() - y
            v0 = start if which is None else start[which]; h0 = height(v0)
            if abs(h0) < 4e-3: continue
            v1 = v0 + (2. if which is None else .04); h1 = height(v1)
            for _ in range(8):
                if abs(h1) < 5e-4 or abs(h1 - h0) < 1e-6: break
                v0, h0, v1 = v1, h1, v1 - h1 * (v1 - v0) / (h1 - h0); h1 = height(v1)
            assert abs(h1) < 3e-3, f'{part} does not reach the floor by {name}: {h1 * 1000:.0f} mm'
    return {**spec, 'keys': keys}

def cup_arm(f, k, sd, sh, p, A):
    """h: how far the hand is from the midline (in metres: the handle is between the palms, whatever the width of the shoulders), then up and forward from the shoulder."""
    out, up, fwd = p['h' + k]; at = sh + A @ V(0, up * f.S, fwd * f.S); at[0] = sd * out; d = at - sh; d[1:] *= min(1, np.sqrt(max(.01, (.97 * (f.b.arm + np.linalg.norm(f.b.grip[k]))) ** 2 - d[0] ** 2)) / max(.01, np.linalg.norm(d[1:])))
    return sh + d, around(k, unit(A @ (V(*p['th' + k]) * V(sd, 1, 1))), f.b), unit(A @ (V(*p['el' + k]) * V(sd, 1, 1)))

# How a hand sits in its own joint, for the open hands and for the fists (body.p['gripR..']).
OPEN = np.array([[.93478, .35300, .03960], [.35522, -.92896, -.10420], [0, .11147, -.99377]]); FIST = np.array([[-.94386, .32889, -.03104], [-.33035, -.93968, .08869], [0, .09397, .99558]])

def hold(finger, palm, at, on=(0, .03, .05), rest=OPEN, lap=False, woman=None):
    """Both hands on one thing that turns with them (arm='own', own_arm=hold(..)). The thing has its own axes: y is the key `th`, x is across the body, z is forwards.
    finger, palm: where the fingers point and the palm faces, for a hand that hangs beside the body as in the body's own pose (there the fingers point about 20 degrees outwards: `rest`).
    at: the point of the thing that the hand on the +x side (gripR) touches, on: the point of that hand, in the same pose, that touches it. woman: the same as `at` for her smaller hands, where that matters.
    The key h is the place of the thing from the middle between the shoulders (lap: from the hips, in the room), its first number is not used. `.place(R, t)` turns a mesh in the axes of the thing into one that gripR holds."""
    f = unit(V(*finger)); n = V(*palm); n = unit(n - f * (n @ f)); H = np.stack([cross(-f, n), -f, n], 1); joint = V(*at) - H @ V(*on); hers = V(*(woman or at)) - H @ V(*on); flip = np.diag([-1., 1, 1])
    def arm(w, k, sd, sh, p, A):
        b = w.b; th = V(*p['th' + k]) * V(0, 1, 1); x, y = A[:, 0], A @ (unit(th) if th @ th > 1e-8 else V(0, 1, 0)); D = np.stack([x, y, cross(x, y)], 1); m = np.eye(3) if sd > 0 else flip
        d = (w.seat if lap else w.mid) + (V(0, *p['h' + k][1:]) if lap else A @ V(0, *p['h' + k][1:])) * w.S - sh + D @ (m @ (hers if b.sex == 'female' else joint)); Q = D @ m @ H @ rest @ m @ b.p['gripR' + k].T; hand = Q @ b.grip[k]; d = d - hand; far = b.arm * .985; a = x * (d @ x); r = d - a      # the wrist is what the arm has to reach
        d = a + r * min(1, np.sqrt(max(.01, far ** 2 - a @ a)) / max(.01, np.linalg.norm(r))) + hand
        return sh + d, lambda axis: Q, unit(A @ (V(*p['el' + k]) * V(sd, 1, 1)))
    arm.both = True; arm.place = lambda R=np.eye(3), t=(0, 0, 0): (rest.T @ H.T @ R, rest.T @ H.T @ (V(*t) - joint)); return arm

TRAY = hold((0.569, 0.806, 0.167), (-0.802, 0.588, -0.108), (0.075, 0.007, -0.0), (0, 0, .050))         # both hands around the upper end of a dumbbell, at its two sides, so that the forearms pass the lower end
DIAMOND = hold((.10, .14, -.98), (0, 1, .14), (.074, 0, .004), (0, 0, .050))      # palms up under the end of it, thumbs to each other, fingers away: overhead and behind the head
ENDS = hold((.060, -.272, .960), (-.400, -.888, -.226), (.144, .072, .007), (0, 0, .050), lap=True)      # over the two ends of a dumbbell that lies on the hips
BELL = hold((-.024, -.230, .973), (-.980, -.185, -.067), (.106, .023, .008), (0, 0, .050), lap=True)
BALL = hold((.112, .408, .906), (-.982, .184, .038), (.147, .008, .001), (0, 0, .050))
FISTS = hold((0, 0, 1), (-1, 0, 0), (.058, 0, 0), (0, 0, 0), FIST, woman=(.041, 0, 0))      # empty fists that rest against each other

class Flow:
    """One exercise on one body."""
    def __init__(self, b, spec, n):
        if spec['modes'].get('real'):      # these are in metres of the room, whatever the size of the body
            real = lambda k: {q: tuple(x / (b.h / 1.82) for x in v) if isinstance(v, tuple) else v / (b.h if q in ('gw', 'fw', 'drop') else b.h / 1.82) if q in spec['modes']['real'] else v for q, v in k.items()} if any(q in spec['modes']['real'] for q in k) else k
            fixed = lambda k: {q: (real({q: v})[q] if q in spec['modes']['real'] else v) for q, v in k.items()}; spec = {**spec, 'base': fixed(spec['base']), 'keys': [fixed(k) for k in spec['keys']]}
        if 'own' in spec['modes']: spec = {**spec, 'base': {**spec['base'], **spec['modes']['own'](b.h / 1.82)}}      # what depends on the size of the body
        self.heads = {k: spec['base'].get('hd' + k, spec['base'].get('hd')) for k in 'LR'}; spec = {**spec, 'base': {k: v for k, v in spec['base'].items() if k[:2] != 'hd'}}
        spec = ground(b, settle(b, spec))
        if spec['modes'].get('barf') == 'press':      # a negative distance is measured from the skin of the chest
            S = b.h / 1.82; spec = {**spec, 'keys': [{**k, 'bar': (k['bar'][0], (chest_front(b, k['bar'][0] * S) + .0135) / S - k['bar'][1])} if 'bar' in k and k['bar'][1] < 0 else k for k in spec['keys']]}
        self.b, self.spec, self.n = b, spec, n; self.S = b.h / 1.82
        self.P = frames(spec['base'], spec['keys'], spec['times'], n, spec.get('flow'), spec['modes'].get('stepping', False), spec['modes'].get('lift', .09), spec['modes'].get('box', False))
        for i, p in enumerate(self.P): p.update(t=i / n, b=b, S=self.S)
        g = spec.get('modes', {}); self.arm = {k: 'head' if self.heads[k] else g.get('arm' + k, g.get('arm', 'fk')) for k in 'LR'}; self.leg = {k: g.get('leg' + k, g.get('leg', 'plant')) for k in 'LR'}
        self.root = g.get('root', 'bal'); self.af = g.get('af', 'w'); self.lf = g.get('lf', 'p'); self.load = g.get('load', .0); self.on = g.get('on', ('pelvis', 'thigh', 'chest'))
        self.hand = g.get('hand', 'sh'); self.clear = np.full(n, -9.); self.barf = g.get('barf', 'w'); self.g = g; self.push = None

    def trunk(self, p, i):
        P = yaw(p['turn']) @ pitch(p['lean']) @ roll(p['pside']) @ yaw(p['pturn'])
        C = P @ yaw(p['twist']) @ roll(p['side']) @ pitch(p['bend'] + .5 * np.sin(2 * np.pi * i / self.n))
        upright = C[1, 1]; share = .35 * np.clip(upright * 1.4, 0, 1)
        # Standing, the head stays a little more level than the chest.
        a = np.degrees(np.arctan2(C[2, 1], max(C[1, 1], 1e-3))) if upright > .1 else 0
        return P, C, C @ yaw(p['look']) @ roll(p['tilt']) @ pitch(p['nod'] - share * a)

    def shift(self, sd, u, C, extra):
        c = C.T @ u; elev = np.degrees(np.arccos(np.clip(-c[1], -1, 1))); up = ease((elev - 50) / 115)
        f = c[2]; s = V(-sd * .020 * up, .040 * up, .012 * max(0, f) * (1 - up) - .024 * max(0, -f))
        return s + V(sd * extra[0], extra[1], extra[2]) * self.S

    def pose(self, i, hips):
        b, p, S = self.b, self.P[i], self.S; P, C, H = self.trunk(p, i); g = lambda n, k: p[n + k]
        out = dict(hips=hips, pelvis=P, chest=C, head=H, feet={}, hands={}, shoulders={}); clear = None
        Yw = yaw(p['turn'])
        for sd, k in SIDES:
            if self.leg[k] == 'plant':
                F = Yw @ yaw(sd * g('fo', k)) @ pitch(g('fp', k)); x = sd * g('fw', k) * b.h
                key = (k, round(float(g('fo', k)), 2), round(float(g('fp', k)), 2), round(float(p['turn']), 2), g('fp', k) >= 0); c = b.__dict__.setdefault('stands', {})
                if key not in c:
                    a = b.stand(k, F, 0, 0)
                    if self.g.get('ball'): a = V(0, -(F @ (V(0, 0, b.ball[2]) - b.p['ankle' + k] * V(0, 1, 1)))[1], 0)      # on the edge of a step
                    ball = F @ V(0, 0, (b.ball[2] if g('fp', k) >= 0 else b.heel + .02) - b.p['ankle' + k][2]); c[key] = (a[1], ball)
                y, ball = c[key]; flat = V(0, 0, (b.ball[2] if g('fp', k) >= 0 else b.heel + .02) - b.p['ankleR'][2]); base = Yw @ (V(x, 0, b.p['ankleR'][2] + g('fz', k) * S))
                turnf = Yw @ yaw(sd * g('fo', k)) @ flat; ankle = V(base[0], y + g('fy', k) * S, base[2]) + (turnf - ball) * V(1, 0, 1)     # turns about the ball of the foot
                kn = g('kn', k); out['feet'][k] = (ankle, F, unit(Yw @ V(sd * kn[0], kn[1], kn[2])))
            elif self.leg[k] == 'on':
                at, up_, toes = self.g['step'](k, g('sw', k), p); up_ = unit(up_); toes = unit(toes - up_ * (toes @ up_)); F = np.stack([cross(up_, toes), up_, toes], 1) @ yaw(sd * g('fo', k)) @ pitch(g('fp', k)); kn = g('kn', k)
                out['feet'][k] = (at + F @ (b.p['ankle' + k] * V(0, 1, 1) - V(0, .003, .5 * (b.toe + b.heel))), F, unit(Yw @ V(sd * kn[0], kn[1], kn[2])))
            elif self.leg[k] == 'follow':       # ankle at ft from the hips, the foot follows the shin
                ft, kn = g('ft', k), g('kn', k); hip = hips + P @ (b.p['hip' + k] - b.p['hips']); ankle = hips + Yw @ (V(sd * ft[0], ft[1], ft[2]) * S); pole = unit(Yw @ V(sd * kn[0], kn[1], kn[2]))
                knee, _ = two_bone(hip, ankle, b.thigh, b.shin, pole); t, s = unit(knee - hip), unit(ankle - knee); c = float(np.clip(t @ s, -.9999, .9999)); front = unit(c * t - s); f2 = np.sqrt(1 - c * c) * t + c * front
                out['feet'][k] = (ankle, turn(b.p['ankle' + k] - b.p['knee' + k], Z, s, f2) @ yaw(sd * g('ar', k)) @ pitch(g('ap', k)), pole)
            elif self.leg[k] in ('ik', 'ikp'):       # foot at ft from the hips
                ft, kn = g('ft', k), g('kn', k); Yf = P if self.leg[k] == 'ikp' else Yw; out['feet'][k] = (hips + Yf @ (V(sd * ft[0], ft[1], ft[2]) * S), Yf @ yaw(sd * g('fo', k)) @ pitch(g('fp', k)), unit(Yf @ V(sd * kn[0], kn[1], kn[2])))
            else:
                R = P if self.lf == 'p' else Yw; hf, ha, hr, kb = (np.radians(g(n, k)) for n in ('hf', 'ha', 'hr', 'kb'))
                t = V(sd * np.sin(ha), -np.cos(hf) * np.cos(ha), np.sin(hf) * np.cos(ha)); front = pitch(-g('hf', k)) @ V(sd * np.sin(hr), 0, np.cos(hr)); front = unit(front - t * (front @ t))
                kb = max(kb, .035); s = np.cos(kb) * t - np.sin(kb) * front; f2 = np.sin(kb) * t + np.cos(kb) * front
                t, s, front, f2 = R @ t, R @ s, R @ front, R @ f2
                hip = hips + P @ (b.p['hip' + k] - b.p['hips']); F = turn(b.p['ankle' + k] - b.p['knee' + k], Z, s, f2) @ yaw(sd * g('ar', k)) @ pitch(g('ap', k))
                out['feet'][k] = (hip + t * b.thigh + s * b.shin, F, front)
        for sd, k in SIDES:
            if clear is None and self.clear[i] > -8: clear = self.clear[i] + self.leg_line(hips, out, self.high[i])
            waist = hips + P @ (b.p['waist'] - b.p['hips']); extra = g('sh', k); mode = self.arm[k]
            A = C if self.af == 'c' else Yw; m = lambda v: unit(A @ V(sd * v[0], v[1], v[2])); el = m(g('el', k)); sh0 = b.p['shoulder' + k] - b.p['waist']
            if mode == 'fk':
                u = m(g('u', k)); s = self.shift(sd, u, C, extra); sh = waist + C @ (sh0 + s); out['shoulders'][k] = s
                out['hands'][k] = self.fk(k, sd, sh, u, el, g('eb', k), g('tw', k), g('wr', k)); continue
            u = self.last.get((i, k)); s = (self.shift(sd, u, C, extra) if u is not None else V(0, 0, 0)) + self.girdle.get((i, k), 0); out['shoulders'][k] = s; sh = waist + C @ (sh0 + s)
            if mode == 'own': self.seat = hips; self.mid = waist + C @ V(0, *sh0[1:]); out['hands'][k] = self.g['own_arm'](self, k, sd, sh, p, A); continue
            if mode == 'on':
                at, th = self.g['hold'](k, g('sw', k), p); d = at - sh; far = (b.arm + np.linalg.norm(b.grip[k])) * .997; self.miss[i, k] = max(0, length(d) - far); out['hands'][k] = (sh + d * min(1, far / length(d)), around(k, unit(th), b), el); continue
            if mode == 'head':      # the palm lies on the side of the head, the fingers point back
                Q = H @ around(k, unit(V(0, -.76, -.65)), b)(unit(V(-sd * .30, .62, -.73))); out['hands'][k] = (waist + C @ (b.p['neck'] - b.p['waist']) + H @ (V(*self.heads[k]) * V(sd, 1, 1) * S), (lambda Q: lambda a: Q)(Q), el); continue
            if mode == 'flat':
                h = g('h', k); Q = around(k, V(-sd, 0, 0), b)(V(0, 0, 1)); Q = Yw @ yaw(sd * -g('hy', k)) @ Q; q0 = b.lay(k, Q, 0, 0)[1]
                x = Yw @ V(sd * h[0], 0, h[2]) * S; out['hands'][k] = (V(x[0], q0 + h[1] * S, x[2]), (lambda Q: lambda a: Q)(Q), el); continue
            if mode == 'mix':
                f_ = float(np.clip(g('fl', k), 0, 1)); reach = (b.arm + np.linalg.norm(b.grip[k])) * .97; d = A @ (V(*g('h', k)) * V(sd, 1, 1) * S); at = sh + d * min(1, reach / np.linalg.norm(d)); q = around(k, m(g('th', k)), b); w_ = g('hw', k); w_ = V(sd * w_[0], w_[1], w_[2]) * S
                if self.g.get('palm'):
                    Q = around(k, V(-sd, 0, 0), b)(V(0, 0, 1)); Q = yaw(sd * -g('hy', k)) @ Q; w_ = w_ + V(0, b.lay(k, Q, 0, 0)[1], 0); q = (lambda q, Q, f_: lambda a: blend(q(a), Q, f_))(q, Q, f_)
                at = at * (1 - f_) + w_ * f_; d = at - sh; far = reach - (.075 * S * f_ if self.g.get('palm') else 0)
                if f_ < .999: at = sh + d * min(1, far / np.linalg.norm(d)); at = V(at[0], max(at[1], min(w_[1], .06 * S)), at[2])
                out['hands'][k] = (at, q, el); continue
            th = m(g('th', k)); reach = (b.arm + np.linalg.norm(b.grip[k])) * .994
            if mode == 'ik':
                h = V(*g('h', k)) * V(sd, 1, 1) * S; h = h * min(1, self.g.get('far', .97) * reach / np.linalg.norm(h)) if self.hand == 'sh' else h; at = {'sh': lambda: sh + (A @ h), 'w': lambda: Yw @ h, 'hip': lambda: hips + Yw @ h}[self.hand](); d = at - sh; at = sh + d * min(1, self.g.get('far', .97) * reach / np.linalg.norm(d)) if self.g.get('soft') else at
            else:
                half = p['gw'] * b.h; mid = waist + C @ (V(0, *(sh0 + s)[1:]))
                if mode == 'bar':
                    y, z = p['bar'] * S; v = V(0, y, z); at = {'w': lambda: v, 'sh': lambda: mid + v, 'c': lambda: waist + C @ v, 'press': lambda: mid + C @ v, 'back': lambda: waist + C @ (self.rack(-1) + v), 'front': lambda: waist + C @ (self.rack(1) + v), 'front2': lambda: waist + C @ self.rack(1) + v, 'back2': lambda: waist + C @ self.rack(-1) + v, 'hips': lambda: hips + P @ (V(0, 0, self.lap()) + v)}[self.barf]() + Yw @ V(sd * half, 0, 0)
                    if self.g.get('zbar'):      # on rails: straight up from the lowest point
                        q = self.P[self.n // 2]; low = mid + C @ V(0, *(q['bar'] * S)); far = np.linalg.norm(at - mid - Yw @ V(sd * half, 0, 0) - (low - mid)); at = low + far * unit(V(0, 1, self.g.get('rail', 0))) + Yw @ V(sd * half, 0, 0)
                    elif self.g.get('rail') and self.root == 'fix':
                        if not i: self.rail0 = at[1]
                        at = at + V(0, 0, self.g['rail'] * (at[1] - self.rail0))
                    if self.g.get('shy') and clear is not None: at = V(at[0], at[1], max(at[2], clear))
                    if self.barf in ('press', 'sh', 'front2', 'back2'): d = at - sh; d1 = d * V(0, 1, 1); far = np.sqrt(max(.01, (.985 * reach) ** 2 - d[0] ** 2)); at = at - d1 * max(0, 1 - far / max(.01, np.linalg.norm(d1)))
                else:
                    dz = max(p['bz'] * S, clear - mid[2] if clear is not None else -9); dx = half - abs(sh[0]); reach *= 1 - .11 * (dx / reach) ** 2; at = V(sd * half, sh[1] - np.sqrt(max(.01, reach ** 2 - dx ** 2 - dz ** 2)), mid[2] + dz)
            q = around(k, th, b)
            if mode == 'bar' and self.barf in ('front', 'press'):      # a folded arm: the hand follows the forearm of an elbow that points at el
                d = np.linalg.norm(at - sh) / S; m_ = 1 - float(ease((d - .33) / .20)); fixed = unit(at - sh - el * b.upper)
                if m_ > 0 and self.barf == 'front': q = (lambda q, m_, fixed: lambda a: q(unit(a * (1 - m_) + fixed * m_)))(q, m_, fixed)
            out['hands'][k] = (at, q, el)
        if self.push is not None and getattr(self.g.get('own_arm'), 'both', False):      # one thing in both hands: they go the same way, as far as both arms reach
            v = self.push[i].mean(0); reach = {}
            for k in 'LR': at, q, _ = out['hands'][k]; sh = waist + C @ (b.p['shoulder' + k] - b.p['waist'] + out['shoulders'][k]); reach[k] = at - q(unit(at - sh)) @ b.grip[k] - sh
            far = {k: max(np.linalg.norm(d), .990 * b.arm) for k, d in reach.items()}; near = {k: min(np.linalg.norm(d), .38 * b.arm) for k, d in reach.items()}
            v = next((v * f for f in np.linspace(1, 0, 41) if all(near[k] - 1e-9 <= np.linalg.norm(d + v * f) <= far[k] + 1e-9 for k, d in reach.items())), v * 0)
            for k in 'LR': at, q, el = out['hands'][k]; out['hands'][k] = (at + v, q, el)
        elif self.push is not None:      # keep hands and weights out of the body
            for j, k in enumerate('LR'):
                v = self.push[i, j] * (1 - float(np.clip(g('fl', k), 0, 1)) if self.arm[k] == 'mix' and self.g.get('palm') else 1)      # a hand that is down on the floor stays there
                if self.arm[k] == 'flat' or not v.any(): continue
                at, q, el = out['hands'][k]; sh = waist + C @ (b.p['shoulder' + k] - b.p['waist'] + out['shoulders'][k]); g_ = q(unit(at - sh)) @ b.grip[k]; d0 = np.linalg.norm(at - g_ - sh); d = at + v - g_ - sh; d1 = np.linalg.norm(d)
                out['hands'][k] = (sh + d / d1 * np.clip(d1, min(d0, .38 * b.arm), max(d0, .990 * b.arm)) + g_, q, el)
        return out

    def leg_line(self, hips, pose, y):
        """How far forward the middle of the legs is at the height y."""
        z = []
        for k in 'LR':
            hip = hips + pose['pelvis'] @ (self.b.p['hip' + k] - self.b.p['hips']); an, _, pole = pose['feet'][k]; kn = two_bone(hip, an, self.b.thigh, self.b.shin, pole)[0]; z.append(np.interp(y, [an[1], max(kn[1], an[1] + .01), max(hip[1], kn[1] + .02)], [an[2], kn[2], hip[2]]))
        return sum(z) / 2

    def fk(self, k, sd, sh, u, el, eb, tw, wr):
        b = self.b; el = unit(el - u * (el @ u)); e = np.radians(max(eb, 3)); d = np.cos(e) * u - np.sin(e) * el; f = -np.sin(e) * u - np.cos(e) * el
        fa = b.p['wrist' + k] - b.p['elbow' + k]; a = unit(fa); F0 = turn(fa, Z, d, f)
        Q = F0 @ rot(a, tw * sd) @ rot(cross(a, Z), wr); wrist = sh + u * b.upper + d * b.fore
        return wrist + Q @ b.grip[k], (lambda Q: lambda axis: Q)(Q), el

    def rack(self, side):
        """Where a bar lies on the upper back (-1) or the front of the shoulders (1), from the waist."""
        b = self.b; c = b.__dict__.setdefault('racks', {})
        if side not in c:
            q = b.rig.rest; y = (.805 if side < 0 else .800) * b.h; m = (abs(q[:, 1] - y) < .015) & (abs(q[:, 0]) < .11 * b.h) & (abs(q[:, 0]) > (.0 if side < 0 else .06 * b.h)); z = q[m, 2]
            c[side] = V(0, y, (z.min() - .013) if side < 0 else (z.max() + .013)) - b.p['waist']
        return c[side]

    def lap(self):
        b = self.b
        if 'lap' not in b.__dict__: q = b.rig.rest; m = (abs(q[:, 1] - b.p['hips'][1] - .02) < .03) & (abs(q[:, 0]) < .12); b.lap = q[m, 2].max() - b.p['hips'][2] + .015
        return b.lap

    def foot_mid(self, pose):
        b = self.b; f = V(0, 0, .5 * (b.toe + b.heel) - .01 - b.p['ankleR'][2]); q = [pose['feet'][k][0] + pose['feet'][k][1] @ f for k in 'LR' if self.leg[k] == 'plant' and k in self.g.get('stand', 'LR')]
        return np.mean(q, 0) if q else V(0, 0, 0)

    def point(self, name, w, M, pose):
        b = self.b
        if callable(name): return name(self, w, M, pose)
        if name == 'hands': return (w['gripL'] + w['gripR']) / 2
        if name == 'elbows': return (w['elbowL'] + w['elbowR']) / 2
        if name == 'knees': return (w['kneeL'] + w['kneeR']) / 2
        if name == 'feet': return (w['ankleL'] + w['ankleR']) / 2
        if name == 'shoulders': return (w['shoulderL'] + w['shoulderR']) / 2
        if name == 'tips': return sum(pose['feet'][k][0] + pose['feet'][k][1] @ (V(0, .004, b.toe) - b.p['ankle' + k] * V(0, 1, 1)) for k in 'LR') / 2
        if name in ('ballL', 'ballR'): k = name[-1]; return pose['feet'][k][0] + pose['feet'][k][1] @ (V(0, .004, b.ball[2]) - b.p['ankle' + k] * V(0, 1, 1))
        if name == 'balls': return sum(pose['feet'][k][0] + pose['feet'][k][1] @ (V(0, .004, b.ball[2]) - b.p['ankle' + k] * V(0, 1, 1)) for k in 'LR') / 2
        if name in ('tipL', 'tipR'): k = name[-1]; return pose['feet'][k][0] + pose['feet'][k][1] @ (V(0, .004, b.toe) - b.p['ankle' + k] * V(0, 1, 1))
        if name == 'back': return w['waist'] + pose['chest'] @ (V(0, .775 * b.h, -.075 * b.h) - b.p['waist'])      # between the shoulder blades
        return w[name]

    def run(self):
        b, S, n = self.b, self.S, self.n; self.last = {}; self.girdle = {}; self.miss = {}; swing = getattr(self, 'swing', None); Ms, Ws, bars = [None] * n, [None] * n, [None] * n; hips = b.p['hips'].copy(); L = (b.thigh + b.shin) * .9985
        rounds = 7 if self.g.get('shy') or 'hang' in self.arm.values() and not self.g.get('free') else 1; self.high = [0.] * n
        for r in range(rounds):
            for i, p in enumerate(self.P):
                if self.root == 'fix': hips = V(*p['hip']) * S
                if self.root == 'sit' and not i and not r: hips = V(*p['hip'])
                elif self.root == 'high': hips = V(p['hip'][0] * S, b.p['hips'][1] - p['drop'] * b.h, b.p['hips'][2] + p['hip'][2] * S)
                elif self.root in ('bal', 'balx'): hips = V(hips[0] if self.root == 'balx' else p['hip'][0] * S, b.p['hips'][1] - p['drop'] * b.h, hips[2])
                for it in range(40):
                    pose = self.pose(i, hips); step = V(0, 0, 0)
                    if self.root in ('bal', 'balx', 'high'):      # never higher than the legs allow
                        for k in 'LR':
                            if self.leg[k] == 'plant' and k in self.g.get('stand', 'LR'):
                                hip = hips + pose['pelvis'] @ (b.p['hip' + k] - b.p['hips']); d = hip - pose['feet'][k][0]; far = np.hypot(d[0], d[2]); y = np.sqrt(max(.01, L * L - far * far))
                                if d[1] > y: hips = hips - V(0, d[1] - y, 0); pose = self.pose(i, hips)
                    if swing is not None: pose['swing'] = {k: float(swing[k][i]) for k in 'LR'}
                    M, w = b.solve(pose)
                    for k in 'LR': self.last[i, k] = unit(w['elbow' + k] - w['shoulder' + k])
                    if self.root in ('bal', 'balx'):
                        e = b.com(w, [(self.load / 2, w['gripL']), (self.load / 2, w['gripR'])]) - self.foot_mid(pose) - V(p['hip'][0], 0, p['hip'][2]) * S; step = V(-1.1 * e[0] if self.root == 'balx' else 0, 0, -1.1 * e[2])
                    elif self.root == 'pin':
                        q = self.point(self.g['at'], w, M, pose) - V(*p['pin']) * S; step = -q * V(*self.g.get('axes', (1, 1, 1)))
                    elif self.root == 'sit' and not (i and self.g.get('still', True)):
                        sw = (p['swL'] + p['swR']) / 2; step = V(0, 0, 0)
                        for name, f, *axis in self.g['sit']:
                            if axis: a = V(*axis[0]); step = step + a * ((f(sw, p) - self.point(name, w, M, pose) - step) @ a)
                            else:
                                c, a, *box = f(sw, p); q = skin_part(b, name, 4).pose(M)
                                if box:      # only the skin that is over the pad
                                    if 'thigh' in name: q = q[np.linalg.norm(q - w['hips'], axis=1) < .21 * S]      # the seat carries the buttocks, not the knees
                                    m = (np.abs((q - c) @ box[0]) < box[2]) & (np.abs((q - c) @ box[1]) < box[3]); q = q[m] if m.sum() > 12 else q
                                step = step - a * (np.partition((q - c) @ a, 3)[3] + step @ a + self.g.get('press', .010))
                    if 'zpin' in self.g:
                        q = self.point(self.g['zpin'], w, M, pose); step[2] = p['pin'][2] * S - q[2]
                        if self.g.get('rail'):
                            if not i: self.rail0 = q[1]
                            step[2] += self.g['rail'] * (q[1] - self.rail0)
                    if self.root == 'rest' or 'rest' in self.g:
                        low = skin_part(b, self.on, 4).pose(M)[:, 1].min() - p['floor'] * S + .004; step = step + V(0, -low, 0)
                        if self.root == 'rest':
                            if self.g.get('at'): q = self.point(self.g['at'], w, M, pose) - V(*p['pin']) * S; step = step - q * V(1, 0, 1)
                            else: step[0] += p['hip'][0] * S - hips[0]; step[2] += p['hip'][2] * S - hips[2]
                    more = 0
                    if self.root == 'fix' and it < 30:      # and the hips give way a little to a foot that stays down
                        for k in 'LR':
                            q = pose['feet'][k][0] - w['ankle' + k]
                            if self.leg[k] == 'plant' and np.linalg.norm(q) > 6e-4: step = step + q * .7
                    if np.abs(step).max() < 2e-3:      # the last centimetres of a reach come from the shoulder blade
                        for k in 'LR':
                            q = pose['chest'].T @ (pose['hands'][k][0] - w['grip' + k]); old = self.girdle.get((i, k), V(0, 0, 0)); new = old + q; far = np.linalg.norm(new)
                            if self.arm[k] != 'fk' and np.linalg.norm(q) > 6e-4 and far > 0: new = new * min(1, .030 * S / far); more = max(more, np.linalg.norm(new - old)); self.girdle[i, k] = new
                    if np.abs(step).max() < 4e-4 and it > 0 and more < 5e-4: break
                    hips = hips + step
                    if self.root == 'fix' and 'rest' not in self.g and it > 2: break
                Ms[i], Ws[i] = M, w; w['pose'] = pose; w['p'] = p; w['slack'] = max([w['slack']] + [self.miss.get((i, k), 0) for k in 'LR']); bars[i] = (w['gripL'] + w['gripR']) / 2
            if r < rounds - 1:
                part = skin_part(b, ('thigh', 'shin', 'pelvis'), 1); front = np.full(n, -9.); bad = 0
                for i in range(n):
                    q = part.pose(Ms[i]); m = np.abs(q[:, 1] - bars[i][1]) < .03; self.high[i] = bars[i][1]
                    if m.any(): z = q[m, 2].max() + .017; bad = max(bad, z - bars[i][2]); front[i] = z - self.leg_line(Ws[i]['hips'], Ws[i]['pose'], bars[i][1])
                if r and bad < .003: break
                w0 = max(1, n // 24); top = np.array([max(front[(i + j) % n] for j in range(-w0, w0 + 1)) for i in range(n)]); ok = top > -8
                if not ok.any(): break
                top[~ok] = np.interp(np.nonzero(~ok)[0], np.nonzero(ok)[0], top[ok], period=n); ker = np.hanning(2 * w0 + 3)[1:-1]; ker /= ker.sum()
                self.clear = np.array([sum(ker[j + w0] * top[(i + j) % n] for j in range(-w0, w0 + 1)) for i in range(n)])
        return np.array(Ms), Ws, np.array(bars)

    def ease(self, Ws):
        """Turns the elbows about the line from shoulder to hand where the wrist would be bent hard or the forearm turned too far. False if all is well."""
        b, n = self.b, self.n; G = np.arange(-90, 91, 15); out = {k: np.zeros(n) for k in 'LR'}; some = False
        if self.g.get('stiff'): return False
        for k in 'LR':
            if self.arm[k] in ('fk', 'flat', 'mix', 'head'): continue
            cost = np.zeros((n, len(G)))
            for i, w in enumerate(Ws):
                grip, Q, pole = w['pose']['hands'][k]; sh = w['shoulder' + k]; ax = unit(grip - sh); trunk = [w['waist'], w['neck']]; line = trunk[1] - trunk[0]
                near = lambda e: np.linalg.norm(e - trunk[0] - line * np.clip((e - trunk[0]) @ line / (line @ line), 0, 1)); e0 = None
                for j in np.argsort(np.abs(G)):
                    e, bend, tw = b.arm_at(k, sh, grip, Q, rot(ax, G[j]) @ unit(pole)); e0 = near(e) if e0 is None else e0
                    cost[i, j] = (max(0, bend - 40) / 15) ** 2 + (max(0, -5 - tw, tw - 185) / 15) ** 2 + (G[j] / 60) ** 2 + (max(0, min(e0, .20 * self.S) - near(e)) / .03) ** 2
            zero = len(G) // 2
            if (cost[:, zero] < .6).all(): continue
            jump = .5 * ((G[:, None] - G[None]) / 15.) ** 2 * n / 40; best = np.zeros(len(G)); back = []
            for i in range(2 * n): t = best[:, None] + jump; back.append(t.argmin(0)); best = t.min(0) + cost[i % n]; best -= best.min()
            j = int(best.argmin()); path = np.zeros(2 * n, int)
            for i in range(2 * n - 1, -1, -1): path[i] = j; j = back[i][j]
            a = G[path[n // 2: n // 2 + n]].astype(float); a = np.roll(a, n // 2); w0 = max(2, n // 9); ker = np.hanning(2 * w0 + 3)[1:-1]; ker /= ker.sum(); out[k] = np.convolve(np.concatenate([a[-w0:], a, a[:w0]]), ker, 'valid'); some = True
        self.swing = out; return some

    def pair(self, Ws, two, held):
        """Do both hands hold the same thing? Then they move together."""
        if two and not held: return True
        if not hasattr(self, 'joined'): self.joined = getattr(self.g.get('own_arm'), 'both', False) or self.arm['L'] == self.arm['R'] in ('ik', 'own') and all(np.allclose(p['hL'], p['hR']) for p in self.P) and min(np.linalg.norm(w['gripL'] - w['gripR']) for w in Ws) < .17
        return self.joined

    def sides(self, M, prop, held):
        """What each side has near the middle: the weight in the hand, or without one the hand and forearm."""
        J = self.b.rig.joints
        if prop is not None and len(held) > 1: return [prop @ M[J.index('grip' + k)][:, :3].T + M[J.index('grip' + k)][:, 3] for k in 'LR']
        return [self.arm_skin(k).pose(M) for k in 'LR']

    def apart(self, out, prop, held):
        """Two weights, or in a mistake two arms, may touch and no more, whatever the width of the shoulders. Where one goes into the other both hands move out.

        One that passes the other at a distance is left alone. `width`: where the arms of a mistake do meet, they go back to the distance
        the exercise itself keeps (a raise). Hands that are only closer than that are left alone: that can be the mistake itself."""
        J = self.b.rig.joints; n = self.n; w0 = max(2, n // 16); ker = np.hanning(2 * w0 + 3)[1:-1]; ker /= ker.sum(); width = self.g.get('width')
        for again in range(8):
            Ms = out[0]; need = np.zeros((n, 2))
            for i, M in enumerate(Ms):
                turn = yaw(self.P[i]['turn']); L, R = (q @ turn for q in self.sides(M, prop, held)); over = L[:, 0].max() - R[:, 0].min()
                if over < (-.004 if again else .001): continue
                far = np.linalg.norm(R[fast.nearest(L, R)] - L, axis=1).min(); need[i] = (over + .004) / 2 * np.clip((.14 - far) / .06, 0, 1)
            if need.max() < .001: break
            if width and not again and not (prop is not None and len(held) > 1): need = np.maximum(need, [[width - sd * (M[J.index('grip' + k), :, 3] @ yaw(p['turn'])[:, 0]) for sd, k in SIDES] for M, p in zip(Ms, self.P)])
            top = np.max([np.roll(need, i, 0) for i in range(-w0, w0 + 1)], 0); smooth = sum(ker[i + w0] * np.roll(top, i, 0) for i in range(-w0, w0 + 1))
            add = (smooth * [sd for sd, _ in SIDES])[..., None] * np.array([yaw(p['turn'])[:, 0] for p in self.P])[:, None]; self.push = add if self.push is None else self.push + add; out = self.run()
        return out

    def clear_run(self, prop=None, held=(), two=False, more=None):
        out = self.clear_all(prop, held, two, more); free = not {'flat', 'on', 'head'} & set(self.arm.values())      # those hands stay where they are
        return self.apart(out, prop, held) if free and self.g.get('apart', prop is not None and len(held) > 1) else out

    def hands_apart(self, Ms):
        """What the mistakes of this exercise must keep to: nothing when its arms cross or its hands meet, or else that they stay out of each other, and how far from the middle."""
        J = self.b.rig.joints; close = lambda l, r: l[:, 0].max() > r[:, 0].min() and np.linalg.norm(r[fast.nearest(l, r)] - l, axis=1).min() < .08      # one arm that passes the other at a distance does not count
        if self.arm != dict(L='fk', R='fk') or any(close(*(self.arm_skin(k).pose(M) for k in 'LR')) for M in Ms): return {}
        x = np.array([[sd * M[J.index('grip' + k), 0, 3] for sd, k in SIDES] for M in Ms]); return dict(apart=True, width=float(x.min()) if np.ptp(x) < .04 else None)

    def clear_all(self, prop=None, held=(), two=False, more=None):
        """clear_near, and where that leaves something inside the body, clear_far. more(Ms, Ws, bars) gives what else hangs on the hands."""
        Ms, Ws, bars = self.clear_near(prop, held, two); free = [k for k in 'LR' if self.arm[k] not in ('flat', 'on', 'head')]
        if not free or self.g.get('touch'): return Ms, Ws, bars
        old = kept = self.push; best = Ms, Ws, bars; left = self.exits(*best, prop, held, two, more)[0].max()
        if left < .012: return best
        for start in ((None,) if old is None else (None, old)):      # from the beginning, and on top of what the first way found
            self.push = start; now = self.run() if start is None else (Ms, Ws, bars); way = None
            for r in range(6):
                deep, D, W, way = self.exits(*now, prop, held, two, more, way); m = deep.max()
                if m < left - .002: left, best, kept = m, now, self.push
                if m < .006: break
                w0 = max(2, round(self.n / 16)) if not self.g.get('fast') else max(1, round(self.n / 26)); top = np.max([np.roll(D, j, 0) for j in range(-w0, w0 + 1)], 0); ker = np.hanning(2 * w0 + 3)[1:-1]; ker /= ker.sum(); need = sum(ker[j + w0] * np.roll(top, j, 0) for j in range(-w0, w0 + 1))[..., None] * W
                self.push = need if self.push is None else self.push + need; big = np.linalg.norm(self.push, axis=2, keepdims=True); self.push = self.push * np.minimum(1, .24 * self.S / np.maximum(big, 1e-9)); now = self.run()
            if left < .012: break
        self.push = kept; return best      # what moves the hands further (apart) starts from here

    def arm_skin(self, k):
        """Hand and forearm, without the elbow."""
        b = self.b; J = b.rig.joints; key = 'arm_skin' + k
        if key not in b.__dict__:
            own = b.rig.weight.argmax(1); q = b.rig.rest; e = b.p['elbow' + k]; m = np.isin(own, [j for j, n in enumerate(J) if n == 'grip' + k or n.startswith('fore') and n.endswith(k)]) & (np.linalg.norm(q - e, axis=1) > .07); setattr(b, key, Part(b.rig, np.nonzero(m)[0][::47]))
        return getattr(b, key)

    def exits(self, Ms, Ws, bars, prop, held, two, more, way=None):
        """For every key and hand: how deep something is inside the body, how far it has to go to get out, and which way.
        The way is chosen once for the whole movement (way: which one of the list), so nothing jumps from one side of a leg to the other."""
        b, n = self.b, self.n; J = b.rig.joints; body = skin_part(b, ('pelvis', 'chest', 'neck', 'head', 'thigh', 'shin'), 6); own, out = b.own[b.body_at], b.outward[b.body_at]; rng = max(1, n // 24); keys = list(range(0, n, rng)); both = self.pair(Ws, two, held)
        extra = more(Ms, Ws, bars, keys) if more else {}; deep, D, W, jobs = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2, 3)), []; dirs = {}
        for i in keys:
            M = Ms[i]; C = Ws[i]['pose']['chest']; w = Ws[i]; q = nor = None; mid = (w['shoulderL'] + w['shoulderR']) / 2; line = unit(mid - w['hips']); f = C @ Z; f = unit(f * V(0, 1, 1)) if abs(f[0]) < .9 else f; down = -C @ Y
            for j, k in enumerate('LR'):
                if self.arm[k] in ('flat', 'on', 'head'): continue
                x = X * (-1 if k == 'L' else 1); g = w['grip' + k] - w['hips']; rad = g - line * max(0, g @ line); rad = unit(rad) if np.linalg.norm(rad) > .02 else f
                if self.arm[k] == 'hang' and not self.g.get('free'): d = [Z]
                elif both: d = [f, unit(f + .5 * down), unit(f - .5 * down), Z, unit(Z + .5 * Y), unit(Z - .6 * Y)]
                else: d = [x, unit(x + f), unit(.5 * x + f), f, rad, unit(x + Z), unit(x - f), unit(f + .5 * down), unit(x + .5 * down)]
                dirs[i, j] = d = np.array(d); pts = [extra[i][j]] if i in extra else []
                if prop is not None and (k in held or not held): pts.append(prop @ M[J.index('grip' + k)][:, :3].T + M[J.index('grip' + k)][:, 3] if held else prop + bars[i])
                arm = self.arm_skin(k); pts.append(arm.pose(M)); give = np.concatenate([np.zeros(sum(map(len, pts[:-1]))), np.full(arm.n, .016)]); pts = np.concatenate(pts)      # an arm may rest on the body
                if q is None: q = body.pose(M); nor = np.einsum('kij,kj->ki', M[own][:, :, :3], out)
                at = fast.nearest(pts, q); v = q[at] - pts; far = np.linalg.norm(v, axis=1); along = (v * nor[at]).sum(1); along = along - give; m = (along > .55 * far - give) & (far < .14) & (b.soft[at] < .5) & (along > .006)
                if self.arm[k] == 'fk' and self.P[0]['eb' + k] > 125 and self.P[0]['u' + k][1] > .3: m &= ~b.skull[at]
                if not m.any(): continue
                deep[i:i + rng, j] = along[m].max() - .004; P = pts[m]; P = P[:: max(1, len(P) // 24)]; R = q[None] - P[:, None]; t = np.einsum('pqc,dc->dpq', R, d); side = (R ** 2).sum(2)[None] - t ** 2; jobs.append((i, j, np.maximum(0, np.where((side < .024 ** 2) & (t > 0), t, 0).max(2) - give[m][:: max(1, m.sum() // 24)][:len(P)]).max(1)))
        hands = ((0, 1),) if both else ((0,), (1,)); way = dict(way or {})
        for js in hands:
            mine = [go for _, j, go in jobs if j in js]
            if mine and js[0] not in way:
                cost = np.max(mine, 0); like = [1, 1, 1.05, 1.02, 1.1, 1.05] if both else [1, 1, 1, 1, 1, 1, 1.4, 1.1, 1.1]; best = int((cost * like[:len(cost)]).argmin()); way.update({j: best for j in js})
        for i, j, go in jobs: D[i:i + rng, j] = go[way[j]] + .006
        for (i, j), d in dirs.items(): W[i:i + rng, j] = d[way.get(j, 0)]
        if both: D[:] = D.max(1, keepdims=True); W[:, 1] = W[:, 0]
        return deep, D, W, way

    def clear_near(self, prop=None, held=(), two=False):
        """Runs, then moves hands and weights that ended up inside the body to its surface, and runs again."""
        b, n = self.b, self.n; Ms, Ws, bars = self.run()
        if self.ease(Ws): Ms, Ws, bars = self.run()
        if self.g.get('asis'): return Ms, Ws, bars      # the keys already keep the hands out of the body
        J = b.rig.joints; body = skin_part(b, ('pelvis', 'chest', 'neck', 'head', 'thigh', 'shin'), 6); hand = {k: skin_part(b, ('grip' + k, 'fore1' + k), 47) for k in 'LR'}
        if not hasattr(b, 'outward'):
            q, t = b.rig.rest, b.rig.tri; f = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); m = np.zeros_like(q); [np.add.at(m, t[:, c], f) for c in range(3)]; b.outward = m / np.maximum(np.linalg.norm(m, axis=1), 1e-12)[:, None]; b.own = b.rig.weight.argmax(1)
            own = b.own; keep = np.array([any(J[o].startswith(x) for x in ('pelvis', 'chest', 'neck', 'head', 'thigh', 'shin')) for o in range(len(J))]); b.body_at = np.nonzero(keep[own])[0][::6]; c = q[b.body_at]; raw = b.outward.copy()
            for i, v in enumerate(b.body_at): near = b.body_at[(np.abs(c - c[i]).max(1) < .035) & (own[b.body_at] == own[v])]; m = raw[near].sum(0); b.outward[v] = m / max(np.linalg.norm(m), 1e-9)      # the creases between muscles face every way
            up = [J.index('upper' + k) for k in 'LR']; b.soft = np.where((b.rig.weight[b.body_at][:, up].sum(1) > .04) | (np.minimum(*[np.linalg.norm(q[b.body_at] - b.p['shoulder' + k], axis=1) for k in 'LR']) < .085), 1., 0.)     # the shoulder gives way to the arm
        b.skull = np.isin(b.own[b.body_at], [o for o, x in enumerate(J) if x.startswith(('head', 'neck'))]); behind = {k: self.arm[k] == 'fk' and self.P[0]['eb' + k] > 125 and self.P[0]['u' + k][1] > .3 for k in 'LR'}      # hands on the head stay there
        own, out = b.own[b.body_at], b.outward[b.body_at]; both = self.pair(Ws, two, held); rng = max(1, n // 36)
        for r in range(7 if both else 4):
            need = np.zeros((n, 2, 3))
            for i in range(0, n, rng):
                M = Ms[i]; q = body.pose(M); nor = np.einsum('kij,kj->ki', M[own][:, :, :3], out)
                for j, k in enumerate('LR'):
                    if self.arm[k] in ('flat', 'on', 'head'): continue
                    pts = hand[k].pose(M); slack = np.full(len(pts), .005)
                    if prop is not None and (k in held or not held): w = prop @ M[J.index('grip' + k)][:, :3].T + M[J.index('grip' + k)][:, 3] if held else prop + bars[i]; pts = np.concatenate([pts, w]); slack = np.concatenate([slack, np.full(len(w), .004)])
                    at = fast.nearest(pts, q); v = q[at] - pts; far = np.linalg.norm(v, axis=1); along = (v * nor[at]).sum(1); deep = np.where((along > .55 * far) & (far < .13) & (b.soft[at] < .5) & ~(behind[k] & b.skull[at]), along - slack, 0); m = deep.argmax()
                    if deep[m] > 0: need[i:i + rng, j] = nor[at[m]] * (deep[m] + .002) if self.arm[k] != 'hang' or self.g.get('free') else V(0, 0, deep[m] + .002)
                if both and need[i].any() and 'hang' not in self.arm.values():
                    v = need[i][np.linalg.norm(need[i], axis=1).argmax()].copy(); deep = np.linalg.norm(v); v[0] = 0; front = Ws[i]['pose']['chest'] @ Z; front = unit(V(0, front[1], front[2])); front = unit(V(0, max(front[1], -.3), front[2])); v = unit(.6 * v + deep * front) * max(deep, .02) if v @ front > -.3 * deep else v; need[i:i + rng] = v
            worst = np.linalg.norm(need, axis=2).max(1)
            if worst.max() < .005: break
            if self.hand == 'w':
                for j, k in enumerate('LR'):
                    if self.arm[k] == 'ik': need[:, j] = need[np.linalg.norm(need[:, j], axis=1).argmax(), j]
            w0 = max(2, round(n / 15)) if not self.g.get('fast') else max(1, round(n / 26)); ker = np.hanning(2 * w0 + 3)[1:-1]; ker /= ker.sum(); need = sum(ker[j + w0] * np.roll(need, j, 0) for j in range(-w0, w0 + 1)) * 1.15
            self.push = need if self.push is None else self.push + need; big = np.linalg.norm(self.push, axis=2, keepdims=True); self.push = self.push * np.minimum(1, (.20 if both else .12) * self.S / np.maximum(big, 1e-9)); Ms, Ws, bars = self.run()
        return Ms, Ws, bars

