"""Machines and benches from gym3d (MIT, see PROVENANCE.md). tools/gym3d/export.mjs writes their meshes and how they move."""
import json, re
import numpy as np
from body import V, X, Y, Z, unit, yaw
from rig import ROOT

INFO, MESHES = {}, {}
def info(name):
    if name not in INFO:
        d = json.loads((ROOT / f'motions/gym/{name}.info.json').read_text()); d['sweeps'] = {k: np.array(v).reshape(len(v), -1, 3, 4) for k, v in d['sweeps'].items()}
        for c in d['cables']: c['rest'] = np.array(c['rest']); c['sweeps'] = {k: np.array(v) for k, v in c['sweeps'].items()}
        for s in d['spots']: s.update(mid=np.array(s['mid']), axes=np.array(s['axes']))
        INFO[name] = d
    return INFO[name]

def quat(R):
    """x, y, z, w of a rotation."""
    t = np.trace(R)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2; q = [0, 0, 0, (R[k, j] - R[j, k]) / s]; q[i], q[j], q[k] = s / 4, (R[j, i] + R[i, j]) / s, (R[k, i] + R[i, k]) / s
    return np.array(q) / np.linalg.norm(q)
def places(Ms):
    """Position and turn (x, y, z, qx, qy, qz, qw) of matrices in a row, without jumps of sign."""
    out = [np.concatenate([M[:, 3], quat(M[:, :3])]) for M in Ms]
    for a, b in zip(out, out[1:]): b[3:] *= 1 if a[3:] @ b[3:] >= 0 else -1
    return np.array(out)

def surface(name, step=.022):
    """Points all over a mesh, not only its corners."""
    if (name, step) not in MESHES:
        f = ROOT / 'data/equipment' / name; h = json.loads(f.with_suffix('.json').read_text()); raw = f.with_suffix('.bin').read_bytes(); a = lambda k, t: np.frombuffer(raw[h['layout'][k][0]:sum(h['layout'][k])], t)
        v = a('positions', '<f4').reshape(-1, 3).astype(float); MESHES[name, step] = spread(v, a('indices', '<u2').reshape(-1, 3).astype(int), step)
    return MESHES[name, step]
def cloud(name, step=.02):
    """Points all over a mesh and the colour at each of them."""
    if (name, step, 1) not in MESHES:
        f = ROOT / 'data/equipment' / name; h = json.loads(f.with_suffix('.json').read_text()); raw = f.with_suffix('.bin').read_bytes(); a = lambda k, t: np.frombuffer(raw[h['layout'][k][0]:sum(h['layout'][k])], t)
        v = a('positions', '<f4').reshape(-1, 3).astype(float); i = np.split(a('indices', '<u2').astype(int), np.cumsum(h['counts'])[:-1]); q = [spread(v, t.reshape(-1, 3), step) for t in i if len(t)]; MESHES[name, step, 1] = np.concatenate(q), np.repeat([c for c, t in zip(h['colors'], i) if len(t)], [len(x) for x in q])
    return MESHES[name, step, 1]
def matrix(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def part(shape, w, d, a, b, step=.02):
    """Points all over a moving part, turned the way the player turns it."""
    ax = b - a; L = np.linalg.norm(ax)
    if L < 1e-4: return np.zeros((0, 3))
    ax = ax / L; t = np.linspace(0, 1, max(2, int(L / step) + 1)); c = 1 + ax[1]
    R = np.diag([1., -1, -1]) if c < 1e-6 else np.array([[1 - ax[0] ** 2 / c, ax[0], -ax[0] * ax[2] / c], [-ax[0], ax[1], -ax[2]], [-ax[0] * ax[2] / c, ax[2], 1 - ax[2] ** 2 / c]])
    if shape == 1: u = np.linspace(-.5, .5, max(2, int(w / step) + 1)); q = np.linspace(-.5, .5, max(2, int(d / step) + 1)); edge = np.array([(x * w, y * d) for x in u for y in q if abs(x) == .5 or abs(y) == .5])
    else: k = np.linspace(0, 2 * np.pi, max(5, int(np.pi * w / step)) + 1)[:-1]; edge = np.stack([np.cos(k) * w / 2, np.sin(k) * d / 2], 1)
    size = np.sqrt(np.maximum(0, 1 - (2 * t - 1) ** 2)) if shape == 2 else np.ones(len(t)); p = np.array([[x * s, (h - .5) * L, z * s] for h, s in zip(t, size) for x, z in edge]); return p @ R.T + (a + b) / 2

def spread(v, tri, step=.022):
    """Points on triangles, about `step` apart."""
    t = v[tri]; out = [v[np.unique(tri)]]; long = np.max([np.linalg.norm(t[:, i] - t[:, i - 1], axis=1) for i in range(3)], 0); n = np.clip(np.ceil(long / step), 1, 60).astype(int)
    for m in np.unique(n[n > 1]):
        a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing='ij'); k = a + b <= m; w = np.stack([a[k], b[k], m - a[k] - b[k]], 1) / m; out.append((w[None, :, :, None] * t[n == m][:, None]).sum(2).reshape(-1, 3))
    q = np.concatenate(out); return q[np.unique((q / step * 1.6).round().astype(int), axis=0, return_index=True)[1]]

class Piece:
    """One piece of equipment that stands somewhere in the room."""
    def __init__(self, name, at=(0, 0, 0), turn=0, drop=(), **fixed):
        self.name, self.d, self.R, self.T, self.drop, self.fixed = name, info(name), yaw(turn), V(*at), drop, fixed
    def put(self, at): self.T = V(*at); return self
    def world(self, p): return np.asarray(p, float) @ self.R.T + self.T
    def dir(self, v): return self.R @ np.asarray(v, float)
    def group(self, g, **drive):
        """Matrix of a group in the room. drive: {sweep: 0..1}. The movements of several sweeps add up."""
        M = np.eye(4)
        for k, t in {**self.fixed, **drive}.items():
            S = self.d['sweeps'][k][g]; x = np.clip(t, -.25, 1.25) * (len(S) - 1); i = int(np.clip(int(x), 0, len(S) - 2)); f = x - i; A, B = S[i], S[i + 1]; m = np.eye(4)
            R = A[:, :3] * (1 - f) + B[:, :3] * f; u = unit(R[:, 0]); w = unit(np.cross(u, R[:, 1])); m[:3, :3] = np.stack([u, np.cross(w, u), w], 1); m[:3, 3] = A[:, 3] * (1 - f) + B[:, 3] * f; M = m @ M
        return np.concatenate([self.R @ M[:3, :3], (self.R @ M[:3, 3] + self.T)[:, None]], 1)
    def point(self, p, g=0, **drive): return self.group(g, **drive) @ np.append(p, 1)
    def spots(self, name, slot=None, least=0):
        """Pads and handles by name, those with a smaller x in the room first."""
        s = [q for q in self.d['spots'] if re.search(name, q['name']) and (slot is None or re.search(slot, q['slot'])) and q['area'] >= least]; return sorted(s, key=lambda q: self.world(q['mid'])[0])
    def spot(self, name, slot=None, least=0): return max(self.spots(name, slot, least), key=lambda q: q['area'])
    def pad(self, s, look):
        """Middle and direction of the face of a pad that looks towards `look`, in its own group."""
        n = s['axes'][2] * (1 if self.dir(s['axes'][2]) @ look > 0 else -1); return s['mid'] + n * s['half'][2], n
    def face(self, s, look, press=0., **drive):
        """Point and direction of the face of a pad in the room."""
        c, n = self.pad(s, np.asarray(look, float)); M = self.group(s['group'], **drive); return M @ np.append(c - n * press, 1), M[:, :3] @ n
    def grab(self, s, thumb, slide=0., **drive):
        """Middle of a handle in the room and the direction of its axis on the side of `thumb`."""
        M = self.group(s['group'], **drive); a = s['axes'][0]; a = a if self.group(s['group'], **{k: 0. for k in drive})[:, :3] @ a @ np.asarray(thumb, float) > 0 else -a      # the side is chosen once, so a hand never turns over on the way
        a = M[:, :3] @ a; return M @ np.append(s['mid'], 1) + a * slide, a
    def cable(self, j, **drive):
        c = self.d['cables'][j]; return self.world(c['rest'] + sum(self.along(c['sweeps'][k], t) - c['rest'] for k, t in {**self.fixed, **drive}.items()))
    @staticmethod
    def along(a, t): x = np.clip(t, 0, 1) * (len(a) - 1); i = min(int(x), len(a) - 2); return a[i] * (1 - x + i) + a[i + 1] * (x - i)
    def pivot(self, g, key):
        """Axle about which a group turns: (y, z) where x is the axis."""
        A = self.d['sweeps'][key][g]; M = max(A, key=lambda m: np.abs(np.asarray(m)[:3, :3] - np.eye(3)).sum()); M = np.asarray(M); R, t = M[1:, 1:3], M[1:, 3]; q = np.linalg.solve(np.eye(2) - R, t); return self.world(V(0, *q))
    def planes(self, g=0, least=.03):
        """Large flat faces of a group: (area, middle, normal, lowest corner, highest corner), at the rest place."""
        f = ROOT / 'data/equipment' / self.d['groups'][g]['mesh']; h = json.loads(f.with_suffix('.json').read_text()); raw = f.with_suffix('.bin').read_bytes(); a = lambda k, t: np.frombuffer(raw[h['layout'][k][0]:sum(h['layout'][k])], t)
        v = a('positions', '<f4').reshape(-1, 3).astype(float); t = v[a('indices', '<u2').reshape(-1, 3).astype(int)]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); A = np.linalg.norm(n, axis=1); k = A > 1e-9; n, t, A = n[k] / A[k, None], t[k], A[k] / 2; d = (n * t[:, 0]).sum(1)
        key = np.round(np.concatenate([n * 12, d[:, None] * 60], 1)).astype(int); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); s = np.bincount(inv, A); out = []
        for j in np.argsort(-s):
            if s[j] < least: break
            m = inv == j; c = (t[m].mean(1) * A[m, None]).sum(0) / s[j]; q = t[m].reshape(-1, 3); out.append((round(float(s[j]), 3), c.round(3).tolist(), (n[m] * A[m, None]).sum(0).round(4).tolist() and unit((n[m] * A[m, None]).sum(0)).round(3).tolist(), q.min(0).round(3).tolist(), q.max(0).round(3).tolist()))
        return out
