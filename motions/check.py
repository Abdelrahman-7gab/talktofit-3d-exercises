"""Checks every built clip against its own files: python3 motions/check.py [ids]. Prints what is wrong, worst first in each line.

gear   how deep a frame, bar or weight goes into the body (hands are left out)
pad    the same for pads, where soft skin gives way a little
arms   how deep the hands and forearms are inside the trunk, head or legs
floor  how far the skin goes under the floor
feet   how far a foot slides while it stands on the floor
"""
import os
for q in ('VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(q, '1')
import json, struct, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from gym import cloud, matrix, part
from rig import Rig, ROOT
RIGS = {}

def read(path):
    raw = path.read_bytes(); start = struct.unpack('<I', raw[4:8])[0]; h = json.loads(raw[8:start])
    return h, lambda k: np.frombuffer(raw[start + h['layout'][k][0]:start + sum(h['layout'][k])], '<f4')

PADS = (0x3A4048, 0x2B2F36, 0x46617F, 0x3A516B, 0x6F93B8, 0x4A5560)
def soft(c): return np.isin(c, PADS)

def outward(r):
    """Which way the skin faces at every point, without the small creases between muscles."""
    if not hasattr(r, 'out'):
        q, t = r.rest, r.tri; f = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); m = np.zeros_like(q); [np.add.at(m, t[:, c], f) for c in range(3)]; own = r.weight.argmax(1); out = m.copy()
        for o in np.unique(own): k = np.nonzero(own == o)[0]; out[k] = np.concatenate([(((q[k[x:x + 800], None] - q[k][None]) ** 2).sum(2) < .022 ** 2) @ m[k] for x in range(0, len(k), 800)])
        r.out = out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]
    return r.out

def equipment(h, a, M, J, key='good'):
    """For every frame: the points of all equipment, how soft it is there, and what it is."""
    still = []
    if h.get('stationary'): p, c = cloud(h['stationary']); still.append((p, soft(c), 'the frame'))
    for name, *at in h.get('pieces', []): p, c = cloud(name); still.append((p @ matrix(at[3:]).T + at[:3], soft(c), name))
    parts = h.get('parts', []); ends = a(key + 'Parts').reshape(len(M), -1, 6).astype(float) if key + 'Parts' in h['layout'] else np.zeros((len(M), 0, 6)); rigid = a(key + 'Rigid').reshape(len(M), -1, 7).astype(float) if h.get('rigid') else None
    for p in parts[ends.shape[1]:]: q = part(*p[:3], np.array(p[4:7]), np.array(p[7:10])); still.append((q, np.full(len(q), p[3] in PADS), 'a fixed part'))
    bar = a(key + 'Bar').reshape(-1, 3) if h.get('prop') and not h.get('propJoints') else None
    def at(i):
        out = list(still)
        for p, e in zip(parts, ends[i]): q = part(*p[:3], e[:3], e[3:]); out.append((q, np.full(len(q), p[3] in PADS or p[1] < .008), 'a moving part'))
        for j, name in enumerate(h.get('rigid', [])): p, c = cloud(name); x = rigid[i, j]; out.append((p @ matrix(x[3:]).T + x[:3], soft(c), name))
        if h.get('prop'):
            p, c = cloud(h['prop']); s = soft(c) & (h['prop'] in ('backpack', 'medball'))
            for G in [M[i][J.index(j)] for j in h.get('propJoints', [])]: out.append((p @ G[:, :3].T + G[:, 3], s, 'the weight'))
            if bar is not None: out.append((p + bar[i], s, 'the bar'))
        return out
    return at

def sunk(points, boxes, skin, nor):
    """How deep points of equipment are under the skin. boxes: lowest and highest corner of every bone's skin."""
    k = np.nonzero(((points[:, None] > boxes[0]) & (points[:, None] < boxes[1])).all(2).any(1))[0]; j = np.zeros(len(k), int); d2 = np.zeros(len(k)); q = (skin ** 2).sum(1)
    if not len(k): return d2, k, j
    for x in range(0, len(k), 1000): p = points[k[x:x + 1000]]; D = q - 2 * p @ skin.T; j[x:x + 1000] = D.argmin(1); d2[x:x + 1000] = D.min(1) + (p ** 2).sum(1)
    d = np.sqrt(np.maximum(d2, 0)); v = skin[j] - points[k]; along = (v * nor[j]).sum(1); return np.where((along > .6 * d) & (d < .14), along, 0), k, j

def inside(points, tri):
    """Points inside a closed skin: how often a ray to the side crosses it."""
    d = np.array([.0131, .0277, 1.0]); a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; lo, hi = tri[..., :2].min(1) - .02, tri[..., :2].max(1) + .02; out = np.zeros(len(points), bool)
    for i, p in enumerate(points):
        k = np.nonzero((p[0] > lo[:, 0] - .05) & (p[0] < hi[:, 0] + .05) & (p[1] > lo[:, 1] - .05) & (p[1] < hi[:, 1] + .05))[0]; s = p - a[k]; e1, e2 = b[k] - a[k], c[k] - a[k]; q = np.cross(d, e2); det = (e1 * q).sum(1); det[np.abs(det) < 1e-12] = 1e-12
        u = (s * q).sum(1) / det; r = np.cross(s, e1); w = r @ d / det; t = (e2 * r).sum(1) / det; out[i] = ((u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0)).sum() % 2
    return out

def check(args):
    ex, sex, group = args; h, a = read(ROOT / f"data/clips/{ex}-{sex}.bin")
    if h['rig'] not in RIGS: RIGS[h['rig']] = Rig(h['rig'])
    r = RIGS[h['rig']]; J = r.joints; n = len(J); M = a('good').reshape(-1, n, 3, 4).astype(float); own = np.array(J)[r.weight.argmax(1)]; keys = len(M) - 1; bad = []
    names = np.array([x.rstrip('LR').rstrip('012') for x in own]); most = {}; frames = np.unique(np.linspace(0, keys, 13).astype(int)[:-1]); skins = {i: r.pose(M[i]) for i in frames}
    grip = np.array([J.index('grip' + k) for k in 'LR']); touch = np.nonzero((names != 'grip') & (r.weight[:, grip].sum(1) < .05))[0][::4]; nor = outward(r)[touch]; bone = r.weight.argmax(1)[touch]; at = equipment(h, a, M, J)
    for i, s in skins.items():
        p = s[touch]; tree = np.array([p[bone == o].min(0) for o in np.unique(bone)]), np.array([p[bone == o].max(0) for o in np.unique(bone)]); n_ = np.einsum('kij,kj->ki', M[i][bone][:, :, :3], nor)
        for q, pad, what in at(i):
            depth, k, j = sunk(q, tree, p, n_)
            if not len(depth): continue
            for kind in (False, True):
                m = pad[k] == kind
                if m.any():
                    e = np.sort(depth[m]); e = e[-min(len(e), 2)]; x = np.nonzero(m)[0][depth[m].argmax()]
                    if e > most.get(kind, (0,))[0]: most[kind] = (e, f'{own[touch[j[x]]]} in {what} at {i / keys:.2f}')
    if most.get(False, (0,))[0] > .012: bad.append(f'gear {1000 * most[False][0]:.0f} mm: {most[False][1]}')
    if most.get(True, (0,))[0] > .035: bad.append(f'pad {1000 * most[True][0]:.0f} mm: {most[True][1]}')
    arm = np.nonzero(np.isin(names, ('grip', 'fore', 'carp')))[0][::61]; solid = ~np.isin(names, ('grip', 'fore', 'carp', 'upper')); T = r.tri[solid[r.tri].all(1)]; worst, at = 0, 0
    for i in frames[::3]:
        s = skins[i]; near = s[solid][::5]; face = {i: np.einsum('kij,kj->ki', M[i][r.weight.argmax(1)[solid][::5]][:, :, :3], outward(r)[solid][::5])}; pts = s[arm]; pts = pts[((pts > s[solid].min(0)) & (pts < s[solid].max(0))).all(1)]
        if len(pts):
            q = pts[inside(pts, s[T])]
            if len(q):
                # a ray can leave through the open shoulder: only points behind the skin count
                v = [near - x for x in q]; e = [np.linalg.norm(x, axis=1) for x in v]; c = [x.argmin() for x in e]; ok = np.array([v[y][z] @ face[i][z] > .5 * e[y][z] for y, z in enumerate(c)]); q = q[ok]; d = np.array([e[y][z] for y, z in enumerate(c) if ok[y]] or [0.]); d = np.sort(d)[-max(1, len(arm) // 40):].min() * (len(q) > len(arm) * .03)
                if d > worst: worst, at = d, i
    if worst > .020: bad.append(f'arms {1000 * worst:.0f} mm at {at / keys:.2f}')
    low = min(s[:, 1].min() for s in skins.values())
    if low < -.022: bad.append(f'floor {-1000 * low:.0f} mm')
    if group != 'r_cardio':
        f = np.nonzero(names == 'foot')[0][::7]; P = np.array([np.einsum('vj,vjc->vc', np.ones((len(f), 1)), r.pose(m)[f][:, None]) for m in M[::2]]); slide = 0
        for k in 'LR':
            q = P[:, own[f] == 'foot' + k]; d = q[:, :, 1] < .006; both = d[1:] & d[:-1]; step = np.linalg.norm((q[1:] - q[:-1])[..., [0, 2]], axis=-1); slide = max(slide, np.where(both, step, 0).max())
        if slide > .012: bad.append(f'feet {1000 * slide:.0f} mm a step')
    return ex, sex, bad

def wrong(args):
    """Equipment that goes much deeper into the body in a wrong form than in the correct one."""
    ex, sex, _ = args; h, a = read(ROOT / f"data/clips/{ex}-{sex}.bin"); bad = []
    if h['rig'] not in RIGS: RIGS[h['rig']] = Rig(h['rig'])
    r = RIGS[h['rig']]; J = r.joints; own = np.array(J)[r.weight.argmax(1)]; grip = [J.index('grip' + k) for k in 'LR']
    touch = np.nonzero(~np.char.startswith(own.astype(str), 'grip') & (r.weight[:, grip].sum(1) < .05))[0][::4]; nor = outward(r)[touch]; bone = r.weight.argmax(1)[touch]; deep = {}
    for key in ['good'] + [k for k, v in h['paths'].items() if k == v and k != 'good']:
        M = a(key).reshape(-1, len(J), 3, 4).astype(float); at = equipment(h, a, M, J, key); most = {False: (0, ''), True: (0, '')}
        for i in np.linspace(0, len(M) - 1, 7).astype(int)[:-1]:
            p = r.pose(M[i])[touch]; tree = np.array([p[bone == o].min(0) for o in np.unique(bone)]), np.array([p[bone == o].max(0) for o in np.unique(bone)]); n = np.einsum('kij,kj->ki', M[i][bone][:, :, :3], nor)
            for q, pad, what in at(i):
                depth, k, j = sunk(q, tree, p, n)
                for kind in (False, True):
                    m = pad[k] == kind
                    if m.sum() > 1:
                        e = np.sort(depth[m])[-2]
                        if e > most[kind][0]: most[kind] = e, f'{own[touch[j[np.nonzero(m)[0][depth[m].argmax()]]]]} in {what} at {i / (len(M) - 1):.2f}'
        deep[key] = most
        for kind, name, limit in ((False, 'gear', .030), (True, 'pad', .050)):
            if key != 'good' and most[kind][0] > max(limit, deep['good'][kind][0] + .012): bad.append(f'{key}: {name} {1000 * most[kind][0]:.0f} mm, {most[kind][1]}')
    return ex, sex, bad

if __name__ == '__main__':
    want = [x for x in sys.argv[1:] if x != 'wrong']; job = wrong if 'wrong' in sys.argv else check; todo = [(e['id'], s, e['set']) for e in json.loads((ROOT / 'data/catalog.json').read_text()) for s in ('male', 'female') if not want or e['id'] in want]; fail = 0
    with ProcessPoolExecutor(9) as pool:
        for ex, sex, bad in pool.map(job, todo, chunksize=4):
            if bad: fail += 1; print(f'{ex:44}{sex:7}', '; '.join(bad))
    print(len(todo), 'clips checked,', fail, 'with something to look at')
