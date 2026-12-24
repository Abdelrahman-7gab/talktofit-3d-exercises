"""Prepares the bodies: python3 motions/bodies.py <folder with the original rigs>
Sets new skin weights around the hips, and makes an open hand that lies flat on the floor."""
import json, sys
from pathlib import Path
import numpy as np
from rig import Rig, ROOT
from body import CENTRES

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def hips(r):
    """The thigh takes over from the pelvis around the hip joint, not up at the waist."""
    W = r.weight.copy(); J = r.joints.index; P, h = r.rest, r.h; c = CENTRES[r.sex]['hip']
    ids = [J('pelvis'), J('thighL'), J('thighR')]; total = W[:, ids].sum(1)
    x, y, z = P[:, 0], P[:, 1] - c[1], P[:, 2] - c[2]
    back = smooth((-z / h + .035) / .07)
    top = (.030 + .012 * back) * h; low = -(.030 + .022 * back) * h
    leg = smooth((top - y) / (top - low))
    crotch = c[1] - .062 * h
    mid = smooth(np.abs(x) / (.022 * h)); leg *= mid + (1 - mid) * smooth((crotch - P[:, 1]) / (.045 * h))
    keep = sum(W[:, J(n)] for n in ('shinL', 'shinR', 'footL', 'footR')) > 0
    side = np.where(x < 0, 0, 1); m = (total > 0) & ~keep
    W[m, ids[0]] = (total * (1 - leg))[m]; W[m, ids[1]] = (total * leg * (side == 0))[m]; W[m, ids[2]] = (total * leg * (side == 1))[m]
    # Even out the change along the skin.
    e = np.unique(np.sort(np.concatenate([r.tri[:, [0, 1]], r.tri[:, [1, 2]], r.tri[:, [2, 0]]]), 1), axis=0)
    near = m & (np.abs(y) < .11 * h); n = np.bincount(e.ravel(), minlength=len(P))[:, None]
    for _ in range(25):
        S = np.zeros((len(P), 3)); np.add.at(S, e[:, 0], W[e[:, 1]][:, ids]); np.add.at(S, e[:, 1], W[e[:, 0]][:, ids]); S /= np.maximum(n, 1)
        T = .5 * W[:, ids] + .5 * S; T *= (total / np.maximum(T.sum(1), 1e-9))[:, None]
        W[np.ix_(near, ids)] = T[near]
    return W

def flat_hands(r, bind):
    for s, k in ((-1, 'L'), (1, 'R')):
        m = (r.bones == r.joints.index('grip' + k)) & (r.bind[:, 3] > .95); q = bind[m, :3]
        q[:, 0] *= s; size = q[:, 1].max() / .152     # thumb towards +x, palm towards -z
        w = smooth((q[:, 0] / size - .026) / .030) * (q[:, 1] < .088 * size); px, pz = .030 * size, -.012 * size
        a = np.radians(44) * w; x, z = q[:, 0] - px, q[:, 2] - pz      # the thumb turns out, next to the hand
        q[:, 0], q[:, 2] = px + x * np.cos(a) - z * np.sin(a), pz + x * np.sin(a) + z * np.cos(a)
        edges = np.linspace(-.058, .153, 26) * size; mid = (edges[1:] + edges[:-1]) / 2; core = np.abs(q[:, 0]) < .045 * size
        pick = lambda a0, b0: q[core & (q[:, 1] > a0) & (q[:, 1] <= b0), 2]
        low = np.array([np.percentile(v, 4) if len(v := pick(a0, b0)) > 5 else np.nan for a0, b0 in zip(edges, edges[1:])])
        ok = ~np.isnan(low); low = np.interp(mid, mid[ok], low[ok]); low = np.convolve(np.pad(low, 1, 'edge'), [.25, .5, .25], 'valid')
        level = np.interp(q[:, 1] / size, [-.05, .0, .09, .152], [-.046, -.052, -.050, -.046]) * size
        q[:, 2] += (level - np.interp(q[:, 1], mid, low)) * smooth((q[:, 1] / size + .055) / .05)
        q[:, 0] *= s; bind[m, :3] = q

def write(r, name, W, flat=False):
    spans, bones, bind = [], [], []; old = r.bind.copy()
    if flat: flat_hands(r, old)
    start = np.concatenate([[0], np.cumsum(r.spans)])
    grips = {i for i, n in enumerate(r.joints) if n.startswith('grip')}
    for v in range(len(r.spans)):
        rows = [(b, old[c]) for c in range(start[v], start[v + 1]) if (b := r.bones[c]) in grips]
        rows += [(j, np.append(r.rest[v] * W[v, j], W[v, j])) for j in np.nonzero(W[v] > 1e-4)[0] if j not in grips]
        spans.append(len(rows)); bones += [b for b, _ in rows]; bind += [x for _, x in rows]
    n = lambda key: r.raw[(o := r.header['layout'][key])[0]:o[0] + o[1]]
    parts = dict(weld=n('weld'), uv=n('uv'), indices=n('indices'), spans=np.array(spans, np.uint8).tobytes(), bones=np.array(bones, np.uint8).tobytes(), bind=np.array(bind, '<f4').tobytes())
    layout, out = {}, b''
    for k, v in parts.items(): layout[k] = [len(out), len(v)]; out += v + b'\0' * (-len(v) % 4)
    (ROOT / f'data/rigs/{name}.bin').write_bytes(out)
    (ROOT / f'data/rigs/{name}.json').write_text(json.dumps({**r.header, 'layout': layout}, separators=(',', ':')))

if __name__ == '__main__':
    source = Path(sys.argv[1])
    for sex in ('male', 'female'):
        for name in ('grip', 'overhead'): r = Rig(f'exercise-human-v2-{name}-{sex}', source); write(r, f'body-{name}-{sex}', hips(r))
        r = Rig(f'exercise-human-v2-palm-{sex}', source); W = hips(r)
        write(r, f'body-palm-{sex}', W); write(r, f'body-palm-flat-{sex}', W, True)
