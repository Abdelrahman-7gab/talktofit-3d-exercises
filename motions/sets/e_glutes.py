"""Back extensions, hips and calves."""
from lib import *
from sets.a_squat import smith, UP_, SIDES_
from sets.c_legs import chair, SEAT
from sets.d_hinge import stride
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
def roman(a, w=.40):
    """Bench that holds the thighs and the ankles. a: how far the legs point down."""
    t = V(0, -np.sin(np.radians(a)), -np.cos(np.radians(a))); n = V(0, np.cos(np.radians(a)), -np.sin(np.radians(a)))
    def g_(g):
        c = g.pad(('thigh',), n, (w, .30, .09), centre=g.at('hips') + t * .21); r = g.roller(.86, -.085, 'LR')(0); s = (g.sole('L', 0) + g.sole('R', 0)) / 2 * V(0, 1, 1); g.slab(s, -t if a > 20 else n * .0 - t, (.46, .26, .03), FRAME, .008)
        e = c - n * .13; f = e + t * (.78 * g.S); g.beam(e - t * .10, f, .06); g.beam([0, .03, e[2] + .02], e, .06); g.beam([0, .03, f[2]], f, .06); g.beam([0, .03, f[2]], [0, .03, e[2] + .02], .06); g.box([0, .03, e[2] + .02], [.62, .05, .07]); g.box([0, .03, f[2]], [.62, .05, .07])
        for x in (-1, 1): g.beam(V(x * .24, *r[1:]), V(x * .24, *(f - t * .02)[1:]), .035)
        g.tube(V(-.24, *(f - t * .02)[1:]), V(.24, *(f - t * .02)[1:]), .02, FRAME)
    return g_
def backext(name, m, a, hi, lo, base={}, sec=3.8, gear=None, y=.86, **kw):
    ex(name, m, [dict(lean=90 - a if hi is None else hi, bend=-3, nod=-4), dict(lean=lo, bend=20, nod=4)], sec, LOWER, {'hip': (0, y, 0), 'hf': -a if a > 20 else -88, 'kb': 4, 'ha': 3, **HEAD, **base}, root='fix', leg='fk', lf='w', camera=(1, .22, .5), gear=gear or roman(a), **{'af': 'c', **kw})
def legs45(a): return dict(hf=-(90 - a))
BM = 'lb g.9 h.8'
backext('Machine 45 Degree Back Extension', BM, 45, 46, 106); backext('Back Extension', BM, 2, 90, 138, y=.93)
backext('B-stance Back Extension', 'g h.9 lb.7', 45, 46, 104, dict(hfR=-28, kbR=62, apR=10), gear=lambda g: roman_one(g))
def roman_one(g):
    roll_ = g.roller; g.roller = lambda f, off, sides='LR', **k: roll_(f, off, 'L', **k); sole = g.sole; g.sole = lambda k, i, *q: sole('L', i, *q); roman(45)(g)
backext('Dumbbell Back Extension', BM, 45, 46, 106, {**GOBLET, 'h': (-.13, -.10, .17), 'hd': None}, prop='goblet-dumbbell', arm='ik')
def seated_back(g):
    chair(g, False); c = g.lay(lambda i: g.at('waist', i) + g.M[i][1][:, :3] @ V(0, .33, -.10) * g.S, lambda i: g.M[i][1][:, :3] @ -Z, ('chest',), .12, .06); g.rod(lambda i: c(i) - V(.20, 0, 0), lambda i: c(i) + V(.20, 0, 0), .06, PAD); ax = g.at('hips') * V(0, 1, 1); [g.lever(ax, c, s * .27) for s in (-1, 1)]; g.tower(ax[2] - .75, .5, height=1.5); f = (g.sole('L', 0) + g.sole('R', 0)) / 2; f[1] = min(f[1], g.skin(('footL', 'footR'))[:, 1].min() + .004); g.slab(f * V(0, 1, 1), V(0, 1, 0), (.6, .34, .04), FRAME, .008)
    [g.beam([s * .27, .2, ax[2]], [s * .27, ax[1], ax[2]], .05) for s in (-1, 1)]; g.beam([-.27, .22, ax[2]], [.27, .22, ax[2]], .05)
ex('Machine Back Extension', 'lb g.6 h.4', [dict(lean=42, bend=12), dict(lean=-14, bend=-4)], 3.6, REP, {'hip': (0, .64, -.2), 'hf': 84, 'kb': 78, 'ha': 7, 'ap': 5, **CHEST}, root='fix', leg='fk', lf='w', af='c', gear=seated_back, camera=(1, .22, .6))
def hyper(g):
    c = g.pad(('chest', 'pelvis'), UP_, (.40, .52, .10), centre=g.at('hips') + V(0, 0, .42)); r = g.roller(.88, -.08); ax = V(0, c[1] - .16, g.at('hips')[2] - .02); [g.lever(ax, r, s * .24) for s in (-1, 1)]
    for s in (-1, 1): g.beam([s * .24, 0, ax[2] + .04], [s * .24, ax[1] + .05, ax[2] + .02], .06); g.beam([s * .24, 0, c[2] + .30], [s * .24, ax[1] + .05, c[2] + .28], .06); g.beam([s * .24, ax[1] + .04, ax[2]], [s * .24, ax[1] + .04, c[2] + .32], .05); g.box([s * .24, .03, c[2]], [.07, .06, 1.0])
    g.box([0, ax[1] + .04, c[2] + .2], [.5, .05, .05]); g.handles()
ex('Reverse Hyperextension', 'g h.9 lb.7', [dict(hf=8), dict(hf=-90)], 3.6, None, {'lean': 90, 'hip': (0, 1.02, 0), 'kb': 6, 'ha': 3, 'u': (.66, -1, .25), 'el': (.8, 0, -1), 'eb': 52, 'tw': 90, 'nod': -8}, root='fix', leg='fk', lf='w', rig='grip', gear=hyper, camera=(1, .22, .45))
def roman_side(g):
    n = V(.7071, .7071, 0); t = V(.7071, -.7071, 0); q = g.skin(('pelvis', 'thighL')); d = np.sort(q @ n)[8]; h = g.at('hips'); c = n * d + t * (h @ t + .10) + V(0, 0, h[2]); g.slab(c, n, (.36, .30, .09), x=V(0, 0, 1))
    e = c - n * .13; f = e + t * .80; z = V(0, 0, 1); g.beam(e - t * .1, f, .06); g.beam([e[0], .03, h[2]], e, .06); g.beam([f[0], .03, h[2]], f, .06); g.box([(e[0] + f[0]) / 2, .03, h[2]], [abs(f[0] - e[0]) + .1, .06, .07]); [g.box([x, .03, h[2]], [.07, .05, .6]) for x in (e[0], f[0])]
    a = (g.at('ankleL') + g.at('ankleR')) / 2; g.slab(a + t * .10, -t, (.34, .34, .03), FRAME, .008, x=z); g.tube(a + n * .11 - t * .06 - z * .2, a + n * .11 - t * .06 + z * .2, .045, PAD); g.beam(a + n * .11 - t * .06 - z * .2, a + t * .10 - z * .2, .03); g.beam(f, a + t * .12, .05)
ex('Roman Chair 45 Degree Side Bend', 'ob co.6 lb.4', [dict(side=-10), dict(side=34)], 3.6, LOWER, {'pside': 45, 'hip': (0, .92, 0), 'ha': 3, 'kb': 4, 'uL': (.35, -1, .25), 'elL': (.8, -.5, -.5), 'ebL': 128, 'twL': 60, **{k + 'R': v for k, v in HEAD.items()}}, root='fix', leg='fk', af='c', gear=roman_side, camera=(.25, .2, 1))
# prone on the floor
SUP = dict(lean=90, floor=.012, ap=62, ha=4, kb=3, el=(1, 0, 0), eb=10, tw=175)
for n, p in (('Supermans', None), ('Dumbbell Superman', 'dumbbell-small')): ex(n, 'lb g.8 ub.5 h.4 rd.4', [dict(u=(.22, 1, -.02), nod=-4), dict(u=(.22, 1, -.20), bend=-19, hf=-15, nod=-10)], 3.8, (.06, .36, .56, .90), SUP, root='rest', on=('pelvis', 'chest', 'thigh'), leg='fk', af='c', prop=p, held='LR' if p else None, camera=(1, .25, .4), gear=lambda g: g.mat(-1.0, 1.15))
# --- on the side
SIDE = dict(root='rest', on=('pelvis', 'chest', 'thigh', 'shin'), af='c', ground=[('chest', 'pside', None, .015), ('upperL', 'uL', 0, -.004)], camera=(.15, .3, 1), gear=None)
def loop(g, bone='thigh', f=.84, r=.075, w=.045):
    """Mini band around both legs."""
    g.loop(bone, f, w)
def sidemat(g): g.box([-.05, .006, 0], [1.9, .012, .62], BLUE, .005)
ex('Banded Clamshell', 'ab g.9', [dict(knR=(.02, 0, 1), pside=90), dict(knR=(.95, 0, .42), pside=87)], 3.0, None, {**SIDELIE, 'tilt': -12, 'floor': .019, 'ft': (.05, -.59, .02), 'kn': (0, 0, 1), 'fp': 40}, **{**SIDE, 'gear': lambda g: (sidemat(g), loop(g))}, leg='ikp')
ex('Bodyweight Hip Abduction', 'ab g.8', [dict(haR=2), dict(haR=40)], 3.0, None, {**SIDELIE, 'tilt': -12, 'floor': .019, 'hfL': 24, 'kbL': 34, 'haL': 0, 'hfR': -4, 'kbR': 5}, **{**SIDE, 'gear': sidemat}, leg='fk')
# --- on one leg
STANDR = {'fwR': .022, 'foR': 5, 'knR': (.05, 0, 1), 'drop': .008, 'kbL': 6}; FK1 = dict(legL='fk', lf='w', root='balx')
ex('Band Hip Abduction', 'ab g.7', [dict(haL=8, side=0), dict(haL=36, side=-6, pside=-4)], 2.8, None, {**STANDR, **HIPS, 'hfL': 4, 'apL': -6}, gear=lambda g: loop(g, 'shin', .84, .065, .035), camera=(.35, .2, 1), **FK1)
def side_cable(hold):
    def g_(g): p = g.side_tower(.95, .16); c = g.cuff('L'); g.cable(p, c); hold and (g.tube(g.grip('R', 0) - Y * .10, g.grip('R', 0) + Y * .10, .016), [g.beam(g.grip('R', 0) + Y * y, V(1.05, g.grip('R', 0)[1] + y, g.grip('R', 0)[2] * 0), .03) for y in (-.1, .1)])
    return g_
ex('Cable Hip Abduction', 'ab g.7', [dict(haL=-2, side=0), dict(haL=32, side=-6, pside=-4)], 3.0, None, {**STANDR, **HIPS, 'hfL': 17, 'apL': -6}, gear=side_cable(False), camera=(.45, .2, 1), **FK1)
ex('Standing Cable Hip Abduction', 'ab g.7', [dict(haL=-2, side=0), dict(haL=34, side=-6, pside=-4)], 3.0, None, {**STANDR, **HIPS, 'hfL': 17, 'apL': -6, 'h': (.52, 1.12, .12), 'th': (0, 1, 0), 'elR': (.4, -1, -.4)}, armR='ik', hand='w', rig='grip', gear=side_cable(True), camera=(.45, .2, 1), **FK1)
def kick_tower(g):
    g.box([.022 * g.b.h, .03 * g.S, .03], [.16, .06 * g.S, .34], DARK)
    p = g.tower(.95, .16, back=1); g.cable(p, g.cuff('L')); y, z = g.mid(0)[1:]; g.tube([-.27, y, z], [.27, y, z], .015); [g.beam([s * .26, y, z], [s * .26, y, 1.11], .035) for s in (-1, 1)]
ex('Cable Kickback', 'g h.6', [dict(hfL=22, kbL=26, lean=22), dict(hfL=-40, kbL=18, lean=30, bend=-6)], 3.0, None, {**STANDR, 'fyR': .06, 'drop': .014 - .06 / 1.82, 'h': (.17, 1.14, .53), 'th': (-1, 0, 0), 'el': (.7, -1, 0)}, arm='ik', hand='w', rig='grip', gear=kick_tower, camera=(1, .2, .35), **FK1)
def bench_kick(g):
    c = g.pad(('shinR',), UP_, (.34, 1.25, .08), centre=V(0, 0, .22)); g.feet(c, c[2] - .42, c[2] + .42); p = g.tower(1.45, .16, back=1); g.cable(p, g.cuff('L'))
ex('Cable Bench Straight Leg Kickback', 'g h.6', [dict(hfL=58, kbL=10), dict(hfL=-10, kbL=6)], 3.0, None, {**QUAD, 'pin': (0, .496, 0), 'h': (.12, .44, .56), 'ha': 0, 'apL': 20}, gear=bench_kick, **FOURS)
def kick_machine(g):
    c = g.pad(('chest',), g.M[0][1][:, :3] @ V(0, 0, -1), (.34, .26, .08), centre=g.at('waist') + g.M[0][1][:, :3] @ Y * .27); g.beam([0, .03, .62], [0, c[1] - .02, c[2] + .07], .07); s = lambda i: g.sole('L', i, .012); t = lambda i: g.M[i][g.J.index('footL')][:, :3]; g.move(1, .20, .025, FRAME, lambda i: s(i) - t(i) @ V(0, 0, .15), lambda i: s(i) + t(i) @ V(0, 0, .15)); ax = V(0, 1.02, .16) * g.S; x = -.30; g.lever(ax, s, x); g.move(0, .36, .36, RUBBER, lambda i: V(x - .03, *(ax + (s(i) - ax) * .70)[1:]), lambda i: V(x - .08, *(ax + (s(i) - ax) * .70)[1:])); g.beam([x, .03, .62], [x, ax[1], ax[2]], .06); g.beam([x, .03, .62], [0, .03, .62], .06)
    g.box([.06, .03, .2], [.24, .06, 1.0]); y, z = g.mid(0)[1:]; g.tube([-.2, y, z], [.2, y, z], .015); g.beam([0, c[1] - .1, c[2] + .12], [0, y, z], .05); g.box([0, .03, .62], [.9, .06, .08])
ex('Glute Kickback Machine', 'g h.6', [dict(hfL=88, kbL=104, apL=0), dict(hfL=-14, kbL=22, apL=0)], 3.0, None, {**STANDR, 'fyR': .06, 'drop': .02 - .06 / 1.82, 'lean': 42, 'h': (.13, 1.12, .72), 'th': (-1, 0, 0), 'el': (.8, -1, 0), 'hip': (0, 0, -.02)}, arm='ik', hand='w', rig='grip', legL='fk', lf='w', root='high', gear=kick_machine, camera=(-1, .2, .35))
# --- hands and knees
FM = lambda g: g.mat(-.75, .85)
ex('Fire Hydrants', 'ab g.9', [dict(haR=1), dict(haR=54, pturn=4)], 2.8, None, QUAD, gear=FM, **{**FOURS, 'at': 'kneeL', 'camera': (.75, .3, .9)})
ex('Quadruped Bent Knee Hip Extension', 'g h.6', [dict(hfL=90), dict(hfL=-4, apL=0)], 2.8, None, QUAD, gear=FM, **FOURS)
ex('Hip Circles', 'ab hf.7 g.6', [dict(hfL=72, haL=2), dict(hfL=62, haL=44), dict(hfL=12, haL=42), dict(hfL=6, haL=4), dict(hfL=36, haL=0)], 3.4, [0, .22, .5, .72, .86], {**STANDR, 'kbL': 86, **HIPS}, flow=True, camera=(.6, .2, 1), **FK1)
# --- machines for the inside and outside of the thighs
def thigh_pads(side):
    def g_(g):
        chair(g); g.tower(g.at('hips')[2] - .55, .5, height=1.4); g.handles(); z0 = g.at('hips')[2] + .12
        for sd, k in SIDES_:
            c = g.lay(lambda i, k=k: g.limb(k, .84, 0, i, 'thigh'), V(sd * side, 0, 0), ('thigh' + k, 'shin' + k), .10, .085, axis=Y, press=.012); c = (lambda q, e: lambda i: q(i) + e)(c, V(-sd * side * .062, 0, 0)); g.move(1, .045, .17, PAD, lambda i, c=c: c(i) - Y * .10, lambda i, c=c: c(i) + Y * .10); a = V(sd * .07, .40 * g.S, z0); e = lambda i, c=c, a=a: V(c(i)[0], a[1] - .03, c(i)[2]); g.move(1, .045, .045, FRAME, lambda i, a=a: a - Y * .03, e); g.move(1, .04, .04, FRAME, e, lambda i, c=c: c(i) - Y * .09); f = lambda i, k=k: g.sole(k, i, .01); g.move(1, .10, .02, FRAME, lambda i, f=f: f(i) - Z * .13, lambda i, f=f: f(i) + Z * .13); g.move(1, .035, .035, FRAME, lambda i, a=a: a - Y * .28 * g.S, lambda i, f=f: f(i) - Z * .13)
    return g_
ST = {**SEAT, 'hf': 88, 'kb': 82, 'ap': 2, 'u': (.46, -1, -.16), 'el': (.4, 0, -1), 'eb': 26}; SK = dict(root='fix', leg='fk', lf='w', rig='grip', camera=(.7, .3, 1))
ex('Machine Hip Abduction', 'ab g.8', [dict(ha=4), dict(ha=36)], 3.0, None, ST, gear=thigh_pads(1), **SK); ex('Machine Hip Adduction', 'ad', [dict(ha=36), dict(ha=5)], 3.0, None, ST, gear=thigh_pads(-1), **SK)
def disc(g): g.move(0, .22, .22, DARK, lambda i: g.sole('R', i, -.004, -.03) * V(1, 0, 1), lambda i: g.sole('R', i, -.004, -.03) * V(1, 0, 1) + V(0, .013, 0))
ex('Slider Adductor Slide', 'ad q.8 g.7', [{**LOOSE, 'drop': .006, 'lean': 2, 'fwR': .055}, {**FRONT, 'drop': .175, 'lean': 34, 'fwR': .37, 'hip': (.0, 0, 0)}], 3.8, LOWER, {'fwL': .055, 'fo': 8, 'fyR': .012, 'hip': (0, 0, 0), 'kn': (.12, 0, 1)}, root='bal', stand='L', lift=0, gear=disc)
def lat(k): return {}
wk = stride({**CHEST, 'kn': (.35, 0, 1)}, L=.17, knee=.05)
ex('Banded Monster Walk', 'ab g.9 q.5', [{**k, 'drop': .105, 'fpL': 0, 'fpR': 0} for k in wk], 2.6, [0, .25, .5, .75], {'fw': .125, 'fo': 6, 'lean': 28}, flow=True, root='high', lift=0, gear=lambda g: loop(g, 'shin', .10, .085, .04))
# --- calves
EDGE = dict(fw=.055, fo=4, kn=(.05, 0, 1), lean=1); UPD = [dict(fp=-17), dict(fp=36)]; CR = dict(ball=True, root='bal'); ST_ = dict(drop=-1.)
def block(h, w=.46): return lambda g: g.box([0, h * g.S / 2, g.b.ball[2] + .03], [w, h * g.S, .26], WOOD if h > .12 else DARK, .01)
def calf(name, m='ca', base={}, h=.10, gear=None, sec=2.8, times=(.05, .40, .52, .93), keys=UPD, **kw):
    ex(name, m, [{**ST_, **k} for k in keys], sec, times, {**EDGE, 'fy': h, 'hip': (0, 0, .055), **HIPS, **base}, gear=lambda g: (block(h)(g), gear(g) if gear else 0), **{**CR, 'camera': (1, .2, .55), **kw})
calf('Kettlebell Calf Raise', base=HANG, prop='kettlebell', held='LR')
def rail(g): x, y, z = g.grip('R', 0); g.tube([x, .02, z], [x, 1.35, z], .02, FRAME); g.box([x, .015, z], [.30, .03, .30], DARK)
POLE = {'h': (.27, 1.18, .20), 'th': (0, 1, 0), 'elR': (.6, -1, -.3)}; ON1 = dict(legL='fk', lf='w', armR='ik', hand='w', gear=rail, stand='R')
ONE1 = {'fwR': .03, 'hfL': 4, 'kbL': 62, 'apL': 20, 'uL': (.24, -1, .05), 'elL': (.3, 0, -1), 'ebL': 14, 'twL': 72}
calf('Single-Leg Standing Calf Raise', base={**ONE1, **POLE}, **{**ON1, 'root': 'high'}, rig='grip'); calf('Dumbbell Single Leg Calf Raise', base={**ONE1, **HANG, **POLE}, prop='dumbbell', held='L', **{**ON1, 'root': 'high'})
calf('Eccentric Calf Lowers', base={**POLE, 'uL': LOOSE['u'], 'elL': LOOSE['el'], 'ebL': 14, 'twL': 72}, h=.16, keys=[dict(fp=36), dict(fp=-20)], sec=4.8, times=(.04, .70, .76, .94), armR='ik', hand='w', soft=True, rig='grip', gear=rail, root='high')
def calf_machine(g):
    for s, k in SIDES_: on = g.lay(lambda i, k=k: g.at('shoulder' + k, i) * V(.84, 1, 1) + V(0, .05, .01), Y, ('chest', 'upper' + k), .10, .05, axis=Z); g.move(1, .10, .085, PAD, lambda i, q=on: q(i) - Z * .11, lambda i, q=on: q(i) + Z * .11); g.move(1, .045, .045, FRAME, lambda i, k=k: g.at('shoulder' + k, i) * V(.80, 1, 1) + V(0, .13, .10), lambda i, k=k: V(g.at('shoulder' + k, 0)[0] * .80, 1.42 * g.S, .72))
    g.tower(.70, .55, back=1, height=1.95); y, z = g.mid(0)[1:]; [g.tube(g.grip(k, 0) - X * .06, g.grip(k, 0) + X * .06, .015, RUBBER) for k in 'LR']
    [g.move(1, .03, .03, FRAME, lambda i, k=k: g.grip(k, i), lambda i, k=k: g.at('shoulder' + k, i) * V(.80, 1, 1) + V(0, .10, .14)) for k in 'LR']
RACKH = dict(u=(.18, -.75, .75), el=(.4, -1, 0), eb=112, tw=150)
calf('Standing Calf Raise (Machine)', base=RACKH, rig='grip', gear=calf_machine, root='high'); ex('Standing Calf Raise Machine Shrug', 'tp ub.4', [dict(sh=(0, -.012, 0)), dict(sh=(-.008, .055, -.012))], 2.8, None, {**EDGE, **RACKH, 'fy': .10, 'fp': 4, 'drop': -1., 'hip': (0, 0, .055)}, rig='grip', ball=True, root='high', gear=lambda g: (block(.10)(g), calf_machine(g)), camera=(1, .2, .55))
calf('Smith Machine Calf Raise', base=back_bar(), prop='bar-heavy', arm='bar', barf='back', gear=smith, root='high')
def soleus(g): rail(g)
ex('Bent Knee Soleus Raise', 'ca', [dict(fp=-15, drop=.075 - .1 / 1.82), dict(fp=34, drop=.018 - .1 / 1.82)], 2.8, (.05, .40, .52, .93), {**EDGE, **LOOSE, **POLE, 'fy': .10, 'lean': 6, 'hip': (0, 0, .02)}, ball=True, root='high', armR='ik', hand='w', rig='grip', gear=lambda g: (block(.10)(g), rail(g)), camera=(1, .2, .55))
def donkey(g): y, z = g.mid(0)[1:]; g.slab([0, y - .02, z + .02], UP_, (.9, .30, .08)); [g.beam([s * .36, 0, z], [s * .36, y - .08, z], .05) for s in (-1, 1)]; [g.box([s * .36, .02, z], [.06, .04, .44]) for s in (-1, 1)]
calf('Bodyweight Donkey Calf Raise', base=dict(lean=82, h=(.19, .80, .72), th=(-1, 0, 0), el=(.7, -.3, -.3), hip=(0, 0, -.02), nod=-12), arm='ik', hand='w', rig='palm', gear=donkey, root='high')
SIT = dict(hip=(0, .53, -.40), fw=.062, fo=4, fz=.045, fy=.06, kn=(.05, 1, .3), lean=2)
def calf_seat(g):
    g.pad(('pelvis', 'thigh'), UP_, (.40, .34, .08), centre=g.at('hips') * V(0, 1, 1)); h = g.at('hips'); g.beam([0, .03, h[2]], [0, h[1] - .20, h[2]], .07); g.box([0, .06 * g.S / 2, g.b.ball[2] + .14], [.5, .06 * g.S, .26], DARK); g.box([0, .03, -.15], [.07, .05, 1.0]); g.box([0, .03, h[2] - .1], [.6, .05, .07]); c = lambda i: g.limb('R', .80, .10, i, 'thigh') * V(0, 1, 1); g.rod(lambda i: c(i) - V(.26, 0, 0), lambda i: c(i) + V(.26, 0, 0), .05, PAD)
    ax = V(0, .60, .62); [g.lever(ax, c, s * .30) for s in (-1, 1)]; [g.beam([s * .30, 0, ax[2]], [s * .30, ax[1], ax[2]], .05) for s in (-1, 1)]; g.beam([-.3, .1, ax[2]], [.3, .1, ax[2]], .05)
    for s in (-1, 1): g.move(0, .34, .34, RUBBER, lambda i, s=s: c(i) * .55 + ax * .45 + V(s * .35, .02, 0), lambda i, s=s: c(i) * .55 + ax * .45 + V(s * .40, .02, 0)); 
    [g.move(1, .03, .03, FRAME, lambda i, k=k: g.grip(k, i), lambda i, k=k: V(g.grip(k, i)[0], *c(i)[1:])) for k in 'LR']
ex('Machine Seated Calf Raise', 'ca', [dict(fp=-16), dict(fp=32)], 2.8, (.05, .40, .52, .93), {**SIT, 'h': (.13, .20, .36), 'th': (-1, 0, 0), 'el': (.8, -.6, 0)}, root='fix', ball=True, arm='ik', hand='hip', rig='grip', gear=calf_seat, camera=(1, .22, .6))
def knee_db(g):
    g.pad(('pelvis', 'thigh'), UP_, (.34, 1.0, .08), centre=g.at('hips') * V(0, 1, 1) - V(0, 0, .3)); h = g.at('hips'); g.feet(V(0, h[1] - .13, h[2]), h[2] - .65, h[2] + .02); g.box([0, .06 * g.S / 2, g.b.ball[2] + .14], [.5, .06 * g.S, .26], DARK)
ex('Seated Calf Raise', 'ca', [dict(fp=-16, h=(.145, .11, .31)), dict(fp=32, h=(.145, .235, .31))], 2.8, (.05, .40, .52, .93), {**SIT, 'th': (-.75, 0, .66), 'el': (.6, -.4, -.6), 'lean': 14}, root='fix', ball=True, arm='ik', hand='hip', prop='dumbbell', held='LR', gear=knee_db, camera=(1, .22, .6))
# --- shins
def wall(g): q = g.skin(('chest', 'pelvis')); z = q[:, 2].min() + .006; g.box([0, 1.0, z - .03], [1.2, 2.0, .06], 0xDDE3E6, .01)
ex('Tibialis Raise', 'ti', [dict(fp=0), dict(fp=-30)], 2.6, None, {'hip': (0, .905, -.26), 'lean': -4, 'fw': .055, 'fo': 4, 'fz': .10, 'kn': (.05, 0, 1), **LOOSE}, root='fix', gear=wall, camera=(1, .2, .6))
def shin_db(g):
    c = g.pad(('pelvis', 'thigh'), UP_, (.36, .9, .08), centre=g.at('hips') * V(0, 1, 1) - V(0, 0, .16)); g.feet(c, c[2] - .3, c[2] + .28); m = lambda i: (g.sole('L', i, -.03, .06) + g.sole('R', i, -.03, .06)) / 2; d = lambda i: g.M[i][g.J.index('footR')][:, :3] @ Y; [g.move(0, .12, .12, RUBBER, lambda i, s=s: m(i) + d(i) * s * .05, lambda i, s=s: m(i) + d(i) * s * .13) for s in (-1, 1)]; g.rod(lambda i: m(i) - d(i) * .06, lambda i: m(i) + d(i) * .06, .016)
ex('Dumbbell Tibialis Raise', 'ti', [dict(ap=30), dict(ap=-14)], 2.8, None, {'hip': (0, .70, -.2), 'lean': -10, 'hf': 84, 'kb': 78, 'ha': 0, 'hr': 0, 'u': (.30, -1, -.35), 'el': (.4, 0, -1), 'eb': 14, 'tw': 150}, root='fix', leg='fk', lf='w', gear=shin_db, camera=(1, .22, .6))
def tib_band(g): g.mat(-.55, .95); p = V(0, .16, 1.45); g.box([0, .16, 1.49], [.5, .32, .06]); [g.stretch(p, lambda i, k=k: g.sole(k, i, -.075, .06), .025) for k in 'LR']; [g.move(1, .012, .10, BAND, lambda i, k=k: g.sole(k, i, -.085, .05) - V(.055, 0, 0), lambda i, k=k: g.sole(k, i, -.085, .05) + V(.055, 0, 0)) for k in 'LR']; y = g.skin(('shinL', 'shinR'))[:, 1].min(); g.slab([0, .5 * (y + .024), .60], UP_, (.4, .16, max(.012, y - .008)), 0x4A4F57)
ex('Banded Eccentric Tibialis Raise', 'ti', [dict(ap=-14), dict(ap=40)], 4.4, (.05, .66, .72, .94), {'lean': -21, 'hip': (0, 0, 0), 'floor': .019, 'hf': 93, 'kb': 4, 'ha': 5, 'h': (.23, .0, -.29), 'hy': 0, 'el': (.7, 0, -1)}, root='rest', on=('pelvis',), leg='fk', lf='w', arm='flat', gear=tib_band, camera=(1, .25, .6))
