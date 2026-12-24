"""Which hands let go: python3 motions/hold.py [ids]. How far (mm) each palm is from the nearest equipment, smallest and largest over the movement.

lets go   a hand that holds something in one part of the movement and is away from it in another
alone     one hand holds the weight and the other one is empty
empty     neither hand is on the bar, weight, band or cable that moves
"""
import os
for q in ('VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(q, '1')
import json, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from check import read, equipment, RIGS
from rig import Rig, ROOT

def dist(args):
    ex, sex = args; h, a = read(ROOT / f'data/clips/{ex}-{sex}.bin'); r = RIGS.setdefault(h['rig'], None) or Rig(h['rig']); RIGS[h['rig']] = r; J = r.joints; n = len(J); M = a('good').reshape(-1, n, 3, 4).astype(float); at = equipment(h, a, M, J); own = r.weight.argmax(1)
    at_ = np.unique(np.linspace(0, len(M) - 1, 13).astype(int)[:-1]); palm = [np.nonzero(own == J.index('grip' + k))[0][::9] for k in 'LR']; out = []
    for i in at_:
        s = r.pose(M[i]); parts = at(i); row = []
        for p in palm:
            q = s[p]; best = 9.
            for w, _, _ in parts:
                w = w[((w > q.min(0) - .15) & (w < q.max(0) + .15)).all(1)]
                if len(w): best = min(best, np.sqrt(max(0, ((w ** 2).sum(1)[:, None] + (q ** 2).sum(1) - 2 * w @ q.T).min())))
            row.append(min(best, .15))
        out.append(row)
    d = np.array(out) * 1000; return ex, sex, d.min(0), d.max(0), bool(h.get('prop')), len(h.get('parts', [])), [round(float(x), 2) for x in (at_ / (len(M) - 1))[d.max(1) > 45][:4]]

if __name__ == '__main__':
    ids = [e['id'] for e in json.loads((ROOT / 'data/catalog.json').read_text())]; want = sys.argv[1:]; jobs = [(i, s) for i in ids if not want or i in want for s in ('male', 'female')]
    with ProcessPoolExecutor(8) as pool: res = list(pool.map(dist, jobs, chunksize=6))
    for ex, sex, lo, hi, prop, parts, when in res:
        kind = [('holds' if b < 30 else 'lets go' if a < 25 and b > 45 else 'loose' if a < 30 else 'empty') for a, b in zip(lo, hi)]
        if 'lets go' in kind or (prop or parts) and len(set(kind)) > 1 or prop and kind == ['empty', 'empty']: print(f'{ex:52s} {sex:6s} L {lo[0]:3.0f}..{hi[0]:3.0f} {kind[0]:8s} R {lo[1]:3.0f}..{hi[1]:3.0f} {kind[1]:8s} {when}')
