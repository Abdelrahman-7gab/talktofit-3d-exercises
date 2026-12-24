"""Equipment from public standard sizes: Olympic bar 2.2 m, 28 mm grip, 50 mm sleeves, 450 mm plates."""
import json
import numpy as np

STEEL, RUBBER, DARK, PAD, FRAME = 0xD4DCDE, 0x30353B, 0x1F2328, 0x3A4048, 0xBAC1C2

class Mesh:
    def __init__(self): self.v, self.n, self.i, self.counts, self.colors = [], [], [], [], []; self.size = 0
    def add(self, v, n, tri, color):
        v, n, tri = np.asarray(v, float), np.asarray(n, float), np.asarray(tri, int)
        self.v.append(v); self.n.append(n); self.i.append(tri.ravel() + self.size); self.size += len(v)
        self.counts.append(tri.size); self.colors.append(color)
    def merged(self):
        """One group per colour."""
        groups = {}
        for i, c in zip(self.i, self.colors): groups.setdefault(c, []).append(i)
        return np.concatenate(self.v), np.concatenate(self.n), np.concatenate([np.concatenate(g) for g in groups.values()]), [int(sum(map(len, g))) for g in groups.values()], list(groups)
    def save(self, folder, name):
        v, n, i, counts, colors = self.merged(); assert len(v) < 65536
        layout, out = {}, b''
        for key, a in (('positions', v.astype('<f4')), ('normals', n.astype('<f4')), ('indices', i.astype('<u2'))):
            layout[key] = [len(out), a.nbytes]; out += a.tobytes(); out += b'\0' * (-len(out) % 4)
        (folder / f'{name}.bin').write_bytes(out)
        (folder / f'{name}.json').write_text(json.dumps(dict(layout=layout, counts=counts, colors=colors), separators=(',', ':')))

def load(name, R=None, t=(0, 0, 0)):
    """A mesh from data/equipment, turned by R and moved to t."""
    from pathlib import Path
    f = Path(__file__).resolve().parents[1] / 'data/equipment' / name; h = json.loads(f.with_suffix('.json').read_text()); raw = f.with_suffix('.bin').read_bytes(); a = lambda k, d: np.frombuffer(raw[h['layout'][k][0]:sum(h['layout'][k])], d)
    v, n, i = a('positions', '<f4').reshape(-1, 3).astype(float), a('normals', '<f4').reshape(-1, 3).astype(float), a('indices', '<u2').astype(int); R = np.eye(3) if R is None else np.asarray(R, float); m = Mesh(); m.v, m.n, m.size = [v @ R.T + t], [n @ R.T], len(v)
    m.i = np.split(i, np.cumsum(h['counts'])[:-1]); m.counts, m.colors = list(h['counts']), list(h['colors']); return m

def frame(axis):
    a = np.asarray(axis, float); a /= np.linalg.norm(a)
    u = np.cross(a, [0, 1, 0] if abs(a[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u)
    return a, u, np.cross(a, u)

def lathe(mesh, centre, axis, profile, color, sides=40):
    """Turned part. profile: (distance along the axis, radius). Edges stay sharp."""
    a, u, v = frame(axis); t = np.linspace(0, 2 * np.pi, sides + 1); ring = np.outer(np.cos(t), u) + np.outer(np.sin(t), v)
    for (x0, r0), (x1, r1) in zip(profile, profile[1:]):
        d = np.hypot(x1 - x0, r1 - r0)
        if d < 1e-9: continue
        P = np.concatenate([centre + a * x0 + ring * r0, centre + a * x1 + ring * r1])
        n = ring * (x1 - x0) / d - a * (r1 - r0) / d
        s = sides + 1; k = np.arange(sides)
        mesh.add(P, np.concatenate([n, n]), np.concatenate([np.stack([k, k + 1, k + s], 1), np.stack([k + 1, k + s + 1, k + s], 1)]), color)

def tube(mesh, a, b, r, color):
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a)
    lathe(mesh, a, b - a, [(0, 0), (0, r), (L, r), (L, 0)], color, 24)

def rounded_box(mesh, centre, size, radius, color, n=6):
    """Padded box with round edges."""
    c, h = np.asarray(centre, float), np.asarray(size, float) / 2; r = min(radius, *h)
    for ax in range(3):
        for s in (-1, 1):
            b, d = (ax + 1) % 3, (ax + 2) % 3
            q = np.sin(np.linspace(-np.pi / 4, 0, n)) / np.sin(np.pi / 4)
            def line(k): return np.concatenate([-(h[k] - r) + r * q, (h[k] - r) - r * q[::-1]])
            U, W = np.meshgrid(line(b), line(d), indexing='ij'); P = np.zeros(U.shape + (3,)); P[..., b], P[..., d], P[..., ax] = U, W, s * h[ax]
            inner = np.clip(P, -(h - r), h - r); N = P - inner; N /= np.linalg.norm(N, axis=-1, keepdims=True)
            P = inner + r * N; m = 2 * n; k = np.arange(m * m).reshape(m, m)
            q0, q1, q2, q3 = k[:-1, :-1].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel(), k[:-1, 1:].ravel()
            mesh.add(c + P.reshape(-1, 3), N.reshape(-1, 3), np.concatenate([np.stack([q0, q1, q2], 1), np.stack([q0, q2, q3], 1)]), color)

def barbell(plates):
    """Along x, middle at 0. plates: (width, diameter) from the inside out."""
    m = Mesh(); O = np.zeros(3)
    lathe(m, O, [1, 0, 0], [(-.655, .014), (.655, .014)], STEEL)
    for s in (-1, 1):
        A = [s, 0, 0]
        lathe(m, O, A, [(.655, .014), (.655, .038), (.668, .038), (.668, .025), (1.098, .025), (1.1, .023), (1.1, 0)], STEEL)
        x = .669
        for w, d in plates:
            r = d / 2; b = .006
            lathe(m, O, A, [(x, .025), (x, .055), (x + .004, .058), (x + .004, r * .80), (x, r * .84), (x, r - b), (x + b, r), (x + w - b, r), (x + w, r - b), (x + w, r * .84), (x + w - .004, r * .80), (x + w - .004, .058), (x + w, .055), (x + w, .025)], RUBBER, 56)
            x += w + .001
        lathe(m, O, A, [(x, .025), (x, .036), (x + .028, .036), (x + .028, .025)], FRAME)
    return m

def dumbbell(length=.28, head=.062):
    """Along the bar axis of the fist (local x)."""
    m = Mesh(); O = np.zeros(3); g = .066
    lathe(m, O, [1, 0, 0], [(-g, .0145), (0, .017), (g, .0145)], STEEL, 24)
    for s in (-1, 1):
        L = length / 2
        lathe(m, O, [s, 0, 0], [(g, 0), (g, head * .78), (g + .012, head), (L - .012, head), (L, head * .78), (L, 0)], RUBBER, 6)
    return m

def bench(top=.44, z0=-.62, z1=.60, uprights=None):
    m = Mesh(); L = z1 - z0; c = (z0 + z1) / 2
    rounded_box(m, [0, top - .04, c], [.30, .08, L], .028, PAD)
    y = top - .10
    rounded_box(m, [0, y, c], [.06, .05, L * .84], .008, FRAME, 3)
    for z in (z0 + .2, z1 - .2):
        rounded_box(m, [0, y / 2, z], [.06, y, .06], .008, FRAME, 3)
        rounded_box(m, [0, .025, z], [.52, .05, .06], .012, FRAME, 3)
    if uprights:
        x, z, top2 = uprights
        for s in (-1, 1):
            rounded_box(m, [s * x, top2 / 2, z], [.06, top2, .06], .008, FRAME, 3)
            rounded_box(m, [s * x, .025, z + .1], [.06, .05, .5], .012, FRAME, 3)
            rounded_box(m, [s * x, top2 - .115, z + .055], [.05, .03, .07], .008, DARK, 3)
            rounded_box(m, [s * x, top2 - .09, z + .085], [.05, .06, .014], .006, DARK, 3)
        rounded_box(m, [0, .18, z], [2 * x, .05, .05], .008, FRAME, 3)
    return m

def placed(mesh, R, t, make):
    """Adds what `make` draws, turned by R and moved to t."""
    m = Mesh(); make(m); R, t = np.asarray(R, float), np.asarray(t, float)
    for v, n, i, c in zip(m.v, m.n, m.i, m.colors):
        base = mesh.size; mesh.v.append(v @ R.T + t); mesh.n.append(n @ R.T); mesh.colors.append(c); mesh.counts.append(len(i))
        mesh.i.append(i + base); 
    mesh.size += m.size

def beam(mesh, a, b, w=.05, d=.05, color=FRAME):
    """Square tube from a to b, flat towards x."""
    a, b = np.asarray(a, float), np.asarray(b, float); y = b - a; L = np.linalg.norm(y); y = y / L
    x = np.array([1., 0, 0]) if abs(y[0]) < .9 else np.array([0, 0, 1.]); x = x - y * (x @ y); x /= np.linalg.norm(x)
    placed(mesh, np.stack([x, y, np.cross(x, y)], 1), (a + b) / 2, lambda m: rounded_box(m, [0, 0, 0], [w, L, d], .007, color, 2))

def ball(mesh, c, r, color, n=20):
    t = np.linspace(0, np.pi, n); prof = [(-r * np.cos(a), max(r * np.sin(a), 0)) for a in t]
    lathe(mesh, np.asarray(c, float), [0, 1, 0], prof, color, 28)

def torus(mesh, c, axis, R, r, color, n=36, k=10, arc=360):
    a, u, v = frame(axis); t = np.radians(np.linspace(0, arc, n + 1)); q = np.linspace(0, 2 * np.pi, k + 1)
    ring = np.outer(np.cos(t), u) + np.outer(np.sin(t), v); N = np.cos(q)[None, :, None] * ring[:, None] + np.sin(q)[None, :, None] * a; P = np.asarray(c, float) + R * ring[:, None] + r * N
    s = k + 1; i = np.array([(x * s + y) for x in range(n) for y in range(k)])
    mesh.add(P.reshape(-1, 3), N.reshape(-1, 3), np.concatenate([np.stack([i, i + s, i + 1], 1), np.stack([i + 1, i + s, i + s + 1], 1)]), color)

IRON = 0x3A3F45
def kettlebell(m, at, out, across, r=.092):
    """Handle through `at` along `across`, the ball in direction `out`."""
    out = np.asarray(out, float) / np.linalg.norm(out); across = np.asarray(across, float); across = across - out * (across @ out); across /= np.linalg.norm(across)
    R = np.stack([across, -out, np.cross(across, -out)], 1)
    def make(q):
        lathe(q, np.zeros(3), [1, 0, 0], [(-.052, .0165), (.052, .0165)], IRON, 20)
        for s in (-1, 1):
            tube(q, [s * .052, .004, 0], [s * .060, -.040, 0], .0155, IRON); tube(q, [s * .060, -.036, 0], [s * .050, -.085, 0], .017, IRON); ball(q, [s * .053, 0, 0], .0163, IRON, 10); ball(q, [s * .060, -.038, 0], .0165, IRON, 10)
        ball(q, [0, -.055 - r, 0], r, IRON, 24)
        lathe(q, np.array([0, -.055 - 2 * r + .006, 0]), [0, 1, 0], [(0, 0), (0, r * .55), (.02, r * .66)], IRON, 28)
    placed(m, R, at, make)

def plate(m, c, axis, d=.45, w=.04):
    r = d / 2; b = .006
    lathe(m, np.asarray(c, float), axis, [(-w / 2, .025), (-w / 2, .055), (-w / 2 + .004, .058), (-w / 2 + .004, r * .8), (-w / 2, r * .84), (-w / 2, r - b), (-w / 2 + b, r), (w / 2 - b, r), (w / 2, r - b), (w / 2, r * .84), (w / 2 - .004, r * .8), (w / 2 - .004, .058), (w / 2, .055), (w / 2, .025), (-w / 2, .025)], RUBBER, 48)

def make(fn):
    m = Mesh(); fn(m); return m

def ezbar(m, plates=((.03, .32),)):
    O = np.zeros(3); pts = [(-.40, 0), (-.22, 0), (-.155, .028), (-.075, -.012), (0, .0), (.075, -.012), (.155, .028), (.22, 0), (.40, 0)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): tube(m, [x0, y0 - .008, 0], [x1, y1 - .008, 0], .0135, STEEL)
    for s in (-1, 1):
        lathe(m, np.array([0, -.008, 0]), [s, 0, 0], [(.40, .013), (.40, .034), (.412, .034), (.412, .025), (.62, .025), (.62, 0)], STEEL, 28)
        x = .43
        for w, d in plates: plate(m, [s * x, -.008, 0], [1, 0, 0], d, w); x += w
def trapbar(m, plates=((.045, .45),)):
    for s in (-1, 1):
        tube(m, [s * .30, 0, -.075], [s * .30, 0, .075], .015, STEEL)
        for z in (-1, 1):
            tube(m, [s * .30, 0, z * .075], [s * .30, 0, z * .30], .018, FRAME); tube(m, [s * .30, 0, z * .30], [s * .62, 0, 0], .018, FRAME)
        tube(m, [s * .62, 0, 0], [s * 1.02, 0, 0], .025, STEEL)
        x = .70
        for w, d in plates: plate(m, [s * x, 0, 0], [1, 0, 0], d, w); x += w
    for z in (-1, 1): tube(m, [-.30, 0, z * .30], [.30, 0, z * .30], .018, FRAME)

def cambered(m, plates=((.045, .36),)):
    """A bar whose middle hangs lower, so that it clears the bench."""
    pts = [(-.66, 0), (-.26, 0), (-.18, -.11), (.18, -.11), (.26, 0), (.66, 0)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): tube(m, [x0, y0, 0], [x1, y1, 0], .0145, STEEL)
    for s in (-1, 1):
        lathe(m, np.zeros(3), [s, 0, 0], [(.655, .014), (.655, .036), (.668, .036), (.668, .025), (.95, .025), (.95, 0)], STEEL, 28)
        x = .70
        for w, d in plates: plate(m, [s * x, 0, 0], [1, 0, 0], d, w); x += w
