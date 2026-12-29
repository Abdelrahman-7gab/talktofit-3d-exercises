"""How deep a body goes into itself, in metres: what no real body can do.

legs    one leg in the other            lap     a thigh, shin or foot in the trunk or head
arms    a forearm or hand in the trunk, head or legs      cross   one forearm or hand in the other"""
import numpy as np

# How much deeper than the good form a mistake may go. Soft parts touch in a deep squat, so a little is right.
ROOM = dict(legs=.008, lap=.025, arms=.015, cross=.012)
# What is never a fault, however the good form does.
FREE = dict(legs=.010, lap=.030, arms=.020, cross=.020)
# How much of a mistake is tried, most first.
SHARES = (1., .85, .7, .55, .42, .3)


def deep(p, skin, nor):
    """The fifth deepest point of p under the skin."""
    lo, hi = skin.min(0), skin.max(0); p = p[((p > lo) & (p < hi)).all(1)]
    if len(p) < 5: return 0.
    j = ((p ** 2).sum(1)[:, None] + (skin ** 2).sum(1) - 2 * p @ skin.T).argmin(1); d = np.linalg.norm(skin[j] - p, axis=1); along = ((skin[j] - p) * nor[j]).sum(1)
    x = np.sort(np.where((along > .6 * d) & (d < .16), along, 0)); return float(x[-5])


def parts(r):
    """The skin of each part, once per body."""
    if hasattr(r, 'inside'): return r.inside
    from check import outward
    if not hasattr(r, 'out'): outward(r)
    joint = r.weight.argmax(1); r.face = r.out.copy()       # which way the skin faces, in the axes of its joint: hands are stored in their own
    for i, n in enumerate(r.joints):
        if n.startswith('grip'): r.face[joint == i] = r.out[joint == i] @ r.at['gripR' + n[-1]]
    own = np.array(list(r.joints))[joint].astype(str); base = np.array([o.rstrip('LR').rstrip('012') for o in own]); side = np.array([o.rstrip('012')[-1:] for o in own]); firm = r.weight.max(1) > .85
    leg = np.isin(base, ('thigh', 'shin', 'foot', 'toe', 'toes')); fore = np.isin(base, ('fore', 'grip', 'carp')); trunk = ~leg & ~fore & ~np.isin(base, ('upper',)); take = lambda m, step: np.nonzero(m)[0][::step]
    r.inside = dict(legL=take(leg & firm & (side == 'L'), 3), legR=take(leg & firm & (side == 'R'), 3), legs=take(leg & firm, 4), trunk=take(trunk & firm & (base != 'pelvis') & (base != 'hips'), 3),
                    foreL=take(fore & firm & (side == 'L'), 9), foreR=take(fore & firm & (side == 'R'), 9), solid=take((trunk | leg) & firm, 3))
    return r.inside


def inside(r, Ms, moments=18):
    """The deepest of each kind over the movement. Ms: (frames, joints, 3, 4)."""
    S = parts(r); own = r.weight.argmax(1); most = dict(legs=0., lap=0., arms=0., cross=0.)
    for i in np.unique(np.linspace(0, len(Ms) - 1, moments).astype(int)):
        M = np.asarray(Ms[i], float); s = r.pose(M)
        def of(k): x = S[k]; return s[x], np.einsum('kij,kj->ki', M[own[x]][:, :, :3], r.face[x])
        L, R, T, G, FL, FR, B = (of(k) for k in ('legL', 'legR', 'trunk', 'legs', 'foreL', 'foreR', 'solid'))
        for k, v in dict(legs=min(deep(L[0], *R), deep(R[0], *L)), lap=deep(G[0], *T), arms=max(deep(FL[0], *B), deep(FR[0], *B)), cross=deep(FL[0], *FR)).items(): most[k] = max(most[k], v)
    return most


def excess(good, wrong):
    """What a mistake goes into beyond what it may: {kind: metres}."""
    return {k: v for k, v in wrong.items() if v > max(FREE[k], good[k] + ROOM[k])}
