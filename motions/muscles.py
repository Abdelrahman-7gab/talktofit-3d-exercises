"""Muscle areas on the skin, set by hand from surface anatomy. Heights are shares of body height."""
import numpy as np

def areas(rig):
    P = rig.rest[rig.tri]; c = P.mean(1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    w = rig.weight[rig.tri].mean(1); J = {j: i for i, j in enumerate(rig.joints)}
    W = lambda *names: sum(w[:, J[x]] for x in names)
    u, v, z = np.abs(c[:, 0]) / rig.h, c[:, 1] / rig.h, c[:, 2] / rig.h
    out = np.sign(c[:, 0]); nx, nz = n[:, 0] * out, n[:, 2]
    f = rig.sex == 'female'
    trunk = W('chest', 'pelvis') > .5; thigh = W('thighL', 'thighR') > .5; shin = W('shinL', 'shinR') > .5
    # Along and around the arm.
    t = np.zeros(len(c)); front = np.zeros(len(c)); lateral = np.zeros(len(c))
    for s, k in ((-1, 'L'), (1, 'R')):
        m = c[:, 0] * s > 0; a, b = rig.at['shoulder' + k], rig.at['elbow' + k]; d = b - a; L = np.linalg.norm(d); d = d / L
        q = c[m] - a; t[m] = q @ d / L; r = q - np.outer(q @ d, d); out2 = np.cross(d, [0, 0, 1.]) * -s; out2 = np.array([s, 0, 0.]) - d * (d[0] * s)
        front[m] = r[:, 2]; lateral[m] = r @ (out2 / np.linalg.norm(out2))
    ang = np.degrees(np.arctan2(front, lateral))  # 90 front, 0 outside, -90 back
    arm = W('upperL', 'upperR') > .5; near = W('upperL', 'upperR') > .12
    ls = .795 if f else .782
    delt = near & (t > -.32) & (t < .47 - .0011 * np.abs(ang)) & (lateral > -.012)
    A = {}
    A['Side Delts'] = delt & (np.abs(ang) <= 38)
    A['Front Delts'] = delt & (ang > 38) & (ang < 125)
    A['Rear Delts'] = delt & (ang < -38)
    A['Biceps'] = arm & (t > .28) & (t < .97) & (ang > 25) & (ang < 165)
    A['Triceps'] = arm & (t > .22) & (t < .95) & ((ang <= 5) | (ang >= 172))
    A['Forearms'] = W('fore0L', 'fore0R', 'fore1L', 'fore1R') > .5
    A['Chest'] = trunk & (nz > .05) & (v > (.70 if f else .705)) & (v < .815) & (z > -.02)
    A['Core'] = trunk & (nz > .1) & (v > .515) & (v < (.70 if f else .705)) & (u < .052)
    A['Obliques'] = trunk & (v > .55) & (v < .69) & (u >= .052) & (nz > -.45)
    A['Glutes'] = (trunk | thigh) & (nz < .15) & (v > (.455 if f else .465)) & (v < .565) & (z < .012) & ~(nx < -.75)
    A['Lower Back'] = trunk & (nz < -.1) & (v >= .565) & (v < .665) & (u < .05)
    A['Lats'] = trunk & (nz < .25) & (v >= .60) & (v < .76) & (u >= .035) & (z < .02) & ~((v > .70) & (u < .055))
    A['Upper Back'] = trunk & (nz < 0) & (v >= .665) & (v < .79) & (u < .085)
    A['Traps'] = trunk & (v >= .79) & (z < .0) & (n[:, 1] + -nz > .2)
    inner = nx < -.45
    A['Quads'] = thigh & (v > .305) & (v < .515) & (nz > -.15) & ~(inner & (v > .36)) & (z > -.028)
    A['Adductors'] = thigh & (v > .36) & (v < .50) & inner
    A['Hamstrings'] = thigh & (v > .30) & (v < .475) & (nz < 0)
    # Calf: angle around the shin (0 outside, 90 front, 180 inside, -90 back). It ends at the grooves drawn on the skin, so the
    # inner head also counts where it bulges past the shin bone and shows from the front.
    around = np.degrees(np.arctan2(c[:, 2] / rig.h - (-.036 if f else -.040), u - (.063 if f else .077))); behind = np.where(around < -90, around + 360, around)
    level = [.13, .16, .17, .18, .20, .22, .24, .26, .275, .285]
    inside = np.interp(v, level, [180, 180, 172, 155, 126, 125, 130, 137, 155, 170] if f else [175, 175, 155, 132, 120, 116, 125, 145, 165, 180])
    outside = np.interp(v, level, [-18, -8, -5, -3, 0, 3, 5, 5, 5, 5] if f else [-20, -5, -2, 2, 8, 18, 22, 30, 22, 10])
    A['Calves'] = shin & (v > .13) & (v < .285) & ((behind > inside) | (behind < outside))
    A['Abductors'] = (trunk | thigh) & (nx > .35) & (v > .475) & (v < .575)
    A['Hip Flexors'] = (trunk | thigh) & (nz > .3) & (v > .455) & (v < .545) & (u > .015)
    A['Tibialis'] = shin & (v > .09) & (v < .27) & (nz > -.1) & (nx > -.35) & ~A['Calves']
    A['Neck'] = (v > (.835 if f else .84)) & (v < .885) & (u < .05)
    return A

def groups(rig, names):
    """Triangles per muscle, each used once."""
    A = areas(rig); used = np.zeros(len(rig.tri), bool); out = []
    for name in names:
        m = A[name] & ~used; used |= m; out.append(np.nonzero(m)[0])
    return out
