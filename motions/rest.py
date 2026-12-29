"""An open, soft R hand for the arm that does nothing: python3 motions/rest.py makes body-grip-rest-* from body-grip-* and the open hand of body-palm-*.
The L hand keeps the fist of body-grip. Every finger bends at its joints. Hand axes: thumb towards +x, fingers +y, palm +z."""
import json
import numpy as np
from rig import Rig, ROOT
from body import V, unit, rot

ALONG = {'male': (1, .13, .14), 'female': (1, .15, .06)}         # and its direction, towards the thumb
PAD = {'male': (-1, 0, .1), 'female': (-1, 0, .1)}             # where the pad of the open thumb looks
# knuckle (x, y, z), tip (x, y, z); the middle and last joint lie at these shares of the way
FINGERS = {'male': [((.034, .040, -.004), (.034, .133, .022)), ((.010, .043, -.008), (-.004, .152, .021)), ((-.014, .039, -.012), (-.033, .138, .017)), ((-.035, .032, -.016), (-.052, .112, .002))],
           'female': [((.022, .030, -.002), (.021, .116, .016)), ((.002, .031, -.006), (-.003, .131, .012)), ((-.018, .027, -.006), (-.028, .121, .018)), ((-.037, .021, -.006), (-.045, .091, .012))]}
MIDDLE, LAST = .45, .72
THUMB = {'male': ((.030, -.045, .012), (.083, .058, .055)), 'female': ((.024, -.040, .012), (.060, .046, .050))}

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def chain(q, base, tip, joints):
    """Bends the points about a line from base to tip. joints: (place along the line, width of the bend, rotation vector in degrees)."""
    base, tip = V(*base), V(*tip); t = unit(tip - base); s = (q - base) @ t; far = np.linalg.norm(tip - base) + .03
    grid = np.linspace(-.03, far, 90); step = grid[1] - grid[0]; Rs, C = [], [base + grid[0] * t]
    def turn(x):
        R = np.eye(3)
        for at, wide, w in joints:
            a = np.linalg.norm(w)
            if a > 1e-6: R = R @ rot(np.asarray(w) / a, a * smooth((x - at) / wide + .5))
        return R
    for x in grid: Rs.append(turn(x))
    for i in range(1, len(grid)): C.append(C[-1] + turn((grid[i] + grid[i - 1]) / 2) @ t * step)
    Rs, C = np.array(Rs), np.array(C); u = np.clip((s - grid[0]) / step, 0, len(grid) - 1.001); i = u.astype(int); f = (u - i)[:, None]; off = q - base - s[:, None] * t
    R = Rs[i] * (1 - f[..., None]) + Rs[i + 1] * f[..., None]; return np.where((s < grid[0])[:, None], q, C[i] * (1 - f) + C[i + 1] * f + np.einsum('nij,nj->ni', R, off))

def finger(q, sex, n, angles):
    a, b = FINGERS[sex][n]; L = np.linalg.norm(V(*b) - V(*a)); w = .027 if sex == 'male' else .024; u = unit(V(*ALONG[sex]))
    return chain(q, a, b, [(0, w, u * angles[0]), (MIDDLE * L, .019, u * angles[1]), (LAST * L, .015, u * angles[2])])

def thumb(q, sex, p):
    a, b = THUMB[sex]; t = unit(V(*b) - V(*a)); L = np.linalg.norm(V(*b) - V(*a)); pad = V(*PAD[sex]); pad = unit(pad - t * (pad @ t)); flex = np.cross(t, pad)
    return chain(q, a, b, [(.10 * L, .030, p[:3]), (.42 * L, .030, flex * p[3]), (.70 * L, .016, flex * p[4])])

def zones(q, sex):
    """Which finger every point goes with (n, 4) and how much it is the thumb."""
    c = np.array([[np.interp(y, [a[1], b[1]], [a[0], b[0]]) for y in q[:, 1]] for a, b in FINGERS[sex]]).T; d = np.abs(q[:, :1] - c); w = np.exp(-(d / .0065) ** 2) + 1e-12; w /= w.sum(1)[:, None]
    hard = np.eye(4)[d.argmin(1)]; web = np.array([a[1] for a, _ in FINGERS[sex]])[d.argmin(1)] + .018; f = smooth((q[:, 1] - web) / .010)[:, None]
    a, b = (V(*x) for x in THUMB[sex]); t = unit(b - a); s = (q - a) @ t; line = np.linalg.norm(q - a - s[:, None] * t, axis=1); k = 1 if sex == 'male' else .85
    return w * (1 - f) + hard * f, smooth((.034 * k - line) / (.014 * k)) * (s > -.02)

def ease(q, out, T, edges, rounds=10):
    """Evens out the change where the thumb, the fingers and the palm meet."""
    d = out - q; n = np.maximum(np.bincount(edges.ravel(), minlength=len(q)), 1)[:, None]; soft = ((T > .02) & (T < .98)).astype(float)
    for _ in range(2): z = soft.copy(); np.maximum.at(z, edges[:, 0], soft[edges[:, 1]]); np.maximum.at(z, edges[:, 1], soft[edges[:, 0]]); soft = z
    for _ in range(rounds):
        a = np.zeros_like(d); np.add.at(a, edges[:, 0], d[edges[:, 1]]); np.add.at(a, edges[:, 1], d[edges[:, 0]]); d = d + .5 * soft[:, None] * (a / n - d)
    return q + d
SOFT = [(8, 14, 8), (12, 18, 10), (15, 21, 12), (18, 24, 13)]     # bend of the joints of a hand at rest, more towards the little finger

def rest(sex):
    r, g = Rig(f'body-palm-{sex}'), Rig(f'body-grip-{sex}'); j = r.joints.index('gripR'); side = V(-1, 1, 1)
    q = (r.rest - g.at['gripR']) @ g.at['gripRR'] * side; hand = np.nonzero(r.weight[:, j] > 0)[0]; index = np.full(len(q), -1); index[hand] = np.arange(len(hand)); t = index[r.tri]; t = t[(t >= 0).all(1)]
    edges = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); h = q[hand]; F, T = zones(h, sex)
    out = sum(F[:, n:n + 1] * finger(h, sex, n, SOFT[n]) for n in range(4)); out = ease(h, out * (1 - T[:, None]) + thumb(h, sex, (4, -14, -8, 8, 12)) * T[:, None], T, edges)
    at = np.zeros((len(g.rest), 3)); at[hand] = out * side; bind = g.bind.copy(); m = g.bones == g.joints.index('gripR'); bind[m, :3] = at[g.owner[m]] * bind[m, 3:]
    raw = bytearray(g.raw); o, n = g.header['layout']['bind']; raw[o:o + n] = bind.astype('<f4').tobytes()
    (ROOT / f'data/rigs/body-grip-rest-{sex}.bin').write_bytes(bytes(raw)); (ROOT / f'data/rigs/body-grip-rest-{sex}.json').write_text(json.dumps(g.header, separators=(',', ':')))

if __name__ == '__main__':
    for sex in ('male', 'female'): rest(sex)
