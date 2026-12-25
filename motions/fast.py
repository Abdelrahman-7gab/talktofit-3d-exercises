"""The arithmetic that solving a movement repeats hundreds of thousands of times, compiled by Numba.

The first run compiles it (a few seconds) and keeps the result beside this file; after that it loads at once.
Without Numba the same functions run as plain Python, and skin and nearest as numpy: the same movements, about three times slower.
"""
import math
import numpy as np

try:
    from numba import njit
    jit, compiled = njit(cache=True, error_model='numpy'), True
except ImportError:
    jit, compiled = lambda f: f, False


@jit
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

@jit
def vec(x, y, z):
    o = np.empty(3); o[0] = x; o[1] = y; o[2] = z; return o

@jit
def unit(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); return vec(v[0] / n, v[1] / n, v[2] / n)

@jit
def cross(a, b): return vec(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

@jit
def times(A, B):
    """A @ B"""
    o = np.empty((3, 3))
    for i in range(3):
        for j in range(3): o[i, j] = A[i, 0] * B[0, j] + A[i, 1] * B[1, j] + A[i, 2] * B[2, j]
    return o

@jit
def on(A, v):
    """A @ v"""
    return vec(A[0, 0] * v[0] + A[0, 1] * v[1] + A[0, 2] * v[2], A[1, 0] * v[0] + A[1, 1] * v[1] + A[1, 2] * v[2], A[2, 0] * v[0] + A[2, 1] * v[1] + A[2, 2] * v[2])

@jit
def rot(axis, deg):
    a = unit(axis); x, y, z = a[0], a[1], a[2]; t = math.radians(deg); s, c = math.sin(t), math.cos(t); d = 1 - c; o = np.empty((3, 3))
    o[0, 0] = c + x * x * d; o[0, 1] = x * y * d - z * s; o[0, 2] = x * z * d + y * s
    o[1, 0] = y * x * d + z * s; o[1, 1] = c + y * y * d; o[1, 2] = y * z * d - x * s
    o[2, 0] = z * x * d - y * s; o[2, 1] = z * y * d + x * s; o[2, 2] = c + z * z * d
    return o

@jit
def basis(axis, front):
    a = unit(axis); e = dot(front, a); f = unit(vec(front[0] - a[0] * e, front[1] - a[1] * e, front[2] - a[2] * e)); c = cross(a, f); o = np.empty((3, 3))
    for i in range(3): o[i, 0] = a[i]; o[i, 1] = f[i]; o[i, 2] = c[i]
    return o

@jit
def turn(a0, f0, a1, f1): return times(basis(a1, f1), basis(a0, f0).T)

@jit
def two_bone(a, c, la, lb, pole):
    d = vec(c[0] - a[0], c[1] - a[1], c[2] - a[2]); n = math.sqrt(dot(d, d)); reach = min(n, (la + lb) * .9995)
    d = vec(d[0] / n, d[1] / n, d[2] / n)
    x = (la * la - lb * lb + reach * reach) / (2 * reach)
    r = math.sqrt(max(0., la * la - x * x)); e = dot(pole, d)
    p = unit(vec(pole[0] - d[0] * e, pole[1] - d[1] * e, pole[2] - d[2] * e))
    return vec(a[0] + d[0] * x + p[0] * r, a[1] + d[1] * x + p[1] * r, a[2] + d[2] * x + p[2] * r), n - reach

@jit
def leg(hip, ankle, pole, thigh, shin, rest_thigh, rest_shin):
    """Knee and ankle, how far the ankle is out of reach, and the turns of thigh and shin."""
    front = vec(0., 0., 1.); knee, s = two_bone(hip, ankle, thigh, shin, pole); end = vec(ankle[0], ankle[1], ankle[2])
    if s > 0: u = unit(vec(ankle[0] - knee[0], ankle[1] - knee[1], ankle[2] - knee[2])); end = vec(knee[0] + u[0] * shin, knee[1] + u[1] * shin, knee[2] + u[2] * shin)
    side = cross(vec(end[0] - hip[0], end[1] - hip[1], end[2] - hip[2]), pole)
    a = vec(knee[0] - hip[0], knee[1] - hip[1], knee[2] - hip[2]); b = vec(end[0] - knee[0], end[1] - knee[1], end[2] - knee[2])
    return knee, end, s, turn(rest_thigh, front, a, cross(side, a)), turn(rest_shin, front, b, cross(side, b))

@jit
def around(bar, rest, axis):
    """The turn of a hand that holds a bar and follows this forearm."""
    e = dot(axis, bar); a = unit(vec(axis[0] - bar[0] * e, axis[1] - bar[1] * e, axis[2] - bar[2] * e)); c = cross(a, bar); o = np.empty((3, 3))
    for i in range(3):
        for j in range(3): o[i, j] = a[i] * rest[0, j] + bar[i] * rest[1, j] + c[i] * rest[2, j]
    return o

@jit
def follow(bar, rest, sh, grip, hand, upper, fore, pole, rounds):
    """Hand and forearm around a bar until they agree."""
    axis = unit(vec(grip[0] - sh[0], grip[1] - sh[1], grip[2] - sh[2])); q = rest
    for _ in range(rounds):
        q = around(bar, rest, axis); g = on(q, hand); wrist = vec(grip[0] - g[0], grip[1] - g[1], grip[2] - g[2])
        elbow, s = two_bone(sh, wrist, upper, fore, pole); axis = unit(vec(wrist[0] - elbow[0], wrist[1] - elbow[1], wrist[2] - elbow[2]))
    return q

@jit
def turned(fa, F0, Q):
    """How far the hand is turned about the forearm, in degrees."""
    a = unit(fa); side = cross(a, vec(0., 0., 1.)); q = on(Q, side); local = on(F0.T, q); e = dot(local, a)
    local = vec(local[0] - a[0] * e, local[1] - a[1] * e, local[2] - a[2] * e); side = unit(side)
    return math.degrees(math.atan2(dot(cross(side, local), a), dot(side, local)))

@jit
def arm(sh, grip, Q, pole, upper, fore, hand, ua, fa, left):
    """Elbow, wrist, grip, how far the hand is out of reach, the turns of the upper arm and of the three parts of the forearm, and the twist."""
    front = vec(0., 0., 1.); g = on(Q, hand); wrist = vec(grip[0] - g[0], grip[1] - g[1], grip[2] - g[2]); end = vec(grip[0], grip[1], grip[2])
    elbow, s = two_bone(sh, wrist, upper, fore, pole)
    if s > 0:
        u = unit(vec(wrist[0] - elbow[0], wrist[1] - elbow[1], wrist[2] - elbow[2])); wrist = vec(elbow[0] + u[0] * fore, elbow[1] + u[1] * fore, elbow[2] + u[2] * fore); end = vec(wrist[0] + g[0], wrist[1] + g[1], wrist[2] + g[2])
    hinge = cross(vec(wrist[0] - sh[0], wrist[1] - sh[1], wrist[2] - sh[2]), vec(-pole[0], -pole[1], -pole[2])); a = vec(elbow[0] - sh[0], elbow[1] - sh[1], elbow[2] - sh[2]); b = vec(wrist[0] - elbow[0], wrist[1] - elbow[1], wrist[2] - elbow[2])
    U = turn(ua, front, a, cross(hinge, a)); F0 = turn(fa, front, b, cross(hinge, b)); sign = -1. if left else 1.
    twist = (sign * turned(fa, F0, Q) + 60) % 360 - 60; F = np.empty((3, 3, 3)); share = (.12, .5, .85)
    for i in range(3): F[i] = times(F0, rot(fa, sign * twist * share[i]))
    return elbow, wrist, end, s, U, F, twist

@jit
def skin(M, owner, bones, bind, n):
    """Points of the skin, moved by the joints that own them."""
    o = np.zeros((n, 3))
    for k in range(len(owner)):
        m = M[bones[k]]; v = owner[k]; x, y, z, w = bind[k, 0], bind[k, 1], bind[k, 2], bind[k, 3]
        for c in range(3): o[v, c] += m[c, 0] * x + m[c, 1] * y + m[c, 2] * z + m[c, 3] * w
    return o

@jit
def nearest(p, q):
    """For every point of p the nearest of q."""
    at = np.zeros(len(p), np.int64)
    for i in range(len(p)):
        x, y, z = p[i, 0], p[i, 1], p[i, 2]; best = np.inf
        for j in range(len(q)):
            a, b, c = q[j, 0] - x, q[j, 1] - y, q[j, 2] - z; d = a * a + b * b + c * c
            if d < best: best = d; at[i] = j
    return at

if not compiled:        # loops over thousands of points are far too slow in plain Python
    def skin(M, owner, bones, bind, n):
        R = M[bones]; p = np.einsum('kij,kj->ki', R[:, :, :3], bind[:, :3]) + R[:, :, 3] * bind[:, 3:]
        return np.stack([np.bincount(owner, p[:, c], n) for c in range(3)], 1)

    def nearest(p, q): return ((p ** 2).sum(1)[:, None] + (q ** 2).sum(1) - 2 * p @ q.T).argmin(1)
