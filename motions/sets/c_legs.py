"""Leg machines, leg curls, hips and calves."""
from lib import *
from sets.a_squat import smith, UP_, SIDES_
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
SIDEGRIP = dict(u=(.22, -1, .12), el=(.3, 0, -1), eb=38, tw=90)       # hands on the handles next to the seat

# --- leg press. The sled runs along `a` degrees above the ground
def press(a, lo, hi, x=.115, fp=None, **more):
    d = V(0, np.sin(np.radians(a)), np.cos(np.radians(a))); up_ = V(0, np.cos(np.radians(a)), -np.sin(np.radians(a)))
    key = lambda r, off=.02: dict(ft=(x, *(d * r + up_ * off)[1:])); return key(hi), key(lo)
def sled(a, plates=True, both=True):
    n = V(0, np.sin(np.radians(a)), np.cos(np.radians(a))); t = V(0, np.cos(np.radians(a)), -np.sin(np.radians(a)))
    def g_(g):
        back = g.b; i0 = int(np.argmin([w['ankleL'] @ n for w in g.W])); ks = 'R' if not both else 'LR'
        c = lambda i: np.mean([g.sole('R', i, .012), g.sole('L' if both else 'R', i, .012)], 0) * V(0, 1, 1)
        g.move(1, .62, .03, FRAME, lambda i: c(i) - t * .22, lambda i: c(i) + t * .24)
        far = lambda i: c(i) + n * .30
        for s in (-1, 1): g.move(1, .05, .05, FRAME, lambda i, s=s: c(i) + V(s * .22, 0, 0), lambda i, s=s: far(i) + V(s * .22, 0, 0))
        if plates:
            for s in (-1, 1): g.move(0, .44, .44, RUBBER, lambda i, s=s: far(i) + V(s * .34, 0, 0), lambda i, s=s: far(i) + V(s * .42, 0, 0))
            g.rod(lambda i: far(i) - V(.46, 0, 0), lambda i: far(i) + V(.46, 0, 0), .022)
        else: g.tower(max(far(i)[2] for i in range(g.n)) + .16, .5, back=1, height=1.4, up=True)
        b = g.pad(('chest', 'pelvis'), unit(V(0, np.sin(np.radians(g.lie)), np.cos(np.radians(g.lie)))), (.42, .92, .08)); e = c(i0) - n * .10; f = c(int(np.argmax([w['ankleL'] @ n for w in g.W]))) + n * .45
        for s in (-1, 1): g.beam(V(s * .30, *(e - t * .30)[1:]), V(s * .30, *(f - t * .30)[1:]), .05); g.beam(V(s * .30, .02, f[2] - .05), V(s * .30, *(f - t * .30)[1:]), .05)
        g.box([0, .03, (b[2] + f[2]) / 2], [.07, .06, abs(f[2] - b[2]) + .5]); g.box([0, .03, f[2] - .05], [.8, .06, .07]); g.box([0, .03, b[2]], [.7, .06, .07]); g.beam([0, .03, b[2]], [0, b[1] - .08, b[2]], .07)
        for s in (-1, 1): g.beam(V(s * .30, *(e - t * .30)[1:]), V(s * .12, b[1] * .45, b[2] + .25), .045)
        g.handles()
    return g_
def lie(gear, n): return lambda g: (setattr(g, 'lie', n), gear(g))
def legpress(name, m, a=45, recline=-52, lie_=38, lo=.44, hi=.835, x=.12, hip=(0, .36, -.45), single=False, sec=3.8, keys=None, plates=True, **kw):
    top, low = press(a, lo, hi, x); base = {'hip': hip, 'lean': recline, 'fp': -90 - (90 - (90 - a)) , 'fo': 8, 'kn': (.35, 1, -.2), **SIDEGRIP, 'nod': 12}
    base['fp'] = -(90 + a); k = keys or [top, low]
    if single: base.update(**({'hfL': 111, 'kbL': 94, 'apL': 17, 'haL': 12} if a > 20 else {'hfL': 90, 'kbL': 80, 'apL': 10, 'haL': 26})); k = [{'ftR': (x * .7, *q['ft'][1:])} for q in k]; kw.update(legL='fk', legR='ik', lf='w')
    else: kw['leg'] = 'ik'
    ex(name, m, k, sec, LOWER, base, root='fix', camera=(1, .28, .55), rig='grip', gear=lie(sled(a, plates, not single), lie_), **kw)
legpress('Machine Leg Press', 'q g.8 ad.4 h.35'); legpress('Machine 45 Degree Single Leg Press', 'q g.8 ad.4 h.35', single=True)
legpress('Machine Horizontal Leg Press', 'q g.75 ad.4 h.3', a=6, recline=-28, lie_=62 - 0, hip=(0, .52, -.45), lo=.46, plates=False); legpress('Single-Leg Press', 'q g.75 ad.4 h.3', a=6, recline=-28, lie_=62, hip=(0, .52, -.45), lo=.46, single=True, plates=False)
t45, _ = press(45, .8, .815, .10)
legpress('Calf Press', 'ca', keys=[dict(ft=(.10, *(V(0, .7071, .7071) * .80)[1:]), fp=-150), dict(ft=(.10, *(V(0, .7071, .7071) * .845)[1:]), fp=-100)], sec=3.0)

# --- hack and pendulum squats: the back slides along a board
def hack(g):
    q = g.lie; n = unit(V(0, np.sin(np.radians(q)), np.cos(np.radians(q)))); t = V(0, n[2], -n[1]); s0 = skin_low(g, ('chest', 'pelvis'), n)
    c = lambda i: (lambda w: w * V(0, 1, 1) + n * (s0(i) - w @ n))(g.W[i]['waist'] + t * .16)
    g.move(1, .40, .07, PAD, lambda i: c(i) - n * .036 - t * .42, lambda i: c(i) - n * .036 + t * .36)
    for s in (-1, 1): g.move(1, .09, .09, PAD, lambda i, s=s: g.W[i]['shoulderR'] * V(0, 1, 1) + V(s * .13 * g.S, 0, 0) + t * .10, lambda i, s=s: g.W[i]['shoulderR'] * V(0, 1, 1) + V(s * .13 * g.S, 0, 0) + t * .10 + n * .16)
    lo = min((c(i) for i in range(g.n)), key=lambda p: p[1]) - n * .11 - t * .50; hi = max((c(i) for i in range(g.n)), key=lambda p: p[1]) - n * .11 + t * .60
    for s in (-1, 1): g.beam(lo + V(s * .26, 0, 0), hi + V(s * .26, 0, 0), .05); g.beam([s * .26, 0, hi[2]], hi + V(s * .26, 0, 0), .05)
    foot_plate(g); g.box([0, .03, (hi[2] + g.at('ankleR')[2]) / 2], [.6, .05, abs(hi[2] - g.at('ankleR')[2]) + .3]); 
    for s in (-1, 1): g.move(0, .40, .40, RUBBER, lambda i, s=s: c(i) - n * .10 + V(s * .42, 0, 0), lambda i, s=s: c(i) - n * .10 + V(s * .47, 0, 0)); g.move(1, .04, .04, STEEL, lambda i: c(i) - n * .10 - X * .42, lambda i: c(i) - n * .10 + X * .42)
def foot_plate(g):
    F = g.M[0][g.J.index('footR')][:, :3]; n = F @ V(0, 1, 0); c = (g.sole('L', 0) + g.sole('R', 0)) / 2; g.slab(c * V(0, 1, 1), n * V(0, 1, 1), (.70, .48, .04), FRAME, .008); g.beam([0, .02, c[2] + .12], [0, max(.05, c[1]), c[2] + .10], .07)
def skin_low(g, names, n, sign=1):
    from flow import skin_part
    p = skin_part(g.b, names, 3); return lambda i: np.sort(p.pose(g.M[i]) @ n)[4]
R = 28; T = V(0, np.cos(np.radians(R)), -np.sin(np.radians(R)))
hk = lambda d: dict(hip=(0, *(V(0, .98, -.06) - T * d)[1:]))
ex('Machine Hack Squat', 'q g.75 ad.35', [hk(0), hk(.44)], 4.0, LOWER, {'lean': -R, 'fw': .085, 'fo': 14, 'fz': .30, 'fp': -16, 'fy': .10, 'kn': (.3, .3, 1), 'u': (.30, .10, .55), 'el': (.8, -.8, .2), 'eb': 108, 'tw': 90, 'nod': 8}, root='fix', rig='grip', af='c', gear=lie(hack, R), camera=(1, .22, .7))
hr_ = lambda d: dict(hip=(0, *(V(0, .955, .02) - V(0, np.cos(np.radians(12)), np.sin(np.radians(12))) * d)[1:]))
def reverse_hack(g):
    n = unit(V(0, .20, -1)); q = g.skin(('chest',)); from flow import skin_part
    p = skin_part(g.b, ('chest',), 3); f = lambda i: np.sort(p.pose(g.M[i]) @ n)[4]; t = V(0, .98, .20); c = lambda i: (lambda w: w * V(0, 1, 1) + n * (f(i) - w @ n))(g.W[i]['waist'] + t * .22)
    g.move(1, .36, .07, PAD, lambda i: c(i) - n * .036 - t * .20, lambda i: c(i) - n * .036 + t * .22)
    for s, k in SIDES_: on = g.lay(lambda i, k=k: g.at('shoulder' + k, i) * V(.84, 1, 1) + V(0, .05, .01), Y, ('chest', 'head', 'upper' + k), .10, .05, axis=Z); g.move(1, .10, .085, PAD, lambda i, q=on: q(i) - Z * .09, lambda i, q=on: q(i) + Z * .11)
    lo, hi = c(int(np.argmin([c(i)[1] for i in range(g.n)]))) - n * .11 - t * .5, c(0) - n * .11 + t * .45
    for s in (-1, 1): g.beam(lo + V(s * .36, 0, 0), hi + V(s * .36, 0, 0), .05); g.beam([s * .36, 0, hi[2] + .5], hi + V(s * .36, 0, 0), .05); g.move(0, .40, .40, RUBBER, lambda i, s=s: c(i) - n * .10 + V(s * .42, 0, 0), lambda i, s=s: c(i) - n * .10 + V(s * .47, 0, 0)); g.move(1, .04, .04, STEEL, lambda i: c(i) - n * .10 - X * .42, lambda i: c(i) - n * .10 + X * .42)
    foot_plate(g); g.box([0, .02, .3], [.6, .04, 1.2])
ex('Reverse Hack Squat', 'g q.9 h.5', [hr_(0), {**hr_(.42), 'hip': (0, .54, -.14)}], 4.0, LOWER, {'lean': 12, 'fw': .10, 'fo': 14, 'fz': -.02, 'fy': .06, 'kn': (.3, 0, 1), 'u': (.30, .0, .7), 'el': (.8, -.8, .2), 'eb': 100, 'tw': 90}, root='fix', rig='grip', af='c', gear=reverse_hack)
ALL[-1]['spec']['keys'][1]['lean'] = 24
def pendulum(g): hack(g); p = V(0, 2.0, -.95); [g.lever(p, lambda i: g.W[i]['waist'] + V(0, .2, -.25), s * .33) for s in (-1, 1)]; [g.beam([s * .33, 0, -1.0], [s * .33, 2.0, -.95], .06) for s in (-1, 1)]
ex('Pendulum Squat / V-Squat', 'q g.75 ad.35', [dict(hip=(0, .965, -.10), lean=-18), dict(hip=(0, .50, -.10), lean=-30)], 4.0, LOWER, {'fw': .085, 'fo': 14, 'fz': .28, 'fp': -14, 'fy': .10, 'kn': (.3, .3, 1), 'u': (.30, .10, .55), 'el': (.8, -.8, .2), 'eb': 108, 'tw': 90, 'nod': 6}, root='fix', rig='grip', af='c', gear=lie(pendulum, 24), camera=(1, .22, .7))
SIS = [dict(hip=(0, .965, -.005), lean=-2, fp=8), dict(hip=(0, .665, .125), lean=-35, fp=58, nod=10)]
ex('Sissy Squat', 'q hf.4 co.35', SIS, 3.8, LOWER, {**CHEST, 'fw': .055, 'fo': 4, 'kn': (.08, 0, 1)}, root='fix', af='c')
def sissy(g):
    r = g.limb('R', .72, -.06, 0); g.tube(V(-.22, *r[1:]) - V(0, 0, .035), V(.22, *r[1:]) - V(0, 0, .035), .045, PAD); g.beam([0, 0, r[2] - .10], [0, r[1], r[2] - .06], .06); a = g.at('ankleR'); g.box([0, .02, a[2] + .05], [.5, .04, .7], DARK); g.tube([-.20, .135, a[2] + .10], [.20, .135, a[2] + .10], .04, PAD)
    for s in (-1, 1): g.beam([s * .20, .02, a[2] + .10], [s * .20, .13, a[2] + .10], .03)
ex('Machine Goblet Sissy Squat', 'q g.5 co.35', [dict(hip=(0, .985, -.05), lean=0), dict(hip=(0, .55, -.47), lean=4)], 3.8, LOWER, {**GOBLET, 'fy': .035, 'fw': .055, 'fo': 4, 'kn': (.08, .3, 1)}, prop='goblet-dumbbell', arm='ik', af='c', root='fix', gear=sissy)

# --- leg extension and curls
def chair(g, back=True, deep=.38):
    c = g.pad(('thigh', 'pelvis'), UP_, (.44, deep, .08), centre=(g.at('hips') + (g.at('kneeR') - g.at('hipR')) * .33) * V(0, 1, 1)); g.beam([0, .03, c[2] - .1], [0, c[1] - .07, c[2] - .1], .08); g.box([0, .03, c[2]], [.10, .06, 1.0]); g.box([0, .03, c[2] - .45], [.6, .06, .08]); g.box([0, .03, c[2] + .40], [.26, .06, .08])
    if back: p = g.pad(('chest', 'pelvis'), g.M[0][g.J.index('chest')][:, :3] @ V(0, 0, 1), (.40, .62, .08), slide=0); g.beam([0, .05, p[2] - .20], V(0, p[1], p[2] - .09), .06); g.beam([0, .05, p[2] - .20], [0, .05, c[2] - .1], .06)
    return c
def extension(plates):
    def g_(g):
        chair(g); r = g.roller(.80, .085); ax = g.at('kneeR') * V(0, 1, 1); g.lever(ax, r, .27)
        if plates: g.lever(ax, lambda i: ax + (r(i) - ax) * .55, -.30); g.rod(lambda i: r(i) + V(.28, 0, 0), lambda i: r(i) + V(.44, 0, 0), .02); g.move(0, .36, .36, RUBBER, lambda i: r(i) + V(.32, 0, 0), lambda i: r(i) + V(.38, 0, 0))
        else: g.tower(g.at('hips')[2] - .52, .5, height=1.4)
        g.handles()
    return g_
SEAT = {'hip': (0, .58, -.2), 'lean': -14, 'hf': 86, 'ha': 7, **SIDEGRIP}
for n, p in (('Machine Leg Extension', False), ('Machine Plate Loaded Leg Extension', True)): ex(n, 'q', [dict(kb=92, ap=-5), dict(kb=8, ap=-12)], 3.4, None, SEAT, root='fix', leg='fk', lf='w', rig='grip', gear=extension(p), camera=(1, .22, .8))
ex('Machine Single Leg Extension', 'q', [dict(kbR=92, apR=-5), dict(kbR=8, apR=-12)], 3.4, None, {**SEAT, 'kbL': 92, 'apL': -5}, root='fix', leg='fk', lf='w', rig='grip', gear=extension(False), camera=(1, .22, .8))
def seated_curl(g):
    chair(g); r = g.roller(.86, -.085); ax = g.at('kneeR') * V(0, 1, 1); g.lever(ax, r, .27); g.roller(.80, .10, bone='thigh'); g.tower(g.at('hips')[2] - .52, .5, height=1.4); g.handles()
ex('Seated Leg Curl', 'h ca.3', [dict(kb=8, ap=-10), dict(kb=108, ap=-5)], 3.4, None, {**SEAT, 'hf': 84}, root='fix', leg='fk', lf='w', rig='grip', gear=seated_curl, camera=(1, .22, .8))
ex('Seated Single Leg Curl', 'h ca.3', [dict(kbR=8, apR=-10), dict(kbR=108, apR=-5)], 3.4, None, {**SEAT, 'hf': 84, 'kbL': 8, 'apL': -10}, root='fix', leg='fk', lf='w', rig='grip', gear=seated_curl, camera=(1, .22, .8))
PRONE = dict(lean=90, hip=(0, 0, 0), floor=.60, hf=2, ha=4, u=(.35, .30, .9), el=(1, -.2, 0), eb=70, tw=90, nod=-14)
def prone_bench(g, length=1.35): c = g.pad(('pelvis', 'chest', 'thigh'), UP_, (.42, length, .08), centre=(g.at('hips') * .62 + g.at('neck') * .38)); g.feet(c, c[2] - length * .36, c[2] + length * .36, .6); return c
def lying_curl(g): prone_bench(g); r = g.roller(.88, -.085); ax = g.at('kneeR') * V(0, 1, 1); g.lever(ax, r, .27); g.handles()
CURL = dict(root='rest', on=('pelvis', 'chest', 'thigh'), leg='fk', af='c', rig='grip', camera=(1, .3, .35))
ex('Lying Leg Curl', 'h ca.35 g.3', [dict(kb=6), dict(kb=118)], 3.4, None, PRONE, gear=lying_curl, **CURL)
def standing_curl(g): r = g.roller(.86, -.085, 'R'); ax = g.at('kneeR'); g.lever(ax, r, ax[0] + .16); g.roller(.80, .10, 'R', bone='thigh'); g.beam([0, 0, ax[2] + .30], [0, 1.3, ax[2] + .30], .08); g.beam([ax[0] + .16, ax[1], ax[2]], [ax[0] + .16, ax[1], ax[2] + .30], .05); g.beam([0, ax[1], ax[2] + .30], [ax[0] + .16, ax[1], ax[2] + .30], .05); g.box([-.11, .03, ax[2] + .1], [.32, .05, .9]); g.box([0, 1.02 * g.S, ax[2] + .24], [.36, .30, .08], PAD); g.tower(ax[2] + .46, .5, back=1, height=1.4); g.handles(); g.beam([g.grip('L', 0)[0], g.grip('L', 0)[1], ax[2] + .3], [g.grip('R', 0)[0], g.grip('L', 0)[1], ax[2] + .3], .04)
ex('Hamstring Curl', 'h ca.35', [dict(kbR=44), dict(kbR=112, hfR=-3)], 3.2, None, dict(drop=.006, lean=12, hfR=16, apR=-8, fyL=.055, h=(.02, -.22, .40), th=(0, 1, 0), el=(.6, -1, 0), hip=(0, .0, .02), fwL=.05), legR='fk', lf='w', arm='ik', rig='grip', root='bal', gear=standing_curl, camera=(1, .22, .35))
def db_curl(g): prone_bench(g); a = lambda i: (g.at('ankleL', i) + g.at('ankleR', i)) / 2; F = lambda i: g.M[i][g.J.index('footR')][:, :3]; c = lambda i: a(i) + F(i) @ V(0, -.13, .02); d = lambda i: F(i) @ V(0, 1, 0); [g.move(0, .125, .125, RUBBER, lambda i, s=s: c(i) + d(i) * s * .066, lambda i, s=s: c(i) + d(i) * s * .14) for s in (-1, 1)]; g.rod(lambda i: c(i) - d(i) * .07, lambda i: c(i) + d(i) * .07, .016); g.handles()
ex('Dumbbell Leg Curl', 'h ca.35 g.3', [dict(kb=6), dict(kb=88)], 3.4, None, {**PRONE, 'ha': 1.5, 'hr': 0, 'ap': -8}, gear=db_curl, **CURL)
def band_curl(g): g.slab([0, .022, .1], UP_, (.6, 1.9, .02), BLUE, .008); [g.stretch(V(s * .09, .12, -1.6), lambda i, s=s, k=k: g.limb(k, .93, -.06, i), .025) for s, k in SIDES_]; g.box([0, .12, -1.62], [.5, .24, .06], FRAME)
FLOORP = {**PRONE, 'floor': .024, 'ap': 60, 'u': (.62, .60, -.06), 'el': (1, -.4, -.5), 'eb': 100, 'tw': 175, 'nod': 4}
ex('Band Leg Curl', 'h ca.35 g.3', [dict(kb=8), dict(kb=108)], 3.4, None, FLOORP, gear=band_curl, **{**CURL, 'rig': 'palm'})
def cable_curl(g): prone_bench(g); p = g.tower(-1.75, .30, height=2.0); g.cable(p, lambda i: g.at('ankleR', i)); g.move(0, .13, .13, STRAP, lambda i: g.limb('R', .84, 0, i), lambda i: g.limb('R', .96, 0, i)); g.handles()
ex('Cable Single Leg Laying Leg Curl', 'h ca.35 g.3', [dict(kbR=8), dict(kbR=112)], 3.4, None, PRONE, gear=cable_curl, **CURL)
# --- Nordic curl: the knees are the hinge
def nordic(L): return dict(lean=L, kb=max(4, 90 - L))
def anchor(g): r = g.limb('R', .92, -.05, 0); g.tube([-.3, r[1] + .035, r[2]], [.3, r[1] + .035, r[2]], .04, PAD); [g.beam([s * .3, 0, r[2]], [s * .3, r[1] + .035, r[2]], .05) for s in (-1, 1)]; g.slab([0, .02, 0], UP_, (.6, .5, .03), PAD, .01)
NOR = dict(pin=(0, .085, 0), hf=2, ha=3, ap=62, floor=.02)
ex('Nordic Hamstring Curl', 'h g.4 ca.3 lb.3', [{**nordic(2), **CHEST}, {**nordic(66), 'u': (.40, -.35, 1), 'el': (.9, -.3, 0), 'eb': 78, 'tw': 170}], 4.6, (.05, .52, .56, .92), NOR, root='pin', at='knees', leg='fk', af='c', gear=anchor, camera=(1, .2, .55))
def nordic_band(g): anchor(g); top = V(0, 2.2, -.55); g.beam([0, 0, -.62], [0, 2.25, -.62], .07); g.box([0, .02, -.68], [.8, .04, .3]); g.stretch(top, lambda i: g.at('waist', i) + g.M[i][1][:, :3] @ V(0, .22, -.13), .03)
ex('Eccentric Nordic Assisted', 'h g.4 ca.3 lb.3', [{**nordic(2), **CHEST}, {**nordic(62), 'u': (.40, -.35, 1), 'el': (.9, -.3, 0), 'eb': 78, 'tw': 170}], 5.6, (.03, .66, .70, .95), NOR, root='pin', at='knees', leg='fk', af='c', gear=nordic_band, camera=(1, .2, .55))
# --- sliding leg curls: hips up on the shoulders
FLAT = dict(u=(.36, -1, -.18), el=(1, 0, -.2), eb=10, tw=175)
def slide(lean, y): return dict(lean=lean)
def slider(g): [g.move(0, .20, .20, DARK, lambda i, k=k: g.sole(k, i, -.004, -.03) * V(1, 0, 1), lambda i, k=k: g.sole(k, i, -.004, -.03) * V(1, 0, 1) + V(0, .014, 0)) for k in 'LR']
ex('Towel Slide Leg Curl', 'h g.7 ca.3 lb.3', [{**down_(8), 'fz': .27, 'fp': -28}, {**down_(27), 'fz': .0, 'fp': 0}], 4.0, None, {**BRIDGE, **PALMS, 'fy': .012}, rig='palm-flat', gear=lambda g: (g.mat(-1.5, -.45), slider(g)), **ONBACK)
