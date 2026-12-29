"""python3 motions/skin.py retouches data/skins/*.jpg: the pictures have a dark, jagged line around the wrist, where the hand was joined to the arm.
Around the wrist the colour of the arm now runs into the colour of the hand. Reads skins/<sex>.orig.jpg next to the library's own picture, made on the first run."""
import shutil, subprocess
import numpy as np
from rig import Rig, ROOT
FROM, TO, SOFT = {'male': -.018, 'female': -.004}, {'male': .040, 'female': .036}, .007      # m along the hand, from the wrist

def read(p): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'rawvideo', '-pix_fmt', 'gray', '-']), np.uint8).reshape(2048, 2048).astype(float)
def write(p, T): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', '2048x2048', '-i', '-', '-q:v', '2', str(p)], input=np.clip(np.round(T), 0, 255).astype(np.uint8).tobytes(), check=True)
def ease(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def pixels(uv, X):
    """All pixels of the triangles, a little over their edges, with the place on the body of each: x, y, place, how far outside."""
    out = []
    for a, x in zip(uv * 2048 - .5, X):
        lo, hi = np.floor(a.min(0) - 3).astype(int), np.ceil(a.max(0) + 3).astype(int); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)), -1).reshape(-1, 2)
        D = np.stack([a[1] - a[0], a[2] - a[0]], 1)
        if abs(np.linalg.det(D)) < 1e-9: continue
        w = (g - a[0]) @ np.linalg.inv(D).T; w = np.concatenate([1 - w.sum(1, keepdims=True), w], 1); c = np.clip(w, 0, None); c /= c.sum(1, keepdims=True); far = np.linalg.norm(c @ a - g, axis=1); m = far < 2.6
        out.append(np.concatenate([g[m], c[m] @ x, far[m, None]], 1))
    return np.concatenate(out)

def retouch(sex):
    p = ROOT / f'data/skins/{sex}.jpg'; first = p.with_suffix('.orig.jpg')
    if not first.exists(): shutil.copy(p, first)
    T = read(first); new, near = T.copy(), np.full(T.shape, 9.); r = Rig(f'body-palm-bend-{sex}'); raw = r.header['layout']['indices']; tri = np.frombuffer(r.raw[raw[0]:sum(raw)], np.uint16).astype(int).reshape(-1, 3); lo, hi = FROM[sex], TO[sex]
    for k in 'LR':
        q = ((r.rest - r.at['wrist' + k]) @ r.at['gripR' + k])[r.weld]; ok = (np.hypot(q[:, 0], q[:, 2]) < .062) & (q[:, 1] > lo - .035) & (q[:, 1] < hi + .03); t = tri[ok[tri].all(1)]; X = pixels(r.uv[t], q[t]); X = X[(X[:, 0] >= 0) & (X[:, 0] < 2048) & (X[:, 1] >= 0) & (X[:, 1] < 2048)]
        x, y = X[:, 0].astype(int), X[:, 1].astype(int); s = X[:, 3]; mid = X[:, [2, 4]].mean(0); ang = np.arctan2(X[:, 4] - mid[1], X[:, 2] - mid[0]); C = T[y, x]; real = X[:, 5] < .5; bins = np.linspace(-np.pi, np.pi, 181)
        def side(m):      # the usual colour around the arm on one side of the line, without its darkest creases
            c, a = C[m & real], ang[m & real]; v = np.array([np.average(c, weights=np.exp(-((a - b + np.pi) % (2 * np.pi) - np.pi) ** 2 / (2 * .07 ** 2)) + 1e-9) for b in bins]); return np.interp(ang, bins, np.maximum(v, np.median(v) - 22))
        A, H = side((s < lo) & (s > lo - .02)), side((s > hi) & (s < hi + .02)); w = ease((s - lo) / (hi - lo)); f = ease((s - lo + SOFT) / SOFT) * ease((hi + SOFT - s) / SOFT); v = C * (1 - f) + (A * (1 - w) + H * w) * f
        for i in np.nonzero(f > 0)[0]:
            if X[i, 5] < near[y[i], x[i]]: near[y[i], x[i]] = X[i, 5]; new[y[i], x[i]] = v[i]
    write(p, new); print(sex, int((new != T).sum()), 'pixels')

if __name__ == '__main__': [retouch(s) for s in ('male', 'female')]
