"""Hands that close around a thing: python3 motions/wrap.py makes body-palm-wrap-* (around the end of a dumbbell) and body-palm-cup-* (around a ball) from
body-palm-bend-*. Every finger bends at its three joints, towards the palm. The angles in SHAPES were found by closing each finger until it touches the thing.
Hand axes: thumb towards +x, fingers +y, palm +z, from the wrist, m on the man."""
import json, sys
import numpy as np
from rig import Rig, ROOT
from body import V, unit, rot
from wrist import digits, edges, smooth

# degrees. Four fingers from the first to the little one: the knuckle and the middle joint (the last one makes .6 of it). The thumb: its base towards the palm, and the middle joint (the last one makes .8 of it).
SHAPES = {'wrap': {'male': (((49, 56), (42, 56), (42, 49), (35, 49)), (20, 40)), 'female': (((42, 56), (35, 56), (28, 56), (28, 49)), (20, 32))},
          'cup': {'male': (((21, 14), (14, 21), (14, 14), (14, 14)), (20, 16)), 'female': (((21, 14), (14, 21), (14, 14), (14, 14)), (20, 16))}}
KNUCKLE, MIDDLE, LAST = .102, .44, .72      # m along the hand, and the shares of the finger from there

def chain(q, a, b, axis, joints):
    """Bends the points about a line from a to b: joints are (place along the line, width of the bend, degrees)."""
    t = unit(b - a); s = (q - a) @ t; far = np.linalg.norm(b - a) + .03; grid = np.linspace(-.02, far, 120); step = grid[1] - grid[0]
    angle = sum(w * smooth((grid - at) / wide + .5) for at, wide, w in joints); Rs = np.array([rot(axis, x) for x in angle]); mid = (angle[1:] + angle[:-1]) / 2
    C = np.concatenate([[a + grid[0] * t], a + grid[0] * t + np.cumsum([rot(axis, x) @ t * step for x in mid], 0)])
    u = np.clip((s - grid[0]) / step, 0, len(grid) - 1.001); i = u.astype(int); f = (u - i)[:, None]; off = q - a - np.minimum(s, far)[:, None] * t
    R = Rs[i] * (1 - f[..., None]) + Rs[i + 1] * f[..., None]; return np.where((s < grid[0])[:, None], q, C[i] * (1 - f) + C[i + 1] * f + np.einsum('nij,nj->ni', R, off))

class Hand:
    """The open hand k of a body: its points q, which finger each goes with (near) and how much it is the thumb (T)."""
    def __init__(self, r, k):
        self.out, self.scale = -1 if k == 'L' else 1, r.h / 1.82; e = edges(r); self.e = e = e[e[:, 0] != e[:, 1]]
        self.g = r.joints.index('grip' + k); z = (r.rest - r.at['wrist' + k]) @ (r.at['gripR' + k] * [1, 1, -1]) / self.scale; self.q = q = z * [self.out, 1, 1]; self.hand = r.weight[:, self.g] > .5
        parts = digits(r, z, k, e); assert len(parts) == 4, (r.name, k, len(parts)); parts.sort(key=lambda f: -q[f, 0].mean()); self.lines = []
        for f in parts:
            x, y, d = q[f].T; px, pz = np.polyfit(y, x, 1), np.polyfit(y, d, 1); at = lambda v: V(np.polyval(px, v), v, np.polyval(pz, v)); self.lines.append((at(KNUCKLE), at(y.max() - .006)))
        d = np.stack([np.abs(q[:, 0] - (a[0] + (b - a)[0] / (b - a)[1] * (q[:, 1] - a[1]))) for a, b in self.lines], 1); near = np.exp(-(d / .0065) ** 2) + 1e-12; near /= near.sum(1, keepdims=True)
        n = np.maximum(np.bincount(e.ravel(), minlength=len(q)), 1)
        for _ in range(12):      # where the fingers part, each point goes over to its own finger bit by bit
            for i, f in enumerate(parts): near[f] = 0; near[f, i] = 1
            near = .5 * near + .5 * np.stack([np.bincount(e[:, 0], near[e[:, 1], i], len(q)) + np.bincount(e[:, 1], near[e[:, 0], i], len(q)) for i in range(4)], 1) / n[:, None]; near /= np.maximum(near.sum(1, keepdims=True), 1e-12)
        for i, f in enumerate(parts): near[f] = 0; near[f, i] = 1
        self.near = near; side = self.hand & (q[:, 1] < .125) & (q[:, 0] > .050); tip = q[side][np.argsort(-(q[side] @ unit(V(1, .6, 0))))[:30]].mean(0); base = V(.030, .040, tip[2] - .002); self.line = base, tip
        t = unit(tip - base); s = (q - base) @ t; far = np.linalg.norm(q - base - s[:, None] * t, axis=1); self.T = smooth((.030 - far) / .010) * smooth((s + .005) / .030) * self.hand
    def finger(self, i, q, knuckle, middle):
        a, b = self.lines[i]; t = unit(b - a); L = np.linalg.norm(b - a); return chain(q, a, b, unit(np.cross(t, V(0, 0, 1))), [(0, .028, knuckle), (MIDDLE * L, .018, middle), (LAST * L, .015, .6 * middle)])
    def thumb(self, q, over, bend):
        a, b = self.line; t = unit(b - a); L = np.linalg.norm(b - a); return chain(q, a, b, unit(np.cross(t, V(0, 0, 1))), [(.12 * L, .036, over), (.42 * L, .026, bend), (.72 * L, .016, .8 * bend)])
    def close(self, fingers, thumb):
        """Every point of the body, with this hand closed."""
        q, T, e = self.q, self.T[:, None], self.e; new = sum(self.near[:, i:i + 1] * self.finger(i, q, *w) for i, w in enumerate(fingers)) * (1 - T) + self.thumb(q, *thumb) * T
        move = np.where(self.hand[:, None], new - q, 0); soft = ((self.T > .02) & (self.T < .98) | self.hand & (q[:, 1] > .085) & (q[:, 1] < .150))[:, None]; n = np.maximum(np.bincount(e.ravel(), minlength=len(q)), 1)[:, None]
        for _ in range(8): a = np.stack([np.bincount(e[:, 0], move[e[:, 1], i], len(q)) + np.bincount(e[:, 1], move[e[:, 0], i], len(q)) for i in range(3)], 1) / n; move = np.where(soft, .5 * move + .5 * a, move)
        return q + move

def wrap(r, shape):
    bind = r.bind.copy()
    for k in 'LR':
        h = Hand(r, k); q = h.close(*SHAPES[shape][r.sex]); P = r.at['wrist' + k] + (q * [h.out, 1, 1] * h.scale) @ (r.at['gripR' + k] * [1, 1, -1]).T
        m = (r.bones == h.g) & (np.abs(q - h.q).max(1) > 1e-7)[r.owner]; bind[m, :3] = ((P[r.owner[m]] - r.at['grip' + k]) @ r.at['gripR' + k]) * bind[m, 3:]
    raw = bytearray(r.raw); o, size = r.header['layout']['bind']; raw[o:o + size] = bind.astype('<f4').tobytes(); name = f'body-palm-{shape}-{r.sex}'
    (ROOT / f'data/rigs/{name}.bin').write_bytes(bytes(raw)); (ROOT / f'data/rigs/{name}.json').write_text(json.dumps(r.header, separators=(',', ':'))); print(name)

if __name__ == '__main__':
    for shape in sys.argv[1:] or SHAPES:
        for sex in ('male', 'female'): wrap(Rig(f'body-palm-bend-{sex}'), shape)
