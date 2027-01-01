"""Abdominals: crunches, planks, hanging raises, chops."""
from lib import *
import numpy as np
from sets.a_squat import UP_, SIDES_
from sets.h_press import SPLIT, REST, one
from sets.i_raise import SW, SEATB, bench_seat
from sets.g_push import plank, DIP, DK, bars, bench_x
from sets.k_rows import KN, KNEEL, ropeh, dhandle, ptower
from sets.l_pulls import rack, H, OV
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
CO = 'co hf.4 ob.4'
def matf(z0=-1.5, z1=.25): return lambda g: g.mat(z0, z1)
# --- on the back. The hips stay in place, the body rests on the floor
FL = dict(root='rest', af='c', on=('pelvis', 'chest'), camera=(1, .24, .5)); FEET = dict(fw=.062, fo=5, kn=(.06, 1, 0), hip=(0, 0, -.60))
def floor(name, m, keys, sec, times, base, gear=matf(), **kw): ex(name, m, keys, sec, times, {'lean': -90, 'nod': 4, **base}, **{**FL, 'gear': gear, **kw})
floor('Crunches', 'co ob.3', [dict(bend=0, lean=-87), dict(bend=40, lean=-86, nod=12)], 2.8, REP, {**FEET, **HEAD}); UPS = [dict(bend=0, lean=-87), dict(bend=34, lean=-74, nod=14), dict(bend=16, lean=-22, nod=4)]; UPT = [(0, 0), (.05, 0), (.22, 1), (.46, 2), (.54, 2), (.76, 1), (.95, 0), (1, 0)]
CROSS = dict(u=(.30, -.65, .75), el=(1, -.5, .1), eb=122, tw=60)
floor('Sit-Up', CO, UPS, 3.4, UPT, {**FEET, **HEAD}); floor('Dumbbell Situp', CO, UPS, 3.4, UPT, {**FEET, **CHALICE}, **CUPPED)
floor('Press Sit-Up', CO + ' ch.5 tr.5 fd.5', [dict(bend=0, lean=-87, u=(.0, -.05, 1), eb=8), dict(bend=30, lean=-74, nod=14, u=(.0, .15, 1), eb=8), dict(bend=8, lean=-12, u=(.02, 1, .10), eb=8)], 3.8, UPT, {**FEET, 'el': (1, -.1, .1), 'tw': 90}, prop='bar-light', rig='grip')
LEGF = dict(legL='fk', legR='fk', lf='w'); OVER = dict(u=(.10, 1, .06), el=(1, 0, .2), eb=8, tw=90); PALMS = dict(u=(.22, -1, -.11), el=(1, 0, -.2), eb=8, tw=86, wr=-2)      # palms flat on the floor
floor('V-Up', CO + ' hf.7', [dict(hf=93, **OVER), dict(hf=146, lean=-48, bend=30, nod=6, u=(.04, .10, 1), el=(1, -.3, 0), eb=6, tw=120)], 3.0, REP, dict(kb=5, ha=1, ap=26), **LEGF)
floor('Hollow Body Hold', CO + ' hf.6', [dict(hf=106, lean=-88, bend=22), dict(hf=108, lean=-87, bend=23)], 4.0, HOLD, {'kb': 4, 'ha': 1, 'ap': 28, 'nod': 8, 'u': (.10, 1, .24), 'el': (1, 0, .2), 'eb': 8, 'tw': 90}, **LEGF); floor('Lying Straight Leg Raise', 'co hf.8', [dict(hf=96, lean=-88.5), dict(hf=172, lean=-85.5, u=(.22, -1, -.075), wr=-6)], 3.6, LOWER, dict(kb=6, ha=1, ap=10, **PALMS), rig='palm-flat', **LEGF)
floor('Reverse Crunch', 'co hf.4', [dict(hf=176, kb=92, lean=-84), dict(hf=214, kb=108, lean=-128, bend=44)], 3.0, REP, {'ha': 2, 'ap': 10, **PALMS, 'u': (.22, -1, -.05), 'pin': (0, .042, -.95)}, root='pin', rig='palm-flat', at='back', axes=(0, 1, 1), **LEGF)
bk = [dict(lean=-84, bend=34, twist=24, hfL=172, kbL=112, hfR=108, kbR=12), dict(lean=-84, bend=34, twist=-24, hfR=172, kbR=112, hfL=108, kbL=12)]
floor('Bicycle Crunches', 'co ob.9 hf.5', bk, 2.6, [(0, 0), (.06, 0), (.47, 1), (.56, 1), (.97, 0), (1, 0)], {'ha': 1, 'ap': 20, 'nod': 12, **HEAD}, **LEGF)
BUG = dict(u=(.0, -.02, 1), el=(1, -.1, 0), eb=8, hf=180, kb=90, lean=-86); OUT = dict(uR=(.12, 1, .24), hfL=101, kbL=8, lean=-88.5); 
for n, p in (('Dead Bug', None), ('Dead Bug Weighted', 'dumbbell')): floor(n, 'co hf.5 fd.2', alt(BUG, {**BUG, **OUT}), 5.6, ALT, {'ha': 2, 'ap': 12, 'tw': 92}, prop=p, held='LR' if p else None, **LEGF)
def twist_(name, prop, m='ob co.9 hf.4'): s = dict(twist=38, h=(-.165, -.33, .30)); ex(name, m, [dict(twist=38, look=-14), dict(twist=-38, look=14)], 3.0, [(0, 0), (.06, 0), (.46, 1), (.56, 1), (.96, 0), (1, 0)], {'lean': -42, 'bend': 22, 'nod': 8, 'hf': 129, 'kb': 66, 'ha': 3, 'ap': 6, 'h': (-.130, -.20, .36), 'th': (.1, 1, .15), 'el': (.7, -1, -.1)}, root='rest', on=('pelvis',), af='c', leg='fk', lf='w', gear=matf(-.9, .7), camera=(.9, .26, .9), **(prop or dict(arm='ik')))
twist_('Dumbbell Russian Twist', CUPPED); ALL[-1]['spec']['base'].update({**CHALICE, 'h': (0, -.03, .24)}); twist_('Bodyweight Russian Twist', CLASP); ALL[-1]['spec']['base'].update(h=(0, -.05, .36), th=(0, 1, .15), el=(1, -.5, 0))
# declined bench
def decl(name, keys, sec, times, base, m=CO, **kw): b = lying(-18); b.update(base); ex(name, m, keys, sec, times, b, root='fix', af='c', leg='fk', lf='w', gear=lambda g: g.bench(False), camera=(1, .22, .5), **kw)
decl('Decline Crunch', [dict(bend=2), dict(bend=42, lean=-102, nod=14)], 2.8, REP, HEAD, 'co ob.3'); decl('Decline Sit-Up', [dict(bend=2), dict(bend=36, lean=-86, nod=14), dict(bend=18, lean=-34, nod=6)], 3.6, UPT, HEAD); decl('Dumbbell Decline Crunch Behind Head', [dict(bend=2), dict(bend=42, lean=-102, nod=14)], 2.8, REP, dict(h=(0, .44, .08), th=(0, .5, 1), el=(1, .3, .7)), 'co ob.3', **both('diamond-dumbbell', DIAMOND))
def flag_bench(g): c = g.flat_bench(1.22, .16, ('chest',), .30)
ex('Bench Dragon Flag', 'co la.4 hf.4', [dict(lean=-150, bend=18, nod=40), dict(lean=-98, bend=2, nod=15)], 4.4, LOWER, {'pin': (0, .49, 0), 'hf': 0, 'kb': 3, 'ha': 1, 'ap': 34, 'h': (.165, .43, -.40), 'th': (0, 0, 1), 'el': (1, .4, .2)}, root='pin', at='back', arm='ik', hand='w', leg='fk', rig='grip', gear=flag_bench, camera=(1, .2, .5))
# --- kneeling and sitting
ROPEHEAD = dict(u=(.38, -.42, 1), el=(.4, -1, .3), eb=136, tw=96)
ex('Kneeling Cable Crunch', 'co ob.3', [dict(lean=8, bend=4), dict(lean=26, bend=58, nod=16)], 3.0, REP, {**KN, 'hf': 0, **ROPEHEAD}, af='c', rig='grip', gear=lambda g: (g.mat(-.6, .45), ptower(2.0, lambda g, p: g.cable(p, g.rope(p, .27)), .85)(g)), camera=(1, .24, .6), root='pin', at='knees', leg='fk', lf='w')
def crunch_machine(g):
    c = g.pad(('pelvis', 'thigh'), UP_, (.38, .38, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .06)); ax = g.at('waist') * V(0, 1, 1) + V(0, -.04, -.02); pad_ = lambda i: g.at('waist', i) + g.M[i][1][:, :3] @ V(0, .26, -.185); g.move(1, .34, .07, PAD, lambda i: pad_(i) - g.M[i][1][:, :3] @ Y * .16, lambda i: pad_(i) + g.M[i][1][:, :3] @ Y * .17)
    for s, k in SIDES_: g.handle(k); j = lambda i, s=s: g.at('waist', i) + g.M[i][1][:, :3] @ V(s * .33, .42, -.16); g.move(1, .045, .045, FRAME, lambda i, s=s: V(s * .33, *ax[1:]), j); g.rod(j, lambda i, k=k: g.grip(k, i), .014); g.rod(lambda i, s=s: g.at('waist', i) + g.M[i][1][:, :3] @ V(s * .33, .30, -.21), lambda i: g.at('waist', i) + g.M[i][1][:, :3] @ V(0, .30, -.21), .02, FRAME); g.beam([s * .33, 0, ax[2]], [s * .33, ax[1] + .04, ax[2]], .055)
    g.beam([0, .03, c[2]], [0, c[1] - .07, c[2]], .07); g.beam([-.33, .06, ax[2]], [.33, .06, ax[2]], .05); g.box([0, .03, c[2] - .15], [.07, .06, 1.1]); g.tower(ax[2] - .42, .5, height=1.6); r = (g.at('ankleL') + g.at('ankleR')) / 2; 
ex('Machine Crunch', 'co ob.3', [dict(lean=-6, bend=0), dict(lean=2, bend=50, nod=10)], 3.0, REP, {**SITTING, 'u': (.62, .15, 1), 'el': (.8, -1, .1), 'eb': 118, 'tw': 92}, af='c', root='fix', rig='grip', gear=crunch_machine, camera=(1, .24, .7))
def torso_machine(g):
    c = g.pad(('pelvis', 'thigh'), UP_, (.38, .38, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .06)); g.beam([0, .03, c[2]], [0, c[1] - .07, c[2]], .08); C = lambda i, v: g.at('waist', i) * V(0, 1, 1) + g.M[i][1][:, :3] @ V(*v)
    g.move(1, .30, .06, PAD, lambda i: C(i, (0, .12, -.245)), lambda i: C(i, (0, .44, -.245)))
    for s, k in SIDES_: g.handle(k); g.move(0, .10, .10, PAD, lambda i, s=s: C(i, (s * .155, .06, .22)), lambda i, s=s: C(i, (s * .155, .34, .22))); g.rod(lambda i, k=k: g.grip(k, i), lambda i, s=s: C(i, (s * .155, .20, .22)), .013)
    y = g.at('shoulderL')[1] + .60; g.move(1, .06, .06, FRAME, lambda i: C(i, (0, .30, -.275)), lambda i: V(0, y, g.at('waist')[2] - .275)); g.beam([0, 0, c[2] - .52], [0, y + .05, c[2] - .52], .08); g.beam([0, y, c[2] - .52], [0, y, g.at('waist')[2] - .10], .06); g.box([0, .03, c[2] - .15], [.08, .06, .95]); g.box([0, .03, c[2] + .2], [.55, .06, .07]); g.tower(c[2] - .62, .5, height=1.8)
ex('Selectorized Torso Rotation Machine', 'ob co.7', [dict(twist=38, look=-12), dict(twist=-38, look=12)], 4.0, REP, {**SITTING, 'lean': 0, 'fw': .15, 'u': (.45, -.62, .75), 'el': (1, -.4, -.2), 'eb': 82, 'tw': 92}, af='c', root='fix', rig='grip', gear=torso_machine, camera=(.7, .26, 1))
# --- planks
PLEG = dict(kb=3, ha=2.5, nod=-8); L_ = 1.38
def elbows_on(th=0, up=.235, rad=.042):
    """Slope of the body when the elbows stand on the floor and the upper arms lean th degrees."""
    return np.degrees(np.arcsin((rad + up * np.cos(np.radians(th)) - .205) / L_))
def fore(th=0): return dict(u=(.02, -np.cos(np.radians(th)), np.sin(np.radians(th))), el=(0, -np.sin(np.radians(th)), -np.cos(np.radians(th))), eb=90 - th)
def eplank(name, m, keys, sec=4.0, times=HOLD, base={}, **kw): ex(name, m, keys, sec, times, {**PLEG, 'tw': 180, 'pin': (0, .056, .0), **base}, **{'root': 'pin', 'at': 'elbows', 'leg': 'fk', 'gear': matf(-1.7, .45), 'camera': (1, .22, .4), **kw})
def ep(th, dz=0, **m): a = elbows_on(th); return dict(lean=90 - a, ap=a - 24, **fore(th), **m)
eplank('Front Plank on Elbows', 'co fd.4 g.3 q.3', [ep(0), ep(1)]); eplank('RKC Plank', 'co g.8 q.6 fd.4 ob.4', [ep(6, bend=6, hf=-3), ep(7, bend=8, hf=-4)])
def sliders(g): matf(-1.9, .45)(g); [g.move(1, .16, .20, RUBBER, lambda i, k=k: V(g.at('ankle' + k, i)[0], .002, tip(g, k, i)), lambda i, k=k: V(g.at('ankle' + k, i)[0], .016, tip(g, k, i))) for k in 'LR']
def tip(g, k, i): return (g.at('ankle' + k, i) + g.M[i][g.J.index('foot' + k)][:, :3] @ (V(0, .004, g.b.toe) - g.b.p['ankle' + k] * V(0, 1, 1)))[2] - .02
eplank('Body Saw', 'co fd.6 la.4 g.3', [ep(-8), ep(30)], 3.4, REP, base=dict(fy=0), gear=sliders)
a, back, L = plank(0); ex('Hand Plank', 'co fd.5 tr.3 g.3 q.3', [dict(lean=90 - a, ap=a - 24), dict(lean=90 - a + .4, ap=a - 24, bend=1)], 4.0, HOLD, {'h': (.19, 0, 0), 'el': (.6, .1, -.8), 'pin': (0, 0, -back - L), **PLEG}, root='pin', at='tips', leg='fk', arm='flat', gear=matf(-1.7, .35), camera=(1, .22, .4))
# climbing: the shoulders stay over the hands
SH = dict(root='pin', at='shoulders', leg='fk', arm='flat', camera=(1, .22, .45)); 
def climber(name, m, sec=1.3, **kw): y = L_ * np.sin(np.radians(a)) + .272; b = dict(hf=15.5, kb=5, ap=-14); u = dict(hfL=133, kbL=139, apL=26); w = dict(hfR=133, kbR=139, apR=26); mid = dict(hfL=74, kbL=104, hfR=74, kbR=104, apL=14, apR=14); ex(name, m, [{**b, **u}, {**b, **mid}, {**b, **w}, {**b, **mid}], sec, None, {'h': (.19, 0, .02), 'el': (.6, .1, -.8), 'lean': 84, 'pin': (0, y, 0), 'ha': 2, 'nod': -10}, flow=True, **{**SH, **kw})
climber('Mountain Climber', 'co hf.8 fd.5 q.4')
bd = {**QUAD}; ex('Bird Dog', 'co g.8 lb.7 fd.4', alt(dict(), dict(hL=(.16, .545, 1.08), hfR=-2, kbR=5, apR=10)), 6.0, ALT, {**bd}, root='fix', leg='fk', arm='flat', gear=matf(-1.0, .85), camera=(1, .25, .45)); ALL[-1]['spec']['base'].update(hip=(0, .490, 0)); ALL[-1]['spec']['base'].pop('pin')
def crawl(d): 
    k = []
    for t, (zl, zr, yl, yr) in enumerate(((.66, .34, 0, 0), (.50, .50, 0, .06), (.34, .66, 0, 0), (.50, .50, .06, 0))): k.append(dict(hL=(.19, yl, zl), hR=(.19, yr, zr), fzR=zl - .92, fzL=zr - .92, fyR=yl, fyL=yr, side=(zl - zr) * 6))
    return k
ex('Bear Crawl', 'co fd.8 q.8 tr.5 g.4', crawl(0), 1.9, None, {'lean': 93, 'hip': (0, .475, .02), 'fw': .075, 'fo': 3, 'fp': 58, 'kn': (.1, -.2, 1), 'el': (.6, .1, -.8), 'nod': -14}, root='fix', arm='flat', flow=True, lift=0, camera=(1, .24, .55))
# --- on the side: head to -x
SP = dict(uL=(0, -1, 0), elL=(0, 0, -1), ebL=90, twL=180, ha=0, hf=0, kb=3, ap=8, pin=(.62, .098, 0)); SPK = dict(ground=[('fore1L', 'pside', None, 0)], root='pin', at='ankleL', leg='fk', camera=(.25, .22, 1), gear=lambda g: g.box([-.05, .006, .10], [1.75, .012, .75], BLUE, .005)); TILT = 75.4
HIPR = dict(uR=(.62, -1, -.35), elR=(1, 0, -.5), ebR=92, twR=120)
def sidep(name, m, keys, sec=4.0, times=HOLD, base={}, **kw): ex(name, m, keys, sec, times, {'pside': TILT, **SP, **base}, **{**SPK, **kw})
HIPT = dict(uR=(.55, -1, .05), elR=(1, .2, .3), ebR=88, twR=130)       # in the axes of the trunk
sidep('Elbow Side Plank', 'ob co.9 g.4 ab.5', [dict(), dict(side=-1.5)], base=dict(uR=(.0, 1, .02), elR=(1, 0, -.2), ebR=5, twR=90)); UPARM = dict(uR=(.0, 1, .02), elR=(1, 0, -.2), ebR=5, twR=90)
sidep('Dumbbell Side Plank', 'ob co.9 sd.4 ab.5 g.4', [dict(), dict(side=-1.5)], base=UPARM, prop='dumbbell', held='R'); sidep('Side Plank Lateral Raise', 'ob co.9 sd.8 ab.5', [dict(uR=(.95, -.22, .34), elR=(0, .3, -1)), dict(uR=(.04, 1, .10), elR=(.3, 0, -1))], 3.2, REP, dict(ebR=8, twR=92), prop='dumbbell-small', held='R')
def copen(g): q = g.at('ankleR'); (g.slab([q[0] + .02, q[1] - .055, 0], UP_, (.42, 1.0, .08)), [(g.beam([q[0] + .02, 0, z], [q[0] + .02, q[1] - .12, z], .06), g.box([q[0] + .02, .02, z], [.42, .04, .06])) for z in (-.36, .36)])
ex('Copenhagen Plank', 'ad ob.8 co.7 g.3', [dict(pside=95, side=-21, haL=2, haR=-2), dict(pside=87, side=0, haL=1, haR=1)], 3.6, REP, {**SP, 'pin': (.64, .575, 0), 'hfL': 30, 'kbL': 60, **{**UPARM}}, root='pin', at='ankleR', leg='fk', camera=(.25, .22, 1), gear=copen, ground=[('fore1L', 'pside', None, 0)])
# --- hanging and on the bars
def hang(name, m, hi, lo={}, sec=3.2, base={}, gear=rack, **kw): ex(name, m, [dict(hf=-2, kb=8, bar=(.75, 0), lean=-1, **lo), {'bar': (.74, .06), 'lean': -8, **hi}], sec, REP, {'pin': (0, H, 0), 'gw': .165, 'th': OV, 'el': (1, -.7, -.1), 'ha': 2, 'ap': 26, **base}, arm='bar', barf='sh', root='pin', at='hands', leg='fk', rig='grip', gear=gear, camera=(1, .10, .8), **kw)
hang('Hanging Knee Raises', 'co hf.8 fa.3', dict(hf=112, kb=112, bend=14, bar=(.73, .15))); hang('Hanging Leg Raise', 'co hf.9 fa.3', dict(hf=94, kb=6, bend=8, lean=-9, bar=(.71, .23))); hang('Toes-to-Bar', 'co hf.9 la.5 fa.4', dict(hf=140, kb=4, bend=24, lean=-40, bar=(.60, .30), nod=8), sec=3.4)
UPB = dict(hip=(0, 1.300, 0), lean=1)
def dipk(name, m, hi, base={}, sec=3.0, times=REP, gear=bars, **kw): ex(name, m, [{**UPB, 'hf': -2, 'kb': 8}, {**UPB, 'lean': -4, **hi}] if times is REP else [{**UPB, **hi}, {**UPB, **hi, 'lean': 2}], sec, times, {**DIP, 'ap': 26, **base}, **{**DK, 'gear': gear, **kw})
dipk('Dip Bar Knee Raise', 'co hf.8 tr.3', dict(hip=(0, 1.295, -.09), hf=106, kb=108, bend=12, lean=-1)); 
def feet_db(g): bars(g); f = lambda i: (g.sole('L', i, -.03, .06) + g.sole('R', i, -.03, .06)) / 2; u = lambda i: g.M[i][g.J.index('footL')][:, :3] @ Y; [g.move(0, .115, .115, RUBBER, lambda i, s=s: f(i) + u(i) * s * .075, lambda i, s=s: f(i) + u(i) * s * .145) for s in (-1, 1)]; g.rod(lambda i: f(i) - u(i) * .08, lambda i: f(i) + u(i) * .08, .016)
dipk('Weighted Parallel Bar Straight Leg Raise', 'co hf q.4 tr.3', dict(hip=(0, 1.285, -.15), hf=92, kb=5, bend=6, lean=2), gear=feet_db); dipk('L-Sit Hold Parallel Bars', 'co hf.9 q.5 tr.4', dict(hip=(0, 1.28, -.12), hf=90, kb=4), times=HOLD, sec=4.0)
def captain(g):
    b = g.pad(('chest', 'pelvis'), Z, (.32, .72, .08), centre=g.at('waist') + V(0, .12, 0)); z = b[2] - .10; g.beam([0, .03, z], [0, b[1] + .40, z], .08)
    for s, k in SIDES_:
        e, w = g.at('elbow' + k), g.at('wrist' + k); c = (e + w) / 2 - V(0, .075, .02); g.slab(c, UP_, (.12, .36, .06)); g.beam([c[0], c[1] - .06, z], [c[0], c[1] - .06, c[2] + .20], .05); g.beam([0, c[1] - .06, z], [c[0], c[1] - .06, z], .05); p = g.grip(k, 0); g.tube(p + V(0, -.10, 0), p + V(0, .08, 0), .016, RUBBER); g.beam([c[0], c[1] - .06, c[2] + .18], [p[0], c[1] - .06, p[2]], .035); g.beam([s * .36, 0, z], [s * .36, c[1] - .06, z], .06); g.box([s * .36, .03, z + .35], [.07, .06, 1.0]); g.box([s * .36, .10, z + .30], [.07, .05, .30], DARK)
    g.box([0, .03, z], [.80, .06, .08])
ex("Captain's Chair Knee Raise", 'co hf.8', [dict(hf=-1, kb=8), dict(hf=108, kb=108, bend=10, lean=-3)], 3.0, REP, {'hip': (0, 1.12, 0), 'u': (.30, -1, .04), 'el': (.10, 0, -1), 'eb': 90, 'tw': 90, 'ha': 2, 'ap': 24, 'sh': (0, .035, 0)}, root='fix', leg='fk', rig='grip', gear=captain, camera=(.9, .16, .9))
# --- standing: chops, presses against a side pull, side bends
CH = dict(fw=.155, fo=14, kn=(.3, 0, 1), th=(0, 1, 0), el=(.8, -.6, -.3))
def P(x, y, z, d=.045): return dict(hL=(-x, y - d, z), hR=(x, y + d, z))
def chop(name, a, b, gear, m='ob co.9 fd.4 la.3', sec=3.2): ex(name, m, [dict(**P(*a), twist=34, turn=0, look=6, drop=.03 if a[1] > 1 else .085), dict(**P(*b), twist=-34, look=-6, drop=.085 if a[1] > 1 else .02, lean=8 if a[1] > 1 else 0)], sec, REP, {**CH, 'pturn': 0}, arm='ik', hand='w', soft=True, far=.93, root='high', rig='grip', gear=gear, camera=(-.35, .24, 1))
def side_cable(y, x=1.20): return lambda g: (lambda p: (g.cable(p, lambda i: g.mid(i) + unit(p - g.mid(i)) * .06), g.rod(lambda i: g.mid(i) + unit(p - g.mid(i)) * .07, lambda i: g.mid(i) - unit(p - g.mid(i)) * .10, .0135, 0x4A4F57)))(g.side_tower(x, y, .30))
def side_band(y, x=1.25): return lambda g: (g.beam([x + .04, 0, .30], [x + .04, 1.9, .30], .07), g.box([x + .04, .02, .30], [.4, .04, .5]), g.stretch(V(x, y * g.S, .30), lambda i: g.mid(i), .024), [g.handle(k, .045, BAND) for k in 'LR'])
HI, LO = (.50, 1.76, .30), (-.42, .72, .36)
chop('Cable Wood Chopper', (.56, 1.42, .36), (-.54, 1.08, .36), side_cable(1.35)); chop('Standing High-to-Low Cable Chop', HI, LO, side_cable(2.0)); chop('Cable Standing Low To High Wood Chopper', (.44, .70, .36), (-.48, 1.74, .30), side_cable(.22)); chop('Band Wood Chopper', HI, LO, side_band(1.75))
PF = [dict(h=(-.150, -.20, .20)), dict(h=(-.150, -.17, .60))]
for n, ge in (('Pallof Press', side_band(1.22)), ('Cable Pallof Press', side_cable(1.22))): ex(n, 'ob co.9 fd.3', PF, 3.6, REP, {**SW, 'fw': .10, 'drop': .02, 'th': (0, 1, 0), 'el': (.8, -1, -.2)}, arm='ik', rig='grip', gear=ge, camera=(-.35, .24, 1))
SB = {**SW, **{k + 'R': v for k, v in HEAD.items()}, 'uL': (.10, -1, .02), 'elL': (.3, 0, -1), 'ebL': 7, 'twL': 88}
for n, p, ge in (('Dumbbell Side Bend', 'dumbbell', None), ('Cable Side Bend', None, lambda g: (lambda p: g.cable(p, g.d_handle('L', p)))(g.side_tower(-.80, .18, 0)))): ex(n, 'ob co.5 lb.3', [dict(side=19, pside=2, uL=(.0, -1, .04)), dict(side=-17, pside=-2, uL=(.30, -1, .02))], 3.4, REP, {**SB, 'fw': .085}, prop=p, held='L' if p else None, rig='grip', root='balx', gear=ge, camera=(-.2, .22, 1))
