"""Biceps, triceps and forearms."""
from lib import *
import numpy as np
from sets.a_squat import smith, UP_, SIDES_
from sets.h_press import under, seat_back, STAND, SPLIT, REST
from sets.i_raise import SW, SEATB, bench_seat, one_arm, R1, prone_incline, PRONEI, PIK
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
BI, HM = 'bi fa.5', 'bi.9 fa.8'
def c(u0=(.10, -1, .02), u1=(.10, -1, .14), e0=(.05, 0, -1), e1=(-.08, 0, -1), eb=(9, 130), tw=(0, 4)): return [dict(u=u0, el=e0, eb=eb[0], tw=tw[0]), dict(u=u1, el=e1, eb=eb[1], tw=tw[1])]
def curl(name, m=BI, keys=None, base=SW, prop='bar-light', held=None, sec=3.2, times=REP, **kw): ex(name, m, keys or c(), sec, times, base, prop=prop, held=held, **{'rig': 'grip', **kw})
U = (.03, -1, .02), (.03, -1, .13)
curl('Barbell Curl', keys=c(*U, (0, 0, -1), (0, 0, -1), tw=(2, 2))); curl('Close-Grip Barbell Curl', keys=c(*U, (.24, 0, -1), (.24, 0, -1), tw=(2, 2))); curl('Wide-Grip Barbell Curl', keys=c(*U, (-.32, 0, -1), (-.32, 0, -1), tw=(2, 2))); curl('Reverse Grip Barbell Curl', 'fa bi.7', c(*U, (0, 0, -1), (0, 0, -1), tw=(176, 176), eb=(9, 122)))
curl('EZ Bar Curl', keys=c((.05, -1, .02), (.03, -1, .13), (0, 0, -1), (0, 0, -1), tw=(14, 14)), prop='ez')
curl('Barbell Drag Curl', keys=c((.06, -1, .0), (.10, -1, -.80), (0, 0, -1), (0, .2, -1), (14, 118), (2, 2)))
two_ = dict(held='LR', prop='dumbbell'); HAM = dict(keys=c(tw=(88, 88)))
curl('Dumbbell Hammer Curl', HM, **HAM, **two_); curl('Seated Dumbbell Curl', base=SEATB, root='fix', gear=bench_seat, keys=c((.16, -1, .0), (.12, -1, .12), tw=(70, 4)), **two_)
def alternate(a, b): return [a, {**{n + 'L': v for n, v in b.items()}, **{n + 'R': v for n, v in a.items()}}, {**{n + 'R': v for n, v in b.items()}, **{n + 'L': v for n, v in a.items()}}]
curl('Alternating Hammer Curl', HM, alternate(*c(tw=(88, 88))), sec=5.2, times=ALT, **two_); curl('Cross-Body Hammer Curl', HM, alternate(c(tw=(88, 88))[0], dict(u=(.10, -1, .16), el=(.72, 0, -1), eb=126, tw=100)), sec=5.2, times=ALT, **two_)
curl('Dumbbell Standing Single Arm Curl', keys=[R1(k) for k in c(tw=(70, 4))], base=one_arm, prop='dumbbell', held='L'); curl('Dumbbell Standing Single Arm Hammer Curl', HM, [R1(k) for k in c(tw=(88, 88))], base=one_arm, prop='dumbbell', held='L')
a, b = c(tw=(4, 4)); curl('Zottman Curl', 'bi fa.9', [a, b, {**b, 'tw': 172, 'eb': 124}, {**a, 'tw': 172}], sec=5.2, times=[(0, 0), (.03, 0), (.32, 1), (.35, 1), (.48, 2), (.51, 2), (.84, 3), (.87, 3), (.98, 0), (1, 0)], **two_)
curl('Kettlebell Curl', keys=c((.16, -1, .02), (.12, -1, .14), tw=(80, 60)), prop='kettlebell', held='LR')
GC = [dict(h=(-.135, -.525, .14)), dict(h=(-.135, -.36, .42)), dict(h=(-.135, -.04, .27)), dict(h=(-.135, -.36, .42))]
for n, p in (('Kettlebell Goblet Curl', 'goblet-kettlebell'), ('Backpack Curls', 'backpack')): ex(n, BI, GC, 3.4, [0, .26, .5, .76], {**SW, 'th': (-1, 0, 0) if p == 'backpack' else (0, 1, .1), 'el': (.35, -1, -.5)}, prop=p, arm='ik', flow=True)
curl('Band Curl', prop=None, keys=c(tw=(30, 4)), gear=under)
FT = lambda at, z=.70, y=.18: (lambda g: at(g, g.tower(z, y, back=1)))
def straight(g, p): g.bar(); g.cable(p, lambda i: g.mid(i))
CAM = (1, .24, .55)
curl('Cable Bar Curl', prop=None, keys=c(*U, (0, 0, -1), (0, 0, -1), tw=(2, 2)), gear=FT(straight), camera=CAM); curl('Cable Bar Reverse Grip Curl', 'fa bi.7', c(*U, (0, 0, -1), (0, 0, -1), tw=(176, 176), eb=(9, 122)), prop=None, gear=FT(straight), camera=CAM)
curl('Cable Rope Hammer Curl', HM, c((-.04, -1, .06), (-.04, -1, .16), (.10, 0, -1), (.10, 0, -1), tw=(90, 90), eb=(12, 122)), prop=None, gear=FT(lambda g, p: g.cable(p, g.rope(p, .11))), camera=CAM)
curl('Bayesian Curl', keys=[R1(k) for k in c((.14, -1, -.42), (.14, -1, -.24), tw=(10, 4), eb=(8, 122))], base={**SPLIT, **REST, 'lean': 6}, prop=None, root='high', gear=lambda g: (lambda p: g.cable(p, g.d_handle('L', p)))(g.tower(g.at('hips')[2] - .95, .20, x=-.24)), camera=(-1, .22, .6))
INCL = dict(lean=-42, hip=(0, .53, -.40), fw=.115, fo=14, fz=0, kn=(.3, .6, 1), nod=18)
for n, m, tw in (('Dumbbell Incline Curl', BI, (50, 4)), ('Dumbbell Incline Hammer Curl', HM, (88, 88))): curl(n, m, c((.16, -1, -.06), (.14, -1, .06), tw=tw), base=INCL, root='fix', gear=lambda g: g.bench(False), camera=(1, .26, .6), **two_)
curl('Spider Curl', keys=c((.02, -1, .06), (.02, -1, .16), (0, 0, -1), (0, 0, -1), tw=(2, 2), eb=(8, 122)), base=PRONEI, **{**PIK, 'af': 'w'})
# Dumbbell Concentration Curl: the back of the arm rests on the inside of the thigh, the free hand lies open on the other leg
def laid(places, fingers, palm, elbow):
    """An open hand that lies somewhere: its place in the room, where the fingers point and where the palm looks."""
    def arm(F, k, sd, sh, p, A): b = F.b; y = unit(V(*fingers)); z = V(*palm); z = unit(z - y * (z @ y)); Q = np.stack([np.cross(y, z), y, z], 1) @ b.p['gripR' + k].T; return V(*places[b.sex]), (lambda axis: Q), unit(V(*elbow))
    return arm
on_thigh = lambda S: dict(lean=46, bend=8, fw=.132, kn=(.59, .4, .9), uL=(-.156, -1, -.10)) if S > .97 else dict(lean=49, bend=10.5, fw=.132, kn=(.51, .4, .9), uL=(.072, -1, -.20))
curl('Dumbbell Concentration Curl', keys=[dict(elL=(1.0, 0, -1), ebL=14, twL=14), dict(elL=(.36, 0, -1), ebL=126, twL=4)], base=dict(hip=(0, .50, -.30), lean=44, bend=8, twist=8, fo=24, fz=.10), own=on_thigh, root='fix', armR='own',
     own_arm=laid({'male': (.29, .565, .125), 'female': (.232, .54, .115)}, (-.15, -.75, .60), (0, -.62, -.78), (.55, -.2, -1)), rig='grip-rest', prop='dumbbell', held='L', gear=bench_seat, camera=(-.5, .22, 1), touch=True, asis=True)
# preacher bench
def preacher(g, sides=.50):
    u = unit(g.at('elbowL') - g.at('shoulderL')); n = unit(np.cross(u, X)); n = n if n[1] > 0 else -n; n = unit(n * V(0, 1, 1)); m = (g.at('elbowL') * .62 + g.at('shoulderL') * .38) * V(0, 1, 1); k = g.pad(('upperL', 'fore0L'), n, (sides, .40, .07), centre=m + n * 0); t = np.cross(X, n); g.beam([0, .03, k[2]], k - n * .10, .06)
    h = g.pad(('pelvis', 'thigh'), UP_, (.36, .34, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .04)); g.beam([0, .03, h[2]], [0, h[1] - .07, h[2]], .07); g.beam([0, .03, h[2] - .15], [0, .03, k[2] + .12], .06); [g.box([0, .025, z], [.55, .05, .07]) for z in (h[2] - .15, k[2] + .12)]
PRE = dict(hip=(0, .56, -.34), lean=20, fw=.14, fo=18, fz=.10, kn=(.45, .4, 1), nod=8); PU_ = (.0, -.80, .72); PE = (0, -.7, -.8)
def pre(name, m=BI, tw=2, prop='ez', held=None, eb=(14, 122), e=(0, 0, 0), gear=preacher, **kw): curl(name, m, [dict(eb=eb[0]), dict(eb=eb[1])], {**PRE, 'u': PU_, 'el': V(*PE) + V(*e), 'tw': tw}, prop, held, root='fix', gear=gear, camera=(1, .26, .6), **kw)
pre('EZ Bar Preacher Curl', tw=14); pre('EZ Bar Reverse Preacher Curl', 'fa bi.7', 164, eb=(14, 112)); pre('Dumbbell Preacher Curl', prop='dumbbell', held='LR', e=(-.16, 0, 0)); pre('Dumbbell Hammer Preacher Curl', HM, 88, 'dumbbell', 'LR')
def preacher_machine(g):
    preacher(g); ax = (g.at('elbowL') + g.at('elbowR')) / 2; [g.lever(ax, lambda i: g.mid(i), s * .34) for s in (-1, 1)]; g.bar(.06); [g.beam([s * .34, 0, ax[2]], [s * .34, ax[1], ax[2]], .05) for s in (-1, 1)]; g.tower(ax[2] + .62, .5, back=1, height=1.5)
pre('Machine Preacher Curl', prop=None, gear=preacher_machine)
def over_bench(g):      # one upper arm on the slope of an incline bench, standing behind it
    u = unit(g.at('elbowL') - g.at('shoulderL')); n = unit(np.cross(u, X)); n = n if n[1] > 0 else -n; m = g.at('shoulderL') + u * .43; k = g.pad(('upperL', 'fore0L'), n, (.26, .60, .08), centre=m, x=X); t = np.cross(X, n); k = k * V(0, 1, 1) + V(m[0] - .06, 0, 0)
    e = k - n * .11; g.beam(e - t * .25, e + t * .25, .06); a, b_ = sorted((e - t * .21, e + t * .21), key=lambda q: q[2]); [(g.beam([q[0], .03, q[2]], q, .06), g.box([q[0], .025, q[2]], [.5, .05, .06])) for q in (a, b_)]; g.beam([a[0], .03, a[2]], [b_[0], .03, b_[2]], .06)
curl('Dumbbell Single Arm Incline Bench Preacher Curl', keys=[dict(ebL=12), dict(ebL=120)], base={**SPLIT, 'lean': 22, 'drop': .05, 'uL': (.02, -.80, .66), 'elL': (0, -.66, -.8), 'twL': 2, 'uR': (.35, -1, .3), 'elR': (.8, 0, -.8), 'ebR': 40, 'twR': 90}, prop='dumbbell', held='L', root='high', gear=lambda g: over_x(g), camera=(-1, .24, .5))
def over_x(g):
    pad_ = g.slab; g.slab = lambda c, n, size, *a, **k: pad_(V(g.at('elbowL')[0] - .06, *c[1:]), n, size, *a, **k); over_bench(g); g.slab = pad_
def towel(g): f = lambda i, k: g.at('ankleR', i) * X + V(-.058 if k == 'L' else .058, .014, g.at('ankleR', i)[2] + .06); g.box(list((f(0, 'L') + f(0, 'R')) / 2 * V(1, 0, 1) + V(0, .004, 0)), [.13, .008, .06], 0xC9CED1); [g.stretch(lambda i, k=k: f(i, k), lambda i, k=k: g.grip(k, i), .05, 0xC9CED1) for k in 'LR']
ex('Towel Isometric Curls', BI, [dict(eb=88), dict(eb=91)], 4.0, HOLD, {**SW, 'fwR': .0, 'fzR': .10, 'fwL': .07, 'fzL': -.10, 'drop': .02, 'lean': 4, 'u': (-.04, -1, .06), 'el': (.12, 0, -1), 'tw': 80}, root='high', rig='grip', gear=towel, camera=CAM)
# --- triceps
def push(name, tw, gear, e=(100, 8), m='tr fa.25', keys=None, base={}, **kw): ex(name, m, keys or [dict(eb=e[0]), dict(eb=e[1])], 3.0, REP, {**SW, 'lean': 12, 'drop': .02, 'u': (.04, -1, .10), 'el': (0, 0, -1), 'tw': tw, **base}, rig='grip', gear=gear, camera=(1, .24, .6), **kw)
HI = lambda at: FT(at, .56, 1.98)
push('Cable Bar Pushdown', 176, HI(straight)); push('Reverse-Grip Tricep Pushdown', 4, HI(straight)); ROPEP = lambda g, p: g.cable(p, g.rope(p, .16))
push('Cable Rope Pushdown', None, HI(ROPEP), keys=[dict(eb=104, u=(-.08, -1, .10), tw=92), dict(eb=8, u=(.08, -1, .06), tw=126)], base={'tw': 92})
def vbar(g, p): t = lambda i: g.mid(i) + unit(p - g.mid(i)) * .10; g.cable(p, t); [(g.rod(t, lambda i, k=k: g.grip(k, i), .0135), g.handle(k, .05)) for k in 'LR']
push('Machine Cable V Bar Push Downs', 132, HI(vbar), base=dict(u=(-.06, -1, .10)))
sr = lambda g, p: (g.rod(lambda i: g.grip('L', i) + unit(p - g.grip('L', i)) * .16, lambda i: g.grip('L', i) - unit(p - g.grip('L', i)) * .08, .0135, 0x4A4F57), g.cable(p, lambda i: g.grip('L', i) + unit(p - g.grip('L', i)) * .16))
push('Cable Single Arm Rope Pushdown', None, lambda g: sr(g, g.tower(.56, 1.98, x=-.2, back=1)), keys=[dict(ebL=104, uL=(.04, -1, .10), twL=92), dict(ebL=8, uL=(.08, -1, .06), twL=120)], base={**REST, 'tw': 92})
def crossed(g):
    for s, k in ((-1, 'R'), (1, 'L')): p = g.side_tower(s * .95, 1.95, .46); g.cable(p, lambda i, k=k: g.grip(k, i)); g.handle(k, .03)
ex('Cross Body Cable Tricep Extension', 'tr', [dict(u=(.34, -.8, .52), el=(1, -.2, -.3), eb=106, tw=96), dict(u=(.40, -1, .16), el=(1, 0, -.6), eb=10, tw=96)], 3.2, REP, {**SW, 'lean': 4}, rig='grip', gear=crossed, camera=(.4, .26, 1))
OEB = dict(u=(.02, 1, .34), el=(.12, .3, 1), tw=92)
def over(name, gear, tw=92, base={}, keys=None, m='tr', **kw): ex(name, m, keys or [dict(eb=112), dict(eb=10)], 3.2, REP, {**SPLIT, 'lean': 24, **OEB, 'tw': tw, 'nod': 6, **base}, **{'root': 'high', 'rig': 'overhead', 'gear': gear, 'camera': (1, .24, .5), **kw})
BK = lambda at, y=1.60: (lambda g: at(g, g.tower(g.at('hips')[2] - .95, y)))
over('Cable Rope Overhead Tricep Extension', BK(ROPEP), base=dict(u=(-.06, 1, .34))); over('Cable Overhead Straight Bar Extensions', BK(straight), tw=172); over('Cable Overhead Tricep Press', BK(ROPEP, .30), base=dict(u=(-.06, 1, .20), lean=8), keys=[dict(eb=118), dict(eb=10)])
SA = {**{k + 'L': v for k, v in OEB.items()}, 'uL': (.10, 1, .12), 'uR': HIPS['u'], 'elR': HIPS['el'], 'ebR': 92, 'twR': 120}
over('Single-Arm Overhead Cable Extension', lambda g: (lambda p: g.cable(p, g.d_handle('L', p)))(g.tower(g.at('hips')[2] - .95, .30, x=-.2)), base={**SA, 'lean': 8}, keys=[dict(ebL=118), dict(ebL=8)], camera=(-1, .24, .5))
over('Single-Arm Tricep Extension', None, base={**SW, **SA, 'lean': 0, 'uL': (.10, 1, .04)}, keys=[dict(ebL=124), dict(ebL=8)], prop='dumbbell', held='L', camera=(-.8, .24, .8))
ex('Dumbbell Seated Overhead Tricep Extension', 'tr', [dict(h=(-.135, .22, -.25)), dict(h=(-.135, .46, -.25)), dict(h=(-.135, .62, .0)), dict(h=(-.135, .46, -.25))], 3.2, [0, .24, .5, .76], {**SITTING, 'hip': (0, .55, -.25), 'lean': -4, 'th': (-1, 0, 0), 'el': (.45, .5, 1)}, flow=True, prop='goblet-dumbbell', root='fix', arm='ik', rig='overhead', gear=lambda g: seat_back(g, high=.50), camera=(1, .24, .5))
KB = {**SW, 'lean': 66, 'drop': .05, 'u': (.10, -1, -.10), 'el': (0, 0, -1), 'tw': 90}
ex('Dumbbell Tricep Kickback', 'tr rd.3', [dict(eb=92), dict(eb=6)], 3.0, REP, KB, af='c', prop='dumbbell', held='LR', camera=(1, .24, .5)); ex('Band Tricep Kickbacks', 'tr rd.3', [dict(eb=92), dict(eb=6)], 3.0, REP, {**KB, 'fzR': .16, 'fzL': -.10}, af='c', root='high', rig='grip', gear=lambda g: [(g.wrap(V(0, .03, g.at('ankleR')[2] + .06), lambda i, k=k: g.grip(k, i), V(-1 if k == 'L' else 1, 0, .4)), g.handle(k)) for k in 'LR'], camera=(1, .24, .5))
ex('Cable Tricep Kickback', 'tr rd.3', [dict(ebL=94), dict(ebL=6)], 3.0, REP, {**SPLIT, 'lean': 58, 'drop': .05, 'uL': (.10, -1, -.10), 'elL': (0, 0, -1), 'twL': 90, 'uR': (.05, -.75, .72), 'elR': (.6, 0, -.6), 'ebR': 26, 'twR': 100}, af='c', root='high', rig='grip', gear=lambda g: (lambda p: g.cable(p, g.d_handle('L', p)))(g.tower(1.05, .45, x=-.2, back=1)), camera=(-1, .24, .5))
def tri_machine(g):
    preacher(g); ax = (g.at('elbowL') + g.at('elbowR')) / 2; [g.lever(ax, lambda i: g.mid(i), s * .34) for s in (-1, 1)]; [g.handle(k) for k in 'LR']; g.rod(lambda i: V(-.34, *g.mid(i)[1:]), lambda i: V(.34, *g.mid(i)[1:]), .013); [g.beam([s * .34, 0, ax[2]], [s * .34, ax[1], ax[2]], .05) for s in (-1, 1)]; g.tower(ax[2] + .62, .5, back=1, height=1.5)
ex('Machine Tricep Extension', 'tr', [dict(eb=118), dict(eb=12)], 3.2, REP, {**PRE, 'u': (0, -.62, .85), 'el': (0, -.9, -.6), 'tw': 90}, root='fix', rig='grip', gear=tri_machine, camera=(1, .26, .6))
# --- wrists. The forearms rest on the thighs or on a bench
WR = dict(hip=(0, .50, -.34), lean=46, bend=6, fw=.10, fo=6, fz=.10, kn=(.2, .5, 1), u=(.0, -1, .16), el=(.0, .0, -1), eb=80, nod=6)
def wrist(name, m, tw, prop, held, keys=None, sec=2.6, times=REP, base={}, gear=bench_seat, **kw): ex(name, m, keys or [dict(wr=-42), dict(wr=44)], sec, times, {**WR, 'tw': tw, **base}, prop=prop, held=held, root='fix', gear=gear, rig='grip', camera=(1, .24, .7), **kw)
SLOW = (.03, .24, .34, .94)
wrist('Barbell Wrist Curl', 'fa', 2, 'bar-empty', None); wrist('Dumbbell Wrist Curl', 'fa', 2, 'dumbbell', 'LR'); wrist('Dumbbell Wrist Extension', 'fa', 176, 'dumbbell', 'LR', keys=[dict(wr=42), dict(wr=-40)])
wrist('Loaded Wrist Flexor Eccentric', 'fa', 2, 'dumbbell', 'LR', sec=5.0, times=SLOW); wrist('Loaded Wrist Extensor Eccentric', 'fa', 176, 'dumbbell', 'LR', keys=[dict(wr=42), dict(wr=-40)], sec=5.0, times=SLOW)
wrist('Cable Wrist Curl', 'fa', 2, None, None, gear=lambda g: (bench_seat(g), (lambda p: (g.bar(), g.cable(p, lambda i: g.mid(i))))(g.tower(1.05, .20, back=1))))
wrist('Controlled Forearm Pronation Supination', 'fa', 90, 'dumbbell', 'L', keys=[dict(twL=8), dict(twL=172)], sec=4.0, base={'uR': (.30, -1, .30), 'ebR': 50, 'twR': 150})
def roll_(g):
    n = g.n - 1; g.rod(lambda i: g.grip('L', i) - X * .10, lambda i: g.grip('R', i) + X * .10, .017, WOOD); y = lambda i: .34 + .62 * (.5 - .5 * np.cos(2 * np.pi * i / n)); g.cable(lambda i: g.mid(i), lambda i: V(0, y(i) + .03, g.mid(i)[2]), .005); g.move(0, .24, .24, RUBBER, lambda i: V(-.03, y(i) - .10, g.mid(i)[2]), lambda i: V(.03, y(i) - .10, g.mid(i)[2]))
W = [dict(wrL=26 * s, wrR=-26 * s) for s in (1, -1)] * 4
ex('Wrist Roller', 'fa fd.5', W, 5.6, None, {**SW, 'u': (-.04, -.10, 1), 'el': (1, -.5, 0), 'eb': 8, 'tw': 92}, rig='grip', flow=True, gear=roll_, camera=(.9, .22, 1))
