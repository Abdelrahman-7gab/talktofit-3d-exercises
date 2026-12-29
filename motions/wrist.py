"""An open hand on a wrist that can bend back by 90 degrees: python3 motions/wrist.py makes body-palm-bend-* from body-palm-*.

In the other bodies the skin goes straight from the forearm to the hand, which folds it into a step. Here a joint in the wrist (carpL, carpR) makes half of
the turn. The ring where the hand meets the arm is smoothed as well."""
import json, sys
import numpy as np
from rig import Rig, ROOT

LOW, HIGH = -.018, .022      # m from the wrist, along the hand: the forearm ends, the hand starts. Short on purpose: the forearm stays a full tube down to the joint
REST = {'male': 0.0541, 'female': 0.0471}      # m from the wrist to the floor under the hand
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def edges(r):
    e = np.concatenate([r.tri[:, [0, 1]], r.tri[:, [1, 2]], r.tri[:, [2, 0]]]); return np.unique(np.sort(e, 1), axis=0)

def loops(r):
    """The open edges of the skin, one array of points for each closed line."""
    e = np.sort(np.concatenate([r.tri[:, [0, 1]], r.tri[:, [1, 2]], r.tri[:, [2, 0]]]), 1); e = e[e[:, 0] != e[:, 1]]; e, n = np.unique(e, axis=0, return_counts=True); near = {}
    for a, b in e[n == 1]: near.setdefault(a, []).append(b); near.setdefault(b, []).append(a)
    seen, out = set(), []
    for v in near:
        if v in seen: continue
        todo, line = [v], []
        while todo:
            q = todo.pop()
            if q in seen: continue
            seen.add(q); line.append(q); todo += near[q]
        out.append(np.array(line))
    return out

def seam(r, P, k, e, lo=-.010, hi=.046):
    """Lays the skin around the seam between hand and arm anew: evenly spread, without folds, on a smooth tube. Two open edges that face each other are closed."""
    k_ = r.h / 1.82; R, c = r.at['gripR' + k], r.at['wrist' + k]; q = (P - c) @ R; mine = r.weight[:, [i for i, j in enumerate(r.joints) if j.startswith(('fore', 'grip')) and j.endswith(k)]].sum(1) > .98
    near = mine & (np.abs(q[:, 0]) < .055 * k_) & (np.abs(q[:, 2]) < .055 * k_); zone = near & (q[:, 1] > lo * k_) & (q[:, 1] < hi * k_)
    wide = near & (q[:, 1] > (lo - .012) * k_) & (q[:, 1] < (hi + .008) * k_); mid = np.array([q[wide, 0].mean(), 0, q[wide, 2].mean()]); polar = lambda v: (np.arctan2(v[:, 2] - mid[2], v[:, 0] - mid[0]), np.hypot(v[:, 0] - mid[0], v[:, 2] - mid[2]))
    def terms(a, t): t = t / (.03 * k_); f = [np.ones_like(a)] + [g(m * a) for m in range(1, 4) for g in (np.cos, np.sin)]; return np.stack([x * t ** n for x in f for n in range(3)], 1)
    a, d = polar(q[wide]); A = terms(a, q[wide, 1]); w = np.ones(len(a))
    for _ in range(8): x = np.linalg.lstsq(A * w[:, None], d * w, rcond=None)[0]; w = 1 / np.maximum(np.abs(A @ x - d), .0015 * k_) ** .5
    ties = [l for l in loops(r) if zone[l].all() and len(l) > 12]; links = []
    for i, l in enumerate(ties):
        for m in ties[i + 1:]:
            for u, v in ((l, m), (m, l)): links.append(np.stack([u, v[((q[u][:, None] - q[v]) ** 2).sum(-1).argmin(1)]], 1))
    links = np.concatenate(links) if links else np.zeros((0, 2), int); E = np.concatenate([e] + [links] * 6); n = np.maximum(np.bincount(E.ravel(), minlength=len(P)), 1)[:, None]
    inside = zone & (np.bincount(e.ravel(), minlength=len(P)) > 0)
    keep = q.copy()
    for _ in range(500 if ties else 1):      # without open edges the skin is not folded: it only needs the round shape
        s = q if not ties else np.stack([np.bincount(E[:, 0], q[E[:, 1], c_], len(q)) + np.bincount(E[:, 1], q[E[:, 0], c_], len(q)) for c_ in range(3)], 1) / n; q[inside] = s[inside]
        a, d = polar(q[inside]); g = (terms(a, q[inside, 1]) @ x) / np.maximum(d, 1e-6); q[inside, 0] = mid[0] + (q[inside, 0] - mid[0]) * g; q[inside, 2] = mid[2] + (q[inside, 2] - mid[2]) * g
    if ties:      # closed: one edge goes to the points of the other, and the points it skips go onto the line between them
        l, m = ties[0], ties[1]; to = m[((q[l][:, None] - q[m]) ** 2).sum(-1).argmin(1)]; q[l] = q[to]; line = e[np.isin(e, l).all(1)]; a_, b_ = q[line[:, 0]], q[line[:, 1]]; d_ = b_ - a_
        for v in np.setdiff1d(m, to): t = np.clip(((q[v] - a_) * d_).sum(1) / np.maximum((d_ ** 2).sum(1), 1e-12), 0, 1)[:, None]; on = a_ + t * d_; q[v] = on[((on - q[v]) ** 2).sum(1).argmin()]
    f = np.minimum(smooth((keep[:, 1] / k_ - lo) / .012), smooth((hi - keep[:, 1] / k_) / .012))[:, None]; q = np.where(inside[:, None] & (not ties), keep * (1 - f) + q * f, q)      # no step where the old skin begins
    print(r.name, k, inside.sum(), 'points laid anew,', len(ties), 'open edges'); return c + q @ R.T

def turn(q, at, axis, a):
    """Turns points about a line, each by its own angle."""
    n = np.asarray(axis, float); n = n / np.linalg.norm(n); v = q - at; c, s = np.cos(a)[:, None], np.sin(a)[:, None]; return at + v * c + np.cross(n, v) * s + n * (v @ n)[:, None] * (1 - c)

FINGERS, TIPS, THUMB, OUT = 19, 5, 18, 22      # degrees: the fingers back at the knuckles and at the middle joint, the thumb up to the level of the palm and out to the side
ROLL, PAD, TIP = 7, .014, .176      # degrees the hand may roll, m the thumb's pad gives way, m where the fingers are apart

def unfold(r, P, k, e):
    """Opens the relaxed hand at its joints. The bones keep their shape: only the skin around a joint gives way."""
    g = r.joints.index('grip' + k); R, c = r.at['gripR' + k], r.at['grip' + k]; f = np.array([-1 if k == 'L' else 1, 1, 1]); q = (P - c) @ R * f; hand = r.weight[:, g] > .5; u = q[hand, 1].max() / .152; q = q / u; x, y, z = q.T      # thumb towards +x, fingers +y, back of the hand +z
    side = (x - z) * .7071; w = np.clip((side - .040) / .028, 0, 1); w = np.where((y > .045) & (x < .046 + .1 * (y - .045)), 0, w); w = np.where((y > .045) & (y < .085) & (x > .050) & (z < -.040), 1, w); w = np.where(hand & (y < .088), w, 0) * smooth((y + .055) / .035)
    n = np.maximum(np.bincount(e.ravel(), minlength=len(P)), 1)
    for _ in range(12): w = np.where(hand, .4 * w + .6 * (np.bincount(e[:, 0], w[e[:, 1]], len(w)) + np.bincount(e[:, 1], w[e[:, 0]], len(w))) / n, w)
    base = np.array([.020, -.045, -.022]); q = turn(q, base, (np.cos(np.radians(30)), -np.sin(np.radians(30)), 0), np.radians(THUMB) * w); q = turn(q, base, (0, 0, 1), -np.radians(OUT) * w)
    still = 1 - np.clip(w * 3, 0, 1) * (y < .088)
    q = turn(q, np.array([0, .098, -.012]), (1, 0, 0), np.radians(TIPS) * smooth((y - .082) / .032) * still * hand); q = turn(q, np.array([0, .046, .004]), (1, 0, 0), np.radians(FINGERS) * smooth((y - .020) / .052) * still * hand)
    return c + (q * u * f) @ R.T

def digits(r, q, k, e):
    """The four fingers: the points of each one beyond the webs. q: along the hand from the wrist, m on the man."""
    m = (r.weight[:, r.joints.index('grip' + k)] > .5) & (q[:, 1] > TIP); near = {v: [] for v in np.nonzero(m)[0]}; seen, out = set(), []
    for a, b in e[m[e].all(1)]: near[a].append(b); near[b].append(a)
    for v in near:
        todo, part = [v], []
        while todo:
            n = todo.pop()
            if n not in seen: seen.add(n); part.append(n); todo += near[n]
        if len(part) > 30: out.append(np.array(part))
    return out

def land(r, P, k, e):
    """Lays the open hand on the floor: the hand tips and rolls a little, each finger comes down from its own knuckle, and the flesh of the palm is pressed flat."""
    R, c, k_ = r.at['gripR' + k] * [1, 1, -1], r.at['wrist' + k], r.h / 1.82; q = (P - c) @ R / k_; hand = r.weight[:, r.joints.index('grip' + k)] > .5; y = q[:, 1]; out = 1 if k == 'R' else -1; x = q[:, 0] * out
    low = lambda z, m, n=4: np.sort(z[m & hand])[-n]; at = np.array([0, .10, 0]); best = None; balls, little, mound = (y > .10) & (y < .14) & (x < .045), (y > .03) & (y < .08) & (x < 0), (y > .03) & (y < .09) & (x > .015) & (x < .07)
    for tip in np.arange(-6, 12.1, 1):
        for roll in np.arange(0, ROLL + .1, 1):
            z = turn(turn(q, at, (1, 0, 0), np.full(len(q), np.radians(tip))), at, (0, 1, 0), np.full(len(q), np.radians(roll * out))); v = [low(z[:, 2], balls), low(z[:, 2], little), low(z[:, 2], mound) - PAD]; bad = max(v) - min(v) + 1e-5 * (abs(tip) + abs(roll))
            if best is None or bad < best[0]: best = bad, tip, roll, z
    z = best[3]; floor = max(low(z[:, 2], balls), low(z[:, 2], little), low(z[:, 2], mound) - PAD) - .002; fingers = digits(r, z, k, e); told = []
    lines = [np.polyfit(z[f, 1], z[f, 0], 1) for f in fingers]; near = np.stack([np.exp(-((z[:, 0] - np.polyval(l, z[:, 1])) / .008) ** 2) + 1e-9 for l in lines], 1)
    for n, f in enumerate(fingers): near[f] = 0; near[f, n] = 1
    near /= near.sum(1, keepdims=True); ramp = smooth((y - .095) / .045) * hand * (1 - smooth((x - .055) / .015) * (y < .16)); angle = np.zeros(len(fingers)); knuckle = np.array([0, .118, floor - .030])
    for _ in range(12):      # each finger until its tip touches
        v = turn(z, knuckle, (1, 0, 0), (near @ angle) * ramp)
        for n, f in enumerate(fingers): pad = f[v[f, 1] > v[f, 1].max() - .030]; angle[n] += .8 * (floor - .001 - np.sort(v[pad, 2])[-3]) / .09
    z = turn(z, knuckle, (1, 0, 0), (near @ angle) * ramp); soft = .004 + .005 * smooth((x - .005) / .02) * (y < .10); z[:, 2] = floor - soft * np.logaddexp(0, (floor - z[:, 2]) / soft)
    rests = lambda z, m: np.sort(z[m][:, 2])[-int(m.sum() * .02) - 1]; shift = REST[r.sex] / k_ - rests(z, hand & (y > HIGH))      # as thick as the library's flat hand (Body.lay): the arms reach as far
    s = smooth((y + .02) / .06)[:, None]; m = hand | (y > -.02) & (np.hypot(q[:, 0], q[:, 2]) < .07) & (y < .06); q = np.where(m[:, None], q * (1 - s) + (z + [0, 0, shift]) * s, q); print(r.name, k, 'uneven', round(1000 * best[0], 1), 'mm, tipped', best[1], 'rolled', best[2], 'fingers', np.degrees(angle).round().tolist(), 'moved', round(1000 * shift), 'mm'); return c + (q * k_) @ R.T

def bend(r, name, low=LOW, high=HIGH):
    J = r.joints.index; W = np.concatenate([r.weight, np.zeros((len(r.rest), 2))], 1); P = r.rest.copy(); e = edges(r); e = e[e[:, 0] != e[:, 1]]
    for i, k in enumerate('LR'):
        g, f = J('grip' + k), [J(f'fore{j}{k}') for j in range(3)]; mine = (W[:, f].sum(1) + W[:, g]) > .98; t = (r.rest - r.at['wrist' + k]) @ r.at['gripR' + k][:, 1]; k_ = r.h / 1.82
        P = land(r, seam(r, unfold(r, P, k, e), k, e), k, e)
        t = (P - r.at['wrist' + k]) @ r.at['gripR' + k][:, 1]; s = np.clip((t / k_ - low) / (high - low), 0, 1); s = .5 * s + .5 * smooth(s); near = mine & (s > 0) | mine & (W[:, g] > 0); s = np.where(t < low * k_, 0, s); fore = W[:, f]; fore = np.where(fore.sum(1, keepdims=True) > 1e-6, fore / np.maximum(fore.sum(1, keepdims=True), 1e-9), [0, 0, 1])
        a, c, h = np.maximum(0, 1 - 2 * s), 1 - np.abs(2 * s - 1), np.maximum(0, 2 * s - 1); total = W[:, f].sum(1) + W[:, g]
        fore = np.where((t > -.03 * k_)[:, None], [0, 0, 1], fore); W[np.ix_(near, f)] = (fore * (a * total)[:, None])[near]; W[near, g] = (h * total)[near]; W[near, len(r.joints) + i] = (c * total)[near]
    joints = r.joints + ['carpL', 'carpR']; spans, bones, bind = [], [], []
    for v in range(len(P)):
        ids = np.nonzero(W[v] > 1e-4)[0]; w = W[v, ids] / W[v, ids].sum(); spans.append(len(ids))
        for j, x in zip(ids, w):
            q = P[v]; o = joints[j]
            if o.startswith('grip'): q = (q - r.at[o]) @ r.at['gripR' + o[-1]]
            bones.append(j); bind.append(np.append(q * x, x))
    raw = lambda key: r.raw[(o := r.header['layout'][key])[0]:o[0] + o[1]]
    parts = dict(weld=raw('weld'), uv=raw('uv'), indices=raw('indices'), spans=np.array(spans, np.uint8).tobytes(), bones=np.array(bones, np.uint8).tobytes(), bind=np.array(bind, '<f4').tobytes()); layout, out = {}, b''
    for k, v in parts.items(): layout[k] = [len(out), len(v)]; out += v + b'\0' * (-len(v) % 4)
    (ROOT / f'data/rigs/{name}.bin').write_bytes(out); (ROOT / f'data/rigs/{name}.json').write_text(json.dumps({**r.header, 'joints': joints, 'layout': layout}, separators=(',', ':')))
    print(name, max(spans), 'rows at most')

if __name__ == '__main__':
    for sex in ('male', 'female'): bend(Rig(f'body-palm-{sex}'), f'body-palm-bend-{sex}')
