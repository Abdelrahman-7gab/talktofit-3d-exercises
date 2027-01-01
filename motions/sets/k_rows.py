"""Rows and face pulls."""
from lib import *
import numpy as np
from sets.a_squat import smith, UP_, SIDES_, RAIL
from sets.h_press import SPLIT, REST, under, one
from sets.i_raise import SW, SEATB, bench_seat, one_arm, prone_incline, PRONEI, PIK
from sets.g_push import plank
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
RM = 'ub la.9 rd.6 bi.6 tp.5 lb.4'; OV, UN, NE = (-1, 0, 0), (1, 0, 0), (0, 0, 1)
cam = (1, .22, .75)
def down(lean, r=.62, out=.02, f=0.):      # straight down from the shoulder, in the axes of the trunk
    a = np.radians(lean); return (out, -r * np.cos(a) - f * np.sin(a) * -1, r * np.sin(a) + f * np.cos(a))
BO = dict(fw=.085, fo=10, drop=.060, nod=-10)
# --- bar
def brow(name, m=RM, lean=52, top=(-.30, .165), gw=.165, th=OV, el=(.45, -.1, -1), base={}, prop='bar', sec=3.2, times=REP, low=None, up={}, **kw):
    _, y, z = down(lean, .64); ex(name, m, [dict(bar=low or (y, z)), dict(bar=top, **up)], sec, times, {**BO, 'lean': lean, 'gw': gw, 'th': th, 'el': el, **base}, prop=prop, **{'arm': 'bar', 'barf': 'press', 'af': 'c', 'load': .4, 'camera': cam, **kw})
brow('Barbell Bent Over Row'); brow('Barbell Bent Over Row - Overhand', 'ub rd.8 la.8 bi.5 tp.6 lb.4', lean=60, gw=.20, top=(-.24, .170), el=(.75, -.1, -1)); brow('Underhand Barbell Row', 'la ub.9 bi.8 rd.5 lb.4', gw=.145, th=UN, el=(.12, -.2, -1), top=(-.31, .170)); brow('Yates Row', 'la ub.9 bi.8 tp.6 lb.4', lean=34, gw=.145, th=UN, el=(.12, -.2, -1), top=(-.37, .150))
brow('Barbell Rear Delt Row', 'rd ub.9 tp.5 bi.4 lb.4', lean=68, gw=.235, top=(-.10, .175), el=(1, .02, -.8))
# on the rails of the machine the bar has one way up. It is given in the room, so the body stands still and only the arms work
ON_RAIL = lambda y: dict(bar=(y, -.063 + RAIL * (y - .598)))
ex('Smith Machine Bent-Over Row', RM, [ON_RAIL(.598), {}], 3.2, REP, {**BO, 'lean': 56, 'drop': .035, 'hip': (0, 0, -.36), 'fz': -.10, 'gw': .165, 'th': OV, 'el': (.45, -.1, -1)}, prop='bar-heavy', arm='bar', barf='w', af='c', root='high', own=lambda S: ON_RAIL(.867 + .45 * (1 - S)), gear=smith, camera=cam)
def pendlay(t): return [(0, 0), (.08, 0), (.36, 1), (.42, 1), (.80, 0), (1, 0)]
ex('Pendlay Row', RM, [dict(lean=80, drop=.105, bar=down(80, .64)[1:]), dict(lean=78, drop=.105, bar=(-.22, .170))], 3.0, pendlay(0), {**BO, 'gw': .185, 'th': OV, 'el': (.7, -.1, -1)}, prop='bar', arm='bar', barf='press', af='c', load=.4, fit={0: ('hands', .225)}, camera=cam)
# --- dumbbells and kettlebells, both hands
NT = lambda lean: (0, np.sin(np.radians(lean)), np.cos(np.radians(lean)))
def drow(name, m=RM, lean=56, out=.13, top=(.11, -.30, .06), el=(.22, -.1, -1), base={}, prop='dumbbell', held='LR', th=None, **kw): ex(name, m, [dict(h=down(lean, out=out)), dict(h=top)], 3.2, REP, {**BO, 'lean': lean, 'hip': (0, 0, -.225), 'th': th or NT(lean), 'el': el, **base}, prop=prop, held=held, **{'arm': 'ik', 'af': 'c', 'root': 'high', 'camera': cam, **kw})
drow('Dumbbell Row Bilateral'); drow('Kettlebell Row', prop='kettlebell', out=.02, top=(.13, -.20, .12))
ex('Backpack Row', RM, [dict(h=(-.135, *down(56, .60)[1:])), dict(h=(-.135, -.30, .20))], 3.2, REP, {**BO, 'lean': 56, 'th': OV, 'el': (.7, -.1, -1)}, prop='backpack', arm='ik', af='c', load=.2, camera=cam)
def band_feet(g): [(g.wrap(g.underfoot(k), lambda i, k=k: g.grip(k, i), V(s, 0, .25)), g.handle(k)) for s, k in SIDES_]
drow('Band Row', prop=None, held=None, gear=band_feet, rig='grip', load=0)
ALTR = lambda lo, hi: [dict(h=lo), dict(hL=hi, hR=lo), dict(hR=hi, hL=lo)]
def gorilla(g): pass
ex('Kettlebell Gorilla Row', RM + ' co.4', [dict(h=down(74, .60, -.10)), dict(hL=(.12, -.08, .12), hR=down(74, .60, -.10), twist=-9), dict(hR=(.12, -.08, .12), hL=down(74, .60, -.10), twist=9)], 4.6, ALT, {**BO, 'fw': .205, 'fo': 24, 'kn': (.5, 0, 1), 'drop': .12, 'lean': 74, 'th': NT(74), 'el': (.3, -.1, -1)}, prop='kettlebell', held='LR', arm='ik', af='c', load=.3, camera=(1, .24, .9), fit={0: ('hands', .27)})
# --- one arm
WH = dict(armL='ik', armR='ik', hand='w', root='fix')
def knee_bench(g):
    q = g.at('kneeR'); c = g.pad(('shinR',), UP_, (.30, 1.16, .08), centre=V(q[0] - .03, 0, .26 * g.S)); g.beam(c - V(0, .10, .42), c - V(0, .10, -.42), .06, .05); g.feet(c, c[2] - .42, c[2] + .42)
KB_ = {'hip': (0, .895, 0), 'lean': 76, 'legs': 0}
def benchrow(name, prop, m=RM): ex(name, m, [dict(hL=(.205, .378, .50), twist=3), dict(hL=(.215, .770, .20), twist=-5)], 3.2, REP, {'hip': (0, .895, 0), 'lean': 84, 'fwL': .115, 'foL': 12, 'fzL': -.02, 'knL': (.2, 0, 1), 'hfR': -2, 'kbR': 88, 'haR': 0, 'apR': 62, 'hR': (.19, .475, .50), 'thR': (-1, 0, .2), 'elR': (.4, 0, -1), 'thL': (0, 0, 1), 'elL': (.25, .6, -1), 'nod': -14}, prop=prop, held='L', legR='fk', lf='w', gear=knee_bench, camera=(-1, .24, .6), **WH)
benchrow('Dumbbell Single Arm Row', 'dumbbell'); benchrow('Kettlebell Single Arm Row', 'kettlebell')
STAG = {'fw': .062, 'fo': 6, 'fzR': .27, 'fzL': -.33, 'fpL': 30, 'kn': (.1, 0, 1), 'drop': .115, 'lean': 58, 'nod': -12, 'hR': (-.06, -.545, .02), 'thR': (-1, 0, .1), 'elR': (.8, 0, -.6), 'thL': (0, 0, 1), 'elL': (.25, .6, -1)}
def stagrow(name, prop='dumbbell', m=RM, lo=(.02, -.62, .02), hi=(.045, -.21, -.24), base={}, **kw): ex(name, m, [dict(hL=lo, twist=4), dict(hL=hi, twist=-7)], 3.2, REP, {**STAG, **base}, **{'prop': prop, 'held': 'L' if prop else None, 'root': 'high', 'arm': 'ik', 'rig': 'grip', 'camera': (-1, .22, .7), **kw})
stagrow('Dumbbell Row Unilateral'); stagrow('Kettlebell Row (Single)', 'kettlebell')
def tbar(P, over=.30, pick='mid', wide=0., d=.40):
    """Bar in a floor joint at P, the hands near its other end."""
    def g_(g):
        q = V(*P) * V(1, 1, g.S); h = (lambda i: g.mid(i)) if pick == 'mid' else (lambda i: g.grip(pick, i)); D = max(np.linalg.norm(h(i) - q) for i in range(g.n)) + over; u = lambda i: unit(h(i) - q); g.rod(lambda i: q, lambda i: q + u(i) * (D - .30), .014); g.rod(lambda i: q + u(i) * (D - .30), lambda i: q + u(i) * D, .025); g.move(0, d, d, RUBBER, lambda i: q + u(i) * (D - .19), lambda i: q + u(i) * (D - .13)); g.box([q[0], .015, q[2]], [.4, .03, .4], DARK); g.tube([q[0], .02, q[2]], [q[0], q[1] + .02, q[2]], .035, FRAME)
        if wide: g.bar(wide)
    return g_
stagrow('Single-Arm Landmine Row', None, lo=(.05, -.60, .10), hi=(.07, -.24, -.10), gear=tbar((-.42, .06, -1.35), .34, 'L')); stagrow('Meadows Row', None, 'ub rd.8 la.8 tp.6 bi.5', lo=(.07, -.60, .06), hi=(.16, -.22, -.12), base={'thL': (-1, 0, 0), 'elL': (1, .5, -.7)}, gear=lambda g: meadows(g), camera=(-.4, .24, 1))
def meadows(g):
    z = g.grip('L', 0)[2]; q = V(g.grip('L', 0)[0] - 1.75, .06, z); D = max(np.linalg.norm(g.grip('L', i) - q) for i in range(g.n)) + .06; u = lambda i: unit(g.grip('L', i) - q); e = lambda s: (lambda i: q + u(i) * (D - s)); g.rod(lambda i: q, e(.36), .014); g.rod(e(.36), e(0), .025); g.move(0, .34, .34, RUBBER, e(.30), e(.24)); g.box([q[0], .015, z], [.4, .03, .4], DARK); g.tube([q[0], .02, z], [q[0], .08, z], .035, FRAME)
TB = dict(fw=.115, fo=14, kn=(.3, 0, 1), drop=.085, lean=50, nod=-10)
def vgrip(P): return lambda g: (tbar(P, .36)(g), [g.handle(k, .06) for k in 'LR'], g.rod(lambda i: g.grip('L', i), lambda i: g.grip('R', i), .012))
ex('Landmine T Bar Rows', RM, [dict(h=(-.12, *down(50, .60)[1:])), dict(h=(-.12, -.30, .20))], 3.2, REP, {**TB, 'th': NT(50), 'el': (.4, -.1, -1)}, arm='ik', af='c', load=.35, rig='grip', gear=vgrip((0, .06, -1.25)), camera=cam)
# --- on a bench, chest down
PI = dict(lean=56, hip=(0, .72, -.32), fw=.115, fo=8, fz=-.56, fp=40, kn=(.12, 0, 1), nod=-10)
def prow(name, m=RM, top=(.05, -.28, .0), el=(.2, -.1, -1), th=None, base=PI, prop='dumbbell', held='LR', low=None, **kw): ex(name, m, [dict(h=low or down(base['lean'], .61)), dict(h=top)], 3.2, REP, {**base, 'th': th or NT(base['lean']), 'el': el}, prop=prop, held=held, **{**PIK, 'arm': 'ik', 'rig': 'grip', **kw})
prow('Chest-Supported Dumbbell Row', el=(.6, -.1, -1), top=(.13, -.33, .02)); prow('Dumbbell Incline Row (Elbows In)', 'la ub.9 rd.5 bi.6')
def tmachine(g):
    prone_incline()(g); q = V(0, .30, g.at('hips')[2] - .55); h = lambda i: g.mid(i); D = max(np.linalg.norm(h(i) - q) for i in range(g.n)); u = lambda i: unit(h(i) - q); e = lambda s: (lambda i: q + u(i) * (D + s)); 
    for s in (-1, 1): off = V(s * .45, 0, 0); g.move(1, .045, .045, FRAME, lambda i, o=off: q + o, lambda i, o=off: h(i) + o)
    g.bar(.10); g.rod(lambda i: h(i) - X * .46, lambda i: h(i) + X * .46, .016, FRAME); g.box([0, .03, q[2]], [1.0, .06, .07]); g.beam([0, .03, q[2]], [0, q[1], q[2]], .07); g.beam(q - X * .47, q + X * .47, .05)
    for s in (-1, 1): g.move(0, .36, .36, RUBBER, lambda i, s=s: h(i) + V(s * .285, 0, 0), lambda i, s=s: h(i) + V(s * .335, 0, 0))
    g.box([0, .025, (q[2] + g.at('hips')[2]) / 2], [.06, .05, abs(q[2] - g.at('hips')[2]) + .5])
prow('Chest-Supported T-Bar Row', low=(.02, *down(56, .60)[1:]), top=(.02, -.24, .17), th=OV, el=(.7, -.1, -1), prop=None, held=None, gear=tmachine)
def tbar_machine(g):
    """Standing on a foot plate, the arm of the machine turns low in front."""
    q = V(0, .14, g.at('ankleR')[2] - 1.0); g.box([0, .05, g.at('ankleR')[2] + .04], [.80, .10 * g.S - .01, .46], DARK); h = lambda i: g.mid(i); g.move(1, .06, .06, FRAME, lambda i: q, h); g.bar(.10); e = lambda s: (lambda i: h(i) + unit(h(i) - q) * s); g.move(1, .05, .05, FRAME, h, e(.34)); g.move(0, .40, .40, RUBBER, lambda i: e(.24)(i) - X * .085, lambda i: e(.24)(i) - X * .035); g.move(0, .40, .40, RUBBER, lambda i: e(.24)(i) + X * .035, lambda i: e(.24)(i) + X * .085); g.box([0, .03, q[2]], [.6, .06, .10]); g.beam([0, .03, q[2]], [0, .14, q[2]], .08); [g.box([s * .43, .03, (q[2] + g.at('ankleR')[2]) / 2 + .1], [.06, .06, 1.45]) for s in (-1, 1)]
ex('Machine Plate Loaded T Bar Row', RM, [dict(h=(.0, *down(50, .60)[1:])), dict(h=(.0, -.27, .19))], 3.2, REP, {**TB, 'fw': .10, 'fy': .10, 'drop': .085 - .1 / 1.82, 'th': OV, 'el': (.6, -.1, -1)}, arm='ik', af='c', load=.35, rig='grip', gear=tbar_machine, camera=cam)
SEAL = dict(lean=90, hip=(0, .86, 0), hf=-3, kb=8, ha=2, ap=52, nod=-14)
def high_bench(g): g.flat_bench(1.30, .08, ('pelvis', 'chest'), .26)
def seal(name, prop, top=(-.24, .165), gw=.19): ex(name, 'ub la.8 rd.7 tp.5 bi.5', [dict(bar=(0, .62)), dict(bar=top)], 3.2, REP, {**SEAL, 'th': OV, 'gw': gw, 'el': (.7, -.1, -1)}, prop=prop, arm='bar', barf='press', af='c', root='fix', leg='fk', gear=high_bench, camera=(1, .22, .5))
seal('Seal Row', 'bar', gw=.20); seal('Lying Cambered Barbell Row', 'cambered', gw=.20)
# --- hanging under a bar
def hang_under(H, a1, contact=.17, thick=.172, arm=.54):
    """A straight body on its heels under a bar at height H: distance of the heels from the bar and the slope with straight arms."""
    L, y0 = LEGS + TR, .075; C = L - contact; a = np.radians(a1); z = C * np.cos(a) - thick * np.sin(a); H = y0 + C * np.sin(a) + thick * np.cos(a); b = a
    for _ in range(60): dy = np.sqrt(max(.01, arm ** 2 - (L * np.cos(b) - z) ** 2)); b = b + .5 * (np.arcsin((H - dy - y0) / L) - b)
    return H, z, np.degrees(b)
LEGS, TR = .872, .508
def under_bar(name, m, a1=31, gw=.18, th=OV, el=(.6, -.1, -1), knees=0, contact=.17):
    H, z, a0 = hang_under(0, a1, contact)
    def rack(g): y = g.bars[0][1]; g.tube([-.72, y, 0], [.72, y, 0], .0155); [(g.beam([s * .70, 0, 0], [s * .70, y + .5, 0], .06), g.box([s * .70, .025, 0], [.07, .05, .9])) for s in (-1, 1)]; g.beam([-.70, y + .46, 0], [.70, y + .46, 0], .05)
    ex(name, m, [dict(lean=-90 + a0, nod=4), dict(lean=-90 + a1, nod=10)], 3.2, REP, {'bar': (H, 0), 'gw': gw, 'th': th, 'el': el, 'pin': (0, .075, z), 'hf': 0, 'kb': 3, 'ha': 2.5, 'ap': -8, 'bend': -2}, arm='bar', barf='w', af='c', root='pin', at='feet', leg='fk', rig='grip', gear=rack, camera=(1, .22, .5))
under_bar('Inverted Row', 'ub la.8 rd.7 bi.6 co.4')
def door(g):
    h = g.mid(0) + V(0, 0, 0); z = h[2] + .34; g.beam([.0, 0, z], [.0, 2.1, z], .09, .12, WOOD); g.beam([.90, 0, z], [.90, 2.1, z], .09, .12, WOOD); g.box([.45, 2.10, z], [.99, .09, .12], WOOD)
    for k in 'LR': g.stretch(V(0, h[1] + .05, z), lambda i, k=k: g.grip(k, i), .05, 0xC9CED1); g.stretch(lambda i, k=k: g.grip(k, i), lambda i, k=k: g.grip(k, i) - V(0, .22, -.02), .05, 0xC9CED1)
ex('Towel Doorframe Row', 'ub la.8 bi.7 rd.5 fa.5', [dict(lean=-30, h=(-.10, -.02, .62)), dict(lean=-11, h=(-.08, -.22, .20))], 3.2, REP, {'pin': (0, .075, .10), 'hf': 0, 'kb': 6, 'ha': 3, 'ap': 0, 'th': (0, 1, 0), 'el': (.4, -.6, -1)}, arm='ik', af='w', root='pin', at='feet', leg='fk', rig='grip', gear=door, camera=(1, .22, .5))
# --- renegade row
A, _, L = plank(.235, 0, .612, share=0)      # straight arms, with the shoulders over the kettlebells
ex('Kettlebell Renegade Rows', 'ub la.9 co.9 tr.4 bi.5 rd.5', [dict(), dict(hL=(.20, .63, -.17), twist=-7), dict(hR=(.20, .63, -.17), twist=7)], 5.0, ALT, {'lean': 90 - A, 'ap': A - 24, 'pin': (0, 0, .075 - L), 'th': (0, 0, 1), 'el': (.3, .4, -1), 'kb': 3, 'ha': 9, 'nod': -10}, own=lambda S: dict(h=(.15, .270 / S, 0)), root='pin', at='tips', leg='fk', arm='ik', hand='w', prop='kettlebell', held='LR', camera=(.9, .25, .7))
# --- cables, sitting
SR = dict(hip=(0, .44, 0), fw=.075, fo=5, fy=.12, fz=.86, fp=-24, kn=(.12, 1, .3))
def row_bench(y=.62, dx=0, at=None):
    def g_(g):
        c = g.pad(('pelvis', 'thigh'), UP_, (.32, .74, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .12)); g.feet(c, c[2] - .28, c[2] + .28)
        for s, k in SIDES_: p = g.sole(k, 0, .012, .05); F = g.M[0][g.J.index('foot' + k)][:, :3]; g.slab(p - F @ Y * .012, F @ Y, (.15, .30, .02), DARK, x=X)
        zt = g.sole('L', 0)[2] + .42; g.beam([0, .06, c[2]], [0, .06, zt], .06); p = g.tower(zt, y, x=dx, back=1, height=2.0); g.beam([-.2, g.sole('L', 0)[1] - .06, zt - .36], [.2, g.sole('L', 0)[1] - .06, zt - .36], .05); (at or straight)(g, p)
    return g_
def straight(g, p, more=.07): g.bar(more); g.cable(p, lambda i: g.mid(i))
def vhandle(g, p): t = lambda i: g.mid(i) + unit(p - g.mid(i)) * .11; g.cable(p, t); [(g.rod(t, lambda i, k=k: g.grip(k, i), .009), g.handle(k, .06)) for k in 'LR']
def dhandle(g, p): g.cable(p, g.d_handle('L', p))
def dtwo(g, p): [g.cable(p, g.d_handle(k, p)) for k in 'LR']
def ropeh(g, p): g.cable(p, g.rope(p, .14))
def crow(name, m, a, b, th, el, at=straight, gear=None, base={}, y=.62, sec=3.2, keys=None, **kw): ex(name, m, keys or [dict(h=a, lean=8), dict(h=b, lean=-6)], sec, REP, {**SR, 'th': th, 'el': el, **base}, root='fix', arm=kw.pop('arm', 'ik'), rig='grip', gear=gear or row_bench(y, at=at), camera=kw.pop('camera', (1, .22, .55)), **kw)
FWD = (-.12, -.12, .60); IN_ = (-.115, -.29, .185)
crow('Machine Seated Cable Row', RM, FWD, IN_, (0, 1, 0), (.35, -.6, -1), vhandle); crow('Wide-Grip Seated Cable Row', 'ub rd.8 la.8 bi.5 tp.5', (.13, -.10, .59), (.16, -.20, .20), OV, (1, -.3, -.8), lambda g, p: straight(g, p, .12)); crow('Straight Bar Bench Mid Row', RM, (-.02, -.12, .60), (.01, -.27, .19), OV, (.6, -.5, -1))
crow('Cable Supinating Row', RM + ' bi.7', None, None, OV, None, dtwo, keys=[dict(h=(-.08, -.10, .60), lean=8, th=(-1, .1, 0), el=(.5, -.7, -1)), dict(h=(.0, -.29, .14), lean=-6, th=(.8, .7, 0), el=(.12, -.7, -1))])
SIDE1 = dict(uR=(.22, -1, .42), elR=(.5, 0, -1), ebR=34, twR=100)
def onerow(name, a, b, th, el, m=RM, **kw): crow(name, m, None, None, OV, None, dhandle, keys=[dict(hL=a, lean=8, thL=th[0], twist=9, **{'elL': el}), dict(hL=b, lean=-3, thL=th[1], twist=-8, **{'elL': el})], base={**SIDE1, 'th': OV, 'el': (.5, -.5, -1)}, arm='fk', armL='ik', camera=(-1, .22, .55), **kw)
onerow('Cable Seated Single Arm Row', (-.14, -.12, .60), (.0, -.29, .12), ((0, 1, 0), (0, 1, 0)), (.25, -.7, -1)); onerow('Cable Single Arm Underhand Grip Row', (-.14, -.12, .60), (.0, -.29, .12), ((1, .1, 0), (1, .1, 0)), (.05, -.7, -1), 'la ub.9 bi.8 rd.5')
# --- cables, standing
def ptower(y, at, z=1.05, x=0): return lambda g: at(g, g.tower(z, y, x=x, back=1))
ST = dict(fw=.085, fo=10, drop=.030, lean=10)
def srow(name, m, a, b, th, el, gear, base={}, sec=3.2, keys=None, **kw): ex(name, m, keys or [dict(h=a), dict(h=b)], sec, REP, {**ST, 'th': th, 'el': el, **base}, **{'arm': 'ik', 'rig': 'grip', 'gear': gear, 'camera': (1, .22, .6), **kw})
srow('Cable Row Bar Standing Row', RM, (-.02, -.16, .58), (.01, -.29, .19), OV, (.6, -.5, -1), ptower(.95, straight), base=dict(lean=14, drop=.045))
STA = {'fw': .062, 'fo': 6, 'fzR': .24, 'fzL': -.24, 'fpL': 26, 'kn': (.1, 0, 1), 'drop': .042, 'lean': 14, 'uR': HIPS['u'], 'elR': HIPS['el'], 'ebR': 92, 'twR': 120}
def sone(name, m, a, b, th, el, y=.95, **kw): srow(name, m, None, None, OV, None, ptower(y, dhandle, x=-.12), {**STA, 'thL': th, 'elL': el}, keys=[dict(hL=a, twist=10), dict(hL=b, twist=-8)], arm='fk', armL='ik', root='high', camera=(-1, .22, .6), **kw)
sone('Cable Single Arm Neutral Grip Row', RM, (-.08, -.16, .58), (.02, -.28, .06), (0, 1, 0), (.25, -.6, -1)); sone('Cable Single Arm Rear Delt Row', 'rd ub.8 tp.5 bi.3', (-.10, -.02, .60), (.24, .0, .10), (-1, 0, 0), (1, .05, -.7), 1.45)
def high_bench_row(g):
    n = V(0, .28, -1); c = g.pad(('chest',), n, (.28, .60, .08)); t = np.cross(X, unit(n)); e = c - unit(n) * .11; g.beam(e - t * .28, e + t * .28, .06); h = g.pad(('pelvis', 'thigh'), UP_, (.34, .36, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .02)); g.beam([0, .03, h[2]], [0, h[1] - .07, h[2]], .07); g.beam([0, .03, e[2] + .06], [0, e[1] - .12, e[2] + .02], .06); g.box([0, .03, (h[2] + e[2]) / 2], [.07, .06, .8]); [g.box([0, .025, z], [.5, .05, .06]) for z in (h[2] - .1, e[2] + .1)]; dhandle(g, g.tower(e[2] + .95, 1.95, x=-.15, back=1))
ex('Cable Single Arm High Row Bench Supported', 'la ub.9 rd.6 bi.6', [dict(hL=(-.06, .34, .50)), dict(hL=(.04, -.13, .10), elL=(.35, -.7, -1))], 3.2, REP, {**SITTING, 'hip': (0, .54, -.30), 'lean': 12, 'fw': .14, 'fz': .0, 'fo': 20, 'kn': (.5, .3, 1), 'uR': (.25, -.8, .55), 'elR': (.6, 0, -1), 'ebR': 40, 'twR': 100, 'thL': (0, .8, -.6), 'elL': (.4, -1, -.5)}, root='fix', arm='fk', armL='ik', rig='grip', gear=high_bench_row, camera=(-1, .24, .6))
# --- machines: sitting with the chest on a pad
def row_machine(axle, x=.36, plates=True, sides='LR', chest=True):
    """axle: (up, forward) from the middle of the shoulders."""
    def g_(g):
        h = g.pad(('pelvis', 'thigh'), UP_, (.38, .38, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .06)); m = (g.at('shoulderL') + g.at('shoulderR')) / 2; ax = V(0, *(m[1:] + np.array(axle) * g.S)); c = g.pad(('chest',), V(0, .08, -1), (.26, .40, .08)); zc = max(ax[2], c[2] + .30); g.beam([0, c[1], c[2] + .06], [0, c[1], zc], .05); g.beam([0, .03, zc], [0, max(ax[1], c[1]) + .04, zc], .08); g.beam([0, .03, h[2]], [0, h[1] - .07, h[2]], .07); g.box([0, .03, (h[2] + zc) / 2], [.08, .06, abs(zc - h[2]) + .3]); g.box([0, .03, h[2] - .12], [.55, .06, .07]); g.box([0, .03, zc], [.9, .06, .08]); g.beam([-x, ax[1], ax[2]], [x, ax[1], ax[2]], .05); g.beam([0, ax[1], ax[2]], [0, ax[1], zc], .06)
        for s, k in SIDES_:
            if k not in sides: g.fix(1, .045, .045, FRAME, V(s * x, *ax[1:]), V(s * x, *g.grip('L' if k == 'R' else 'R', 0)[1:])); f = lambda i, s=s: V(s * x, *g.grip('L', 0)[1:])
            else: g.handle(k); f = lambda i, k=k, s=s: V(s * x, *g.grip(k, i)[1:]); g.move(1, .045, .045, FRAME, lambda i, s=s: V(s * x, *ax[1:]), f); g.rod(f, lambda i, k=k: g.grip(k, i), .013)
            if plates: q = lambda i, f=f, s=s: f(i) * .62 + V(s * x, *ax[1:]) * .38; g.move(0, .38, .38, RUBBER, lambda i, q=q, s=s: q(i) + V(s * .05, 0, 0), lambda i, q=q, s=s: q(i) + V(s * .10, 0, 0)); g.rod(lambda i, q=q: q(i), lambda i, q=q, s=s: q(i) + V(s * .16, 0, 0), .022)
        if not plates: g.tower(zc + .10, .5, back=1, height=1.7)
    return g_
MR = {**SITTING, 'hip': (0, .55, -.30), 'lean': 5, 'fz': .18}
def mrow(name, m, a, b, th, el, axle, mk={}, both=True, **kw): one_ = {} if both else dict(uR=(.22, -1, .42), elR=(.5, 0, -1), ebR=34, twR=100); K_ = (lambda q: dict(h=q)) if both else (lambda q: dict(hL=q)); ex(name, m, [K_(a), K_(b)], 3.2, REP, {**MR, 'th': th, 'el': el, **one_}, root='fix', rig='grip', gear=row_machine(axle, **mk), camera=(1, .24, .7) if both else (-1, .24, .7), **({'arm': 'ik'} if both else {'armL': 'ik'}), **kw)
HR = 'la ub.9 rd.6 bi.6'; UPH, DNH = (.02, .36, .48), (.10, -.12, .08)
mrow('Hammer Strength High Row', HR, UPH, DNH, (-.5, .6, -.5), (.6, -1, -.5), (.62, .72)); mrow('Hammer Strength Single Arm High Row', HR, UPH, DNH, (-.5, .6, -.5), (.6, -1, -.5), (.62, .72), dict(sides='L'), False)
mrow('Hammer Strength Iso-Lateral Row', RM, (.0, -.08, .60), (.07, -.20, .08), (0, 1, 0), (.4, -.5, -1), (-.72, .55)); mrow('Hammer Strength Single Arm Iso Lateral Row', RM, (.0, -.08, .60), (.07, -.20, .08), (0, 1, 0), (.4, -.5, -1), (-.72, .55), dict(sides='L'), False)
mrow('Machine Neutral Row', RM, (.0, -.12, .59), (.05, -.24, .08), (0, 1, 0), (.3, -.5, -1), (.62, .42), dict(plates=False)); mrow('Machine Underhand Row', 'la ub.9 bi.8 rd.5', (-.02, -.14, .59), (.03, -.27, .10), UN, (.05, -.6, -1), (.62, .42), dict(plates=False))
# --- face pulls
FP = 'rd ub.8 tp.7 bi.3'; FA = [dict(h=(-.11, .06, .60), th=(0, 1, -.05), el=(.9, -.6, 0)), dict(h=(.06, .13, .14), th=(.1, .35, -1), el=(1, .02, -.35))]
def face(name, gear, base={}, keys=FA, **kw): ex(name, FP, keys, 3.2, REP, {**ST, 'lean': 0, 'drop': .02, **base}, **{'arm': 'ik', 'rig': 'grip', 'gear': gear, 'camera': (1, .24, .7), **kw})
face('Cable Rope Face Pulls', ptower(1.75, ropeh)); face('Cable Bar Face Pull', ptower(1.75, straight), keys=[dict(h=(.0, .06, .60), th=OV, el=(1, -.4, 0)), dict(h=(.05, .06, .20), th=OV, el=(1, .05, -.3))])
KN = dict(hf=0, kb=92, ha=3, ap=60, pin=(0, .056, 0), lean=0, fw=.1); KNEEL = dict(root='pin', at='knees', leg='fk')
face('Cable Rope Kneeling Face Pull', lambda g: (g.mat(-.65, .30), ptower(1.45, ropeh)(g)), KN, **KNEEL)
face('Cable Seated Rope Face Pull', row_bench(1.25, at=ropeh), {**SR, 'lean': -4}, root='fix')
def band_post(y, z=1.05): return lambda g: (g.beam([0, 0, z + .04], [0, 2.1, z + .04], .08), g.box([0, .02, z], [.6, .04, .4]), [(g.stretch(V(s * .02, y * g.S, z), lambda i, k=k: g.grip(k, i), .022), g.handle(k, .045, BAND)) for s, k in SIDES_])
face('Band High Face Pull', band_post(1.95))
