"""Push-ups, dips and planks on the hands."""
from lib import *
from sets.a_squat import UP_, SIDES_
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
import numpy as np
from shapes import kettlebell
LEG, TRUNK, FOOT = .872, .508, .205            # knee to ankle and hip, hip to shoulder, ankle above the toes
def plank(hy=0, fy=0, arm=.512, knees=False, forward=.0, share=.6):
    """Slope of a straight body on straight arms, and where the shoulders are from the hands. In metres of a 1.82 m body."""
    L = (.425 + TRUNK) if knees else LEG + TRUNK; y0 = fy + (.055 if knees else FOOT); a = 0.
    for _ in range(20): b = share * a; a = np.arcsin(np.clip((hy + arm * np.cos(b) - y0) / L, -.9, .95))
    return np.degrees(a), arm * np.sin(share * a), L * np.cos(a)
def pushup(name, m, wide=.27, hy=0, fy=0, low=.20, knees=False, sec=3.0, el=(.75, .1, -.75), hand={}, base={}, gear=None, fz=0., times=(.05, .46, .52, .93), arm=.512, keys=None, top={}, lowk={}, **kw):
    a, back, L = plank(hy, fy, arm, knees); a2, _, L2 = plank(hy, fy, low, knees, share=.3); z0 = -back - L
    b = {'h': (wide, hy, fz), 'el': el, 'pin': (0, fy + (.055 if knees else 0), z0), 'hf': 0, 'kb': 78 if knees else 3, 'ha': 2.5, 'nod': -10, **hand, **base}
    foot = 66 if not knees else 0; k = [dict(lean=90 - a, ap=foot - (90 - a) if not knees else 40, **top), dict(lean=90 - a2, ap=foot - (90 - a2) if not knees else 40, **lowk)]
    ex(name, m, keys(k) if keys else k, sec, times, b, root='pin', at='knees' if knees else 'tips', leg='fk', **{'arm': 'flat', 'camera': (1, .25, .35), 'gear': gear, **kw}); return k, b
PU = 'ch tr.8 fd.7 co.4'
pushup('Push Up', PU); pushup('Wide Push-Up', 'ch fd.7 tr.5 co.4', wide=.385, el=(.9, .1, -.4), low=.17, arm=.468); pushup('Bodyweight Knee Push Ups', PU, knees=True, arm=.54, low=.29, gear=lambda g: g.mat(-1.5, .2))
pushup('Diamond Push Ups', 'tr ch.8 fd.6 co.4', wide=.085, el=(.75, .1, -.8), hand=dict(hy=38), fz=.02, low=.34)
def box(h, d=.42, w=1.1, z=0.): return lambda g: g.box([0, h * g.S / 2, z], [w, h * g.S, d], WOOD, .015)
def bench_x(h, z=0., w=1.15):
    def g_(g): g.slab([0, h * g.S, z], UP_, (w, .32, .09)); [(g.beam([s * w * .36, 0, z], [s * w * .36, h * g.S - .08, z], .05), g.box([s * w * .36, .02, z], [.05, .04, .42])) for s in (-1, 1)]
    return g_
pushup('Incline Push Up', PU, hy=.44, gear=bench_x(.44)); pushup('Bodyweight Elevated Push Up', PU, hy=.30, gear=box(.30)); pushup('Close Grip Incline Push-Up', 'tr ch.8 fd.6', wide=.13, hy=.44, el=(.35, .1, -1), gear=bench_x(.44)); pushup('Wide Incline Push-Up', 'ch fd.7 tr.5', wide=.40, hy=.44, el=(.9, .1, -.4), low=.17, arm=.468, gear=bench_x(.44))
def low_bar(h): return lambda g: (g.tube([-.75, h * g.S, 0], [.75, h * g.S, 0], .016), [(g.beam([s * .72, 0, 0], [s * .72, h * g.S + .06, 0], .05), g.box([s * .72, .02, 0], [.06, .04, .5])) for s in (-1, 1)])
FEETB = lambda h: (lambda g: bench_x(h, g.at('ankleR')[2] + .06, .95)(g))
def feet_bench(h): return lambda g: (g.slab([0, h * g.S, g.at('ankleR')[2] + .02], UP_, (.95, .34, .09)), [(g.beam([s * .34, 0, g.at('ankleR')[2]], [s * .34, h * g.S - .08, g.at('ankleR')[2]], .05), g.box([s * .34, .02, g.at('ankleR')[2]], [.05, .04, .42])) for s in (-1, 1)])
pushup('Decline Push Up', 'ch.9 fd.9 tr.7 co.5', fy=.42, arm=.492, gear=feet_bench(.42))
def swiss(g): t = (g.sole('L', 0, 0, .10) + g.sole('R', 0, 0, .10)) / 2; g.move(2, .60, .60, BLUE, lambda i: V(0, 0, t[2] - .05), lambda i: V(0, .60, t[2] - .05))
pushup('Stability Ball Feet Elevated Push-Up', 'ch fd.8 tr.7 co.8', fy=.59, arm=.485, gear=swiss)
def bells(g): [kettlebell(g.mesh, g.grip(k, 0), (0, -1, 0), (0, 0, 1)) for k in 'LR']
# grips in the hand: dumbbells or a bar instead of the floor
def gripped(name, m, wide, y, th, el, hy=0, fy=0, gear=None, prop='dumbbell', held='LR', **kw):
    ks, b = pushup(name, m, arm=.572, wide=wide, hy=y - .035, fy=fy, el=el, gear=gear, **kw); e = ALL[-1]; e['spec']['base'].update(h=(wide, y, 0), th=th); e['spec']['modes'].update(arm='ik', hand='w'); e['rig'] = 'grip'; e['prop'] = prop; e['held'] = held
gripped('Dumbbell Close Grip Push-Up', 'tr ch.8 fd.6 co.4', .10, .062, (0, 0, 1), (.35, .1, -1), low=.24); gripped('Plyometric Kettlebell Push-Up', 'ch tr.9 fd.8 co.5', .15, .30, (0, 0, 1), (.4, .1, -1), prop=None, held=None, gear=bells)
gripped('Reverse Grip Incline Push-Up', 'ch.9 bi.5 fd.8 tr.6', .20, .56, (1, 0, 0), (.4, -.3, -1), prop=None, held=None, gear=low_bar(.56))
# archer: one arm stays straight
def archer(k): t, l = k; s = {**l, 'hip': (0, 0, 0), 'pin': (-.27, 0, None)}; return [t, s, mirror(s)]
a, back, L = plank(0, 0, .45); a2, _, L2 = plank(0, 0, .19, share=.3); Z0 = -back - L
def arch(sd): return dict(lean=90 - a2, ap=66 - 90 + a2, pin=(sd * .235, 0, Z0), elL=(.8, .1, -.7), elR=(.4, .6, -.6))
ex('Archer Push-Up', 'ch tr.8 fd.7 co.5', [dict(lean=90 - a, ap=66 - 90 + a, pin=(0, 0, Z0)), arch(-1), arch(1)], 6.0, ALT, {'h': (.43, 0, 0), 'hy': -30, 'el': (.7, .3, -.7), 'kb': 3, 'ha': 5, 'nod': -10}, root='pin', at='tips', leg='fk', arm='flat', camera=(.8, .3, .8))
# shoulder blades only
a, back, L = plank(0, 0, .505); a3, _, _ = plank(0, 0, .555)
ex('Push-Up Plus', 'fd.7 ch.6 co.4 ub.5', [dict(lean=90 - a, ap=a - 24, sh=(0, 0, -.018)), dict(lean=90 - a3, ap=a3 - 24, sh=(-.012, 0, .040), bend=4)], 3.0, REP, {'h': (.24, 0, 0), 'el': (.6, .1, -.8), 'pin': (0, 0, -back - L), 'kb': 3, 'ha': 2.5, 'nod': -10}, root='pin', at='tips', leg='fk', arm='flat', camera=(1, .25, .35))
# leaving the floor: the hands rise with the body
def plyo(name, m, hy=0, jump=.16, gear=None, land=None, sec=2.4):
    a, back, L = plank(hy, arm=.50); a2, _, _ = plank(hy, 0, .20, share=.3); af, _, _ = plank(hy + jump, 0, .462); hang = dict(lean=90 - af, ap=af - 24, h=(.27, hy + jump, .02), hy=0)
    ex(name, m, [dict(lean=90 - a, ap=a - 24), dict(lean=90 - a2, ap=a2 - 24), dict(lean=90 - a - .5, ap=a - 24), hang, dict(lean=90 - a - .5, ap=a - 24)], sec, [0, .36, .56, .67, .78], {'h': (.27, hy, 0), 'el': (.75, .1, -.75), 'pin': (0, 0, -back - L), 'kb': 3, 'ha': 2.5, 'nod': -10}, root='pin', at='tips', leg='fk', arm='flat', flow=True, camera=(1, .25, .35), gear=gear)
plyo('Plyometric Push-Up Test', 'ch tr.9 fd.8 co.5')
plyo('Incline Push-Up Depth Jump', 'ch tr.9 fd.8 co.5', hy=.32, gear=box(.32))
# pike
ex('Pike Push-Up', 'fd sd.6 tr.8 tp.3 co.3', [dict(lean=132, hip=(0, .858, -.43)), dict(lean=142, hip=(0, .79, -.30), nod=-24)], 3.4, (.05, .46, .52, .93), {'h': (.23, 0, .085), 'el': (.7, .3, -.8), 'fw': .06, 'fo': 2, 'fp': 48, 'fz': -.98, 'kn': (.05, -.2, 1), 'nod': -14}, root='fix', arm='flat', camera=(1, .25, .4))
# dips
def bars(g):
    y = g.grip('R', 0)[1]
    for s, k in SIDES_: x, _, z = g.grip(k, 0); g.tube([x, y, z - .42], [x, y, z + .30], .019); g.beam([x, 0, z - .40], [x, y, z - .40], .055); g.beam([x, 0, z + .26], [x, y, z + .26], .055); g.box([x, .02, z - .07], [.07, .04, .95])
    g.beam([g.grip('L', 0)[0], .10, z - .40], [g.grip('R', 0)[0], .10, z - .40], .05)
DIP = {'h': (.285, 1.20, 0), 'th': (0, 0, 1), 'el': (.45, .1, -1), 'hf': 4, 'kb': 62, 'ha': 1, 'hr': 0, 'ap': 22}; DK = dict(root='fix', leg='fk', arm='ik', hand='w', rig='grip', gear=bars, camera=(.9, .2, .9))
ex('Parallel Bar Dips', 'ch tr.9 fd.6', [dict(hip=(0, 1.295, -.005), lean=4), dict(hip=(0, 1.02, -.10), lean=28, hf=34, nod=-6)], 3.2, LOWER, DIP, **DK)
ex('Parallel Bar Support Hold', 'tr fd.5 la.4 co.4', [dict(hip=(0, 1.300, .0), lean=1), dict(hip=(0, 1.302, .002), lean=1)], 4.0, HOLD, {**DIP, 'kb': 4, 'ap': 40}, **DK)
def bench_behind(g): bench_x(.46, g.grip('R', 0)[2] - .115)(g)
ex('Bench Dips', 'tr fd.6 ch.4', [dict(hip=(0, .512, .165), lean=-4), dict(hip=(0, .30, .195), lean=2)], 3.2, LOWER, {'h': (.24, .455, 0), 'th': (-1, 0, 0), 'el': (.25, .2, -1), 'fw': .06, 'fo': 4, 'fz': .99, 'fp': -18, 'kn': (.05, 1, .2), 'sh': (0, .0, 0)}, root='fix', arm='ik', hand='w', rig='palm', gear=bench_behind, camera=(1, .22, .5))
def dip_machine(g):
    c = g.pad(('pelvis', 'thigh'), UP_, (.40, .36, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .08)); b = g.pad(('chest',), Z, (.34, .60, .08)); g.beam([0, .03, b[2] - .10], [0, b[1] + .2, b[2] - .08], .07); g.beam([0, c[1] - .10, c[2]], [0, c[1] - .10, b[2] - .10], .06); g.box([0, .03, c[2] - .1], [.07, .06, 1.1]); g.box([0, .03, b[2] - .1], [1.0, .06, .07]); g.tower(b[2] - .30, .5, height=1.6)
    for s, k in SIDES_:
        g.handle(k); ax = V(s * .50, .98 * g.S, b[2] - .05); g.beam([s * .50, 0, ax[2]], ax, .05); g.move(1, .045, .045, FRAME, lambda i, ax=ax: ax, lambda i, k=k, s=s: V(s * .50, *g.grip(k, i)[1:])); g.rod(lambda i, k=k, s=s: V(s * .50, *g.grip(k, i)[1:]), lambda i, k=k: g.grip(k, i), .012)
ex('Machine Dips', 'tr ch.7 fd.5', [dict(h=(.10, -.25, .02), el=(.5, .1, -1)), dict(h=(.09, -.50, .12), el=(.5, 0, -1))], 3.2, REP, {**SITTING, 'lean': 4, 'th': (0, 0, 1)}, root='fix', arm='ik', rig='grip', gear=dip_machine, camera=(.9, .22, .9))
