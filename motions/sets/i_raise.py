"""Raises, upright rows, shrugs and rotations of the shoulder."""
from lib import *
from sets.a_squat import smith, UP_, SIDES_
from sets.h_press import two, one, under, seat_back, STAND, SPLIT, REST, SITP
from sets.e_glutes import sidemat
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
SW = dict(fw=.075, fo=9, drop=.004, lean=2)
def bench_seat(g):
    if g.piece: return g.rest_on()
    c = g.pad(('pelvis', 'thigh'), UP_, (.34, 1.0, .08), centre=g.at('hips') * V(0, 1, 1) - V(0, 0, .22)); g.feet(c, c[2] - .34, c[2] + .30)
SEATB = dict(hip=(0, .53, -.30), lean=3, fw=.10, fo=10, fz=.12, kn=(.2, .4, 1))
R1 = lambda k: {n + 'L': v for n, v in k.items()}
# --- to the side
LA, LB = dict(u=(.17, -1, .05), el=(.2, 0, -1), eb=12, tw=88), dict(u=(1, -.07, .16), el=(.0, -.25, -1), eb=14, tw=94)
def raise_(name, m='sd fd.4 tp.4', a=LA, b=LB, base=SW, sec=3.2, prop='dumbbell', held='LR', times=(.05, .42, .49, .94), keys=None, **kw): ex(name, m, keys or [a, b], sec, times, base, prop=prop, held=held if prop else None, **{'rig': 'grip', **kw})
raise_('Dumbbell Lateral Raise'); raise_('Dumbbell Seated Lateral Raises', base=SEATB, root='fix', gear=bench_seat); FULL = dict(u=(.12, 1, .02), el=(1, -.2, .2), eb=8, tw=96)
raise_('Dumbbell Seated Full Lateral Raise', 'sd fd.6 tp.7', keys=[LA, LB, FULL, LB], base=SEATB, root='fix', gear=bench_seat, sec=4.2, times=[0, .28, .5, .72], flow=True, rig='overhead')
raise_('Band Lateral Raise', prop=None, gear=under); one_arm = {**SW, **REST}
raise_('Band Single Arm Lateral Raise', a=R1(LA), b=R1(LB), base=one_arm, prop=None, gear=lambda g: (g.wrap(g.underfoot('L'), lambda i: g.grip('L', i), V(-1, 0, .25)), g.handle('L')))
CL = dict(uL=(-.10, -1, .26), elL=(.6, 0, -1), ebL=14, twL=100)
raise_('Cable Low Single Arm Lateral Raise', a=CL, b=R1(LB), base={**SW, 'uR': HIPS['u'], 'elR': HIPS['el'], 'ebR': 92, 'twR': 120}, prop=None, gear=lambda g: (lambda p: g.cable(p, g.d_handle('L', p)))(g.side_tower(.95, .18, .10)), camera=(.55, .24, 1))
POST = {'h': (.17, 1.30, .02), 'th': (0, 1, 0), 'elR': (.3, -1, -.3)}
def lean_post(g): x, y, z = g.grip('R', 0); g.tube([x, 0, z], [x, 2.0, z], .022, FRAME); g.box([x + .02, .02, z], [.40, .04, .40], DARK)
def leaning(name, a, b, gear, **kw): raise_(name, a=a, b=b, base={**SW, 'pside': 17, 'hip': (-.03, 0, 0), 'fw': .045, 'h': (.32, 1.34, .02), 'th': (0, 1, 0), 'elR': (.3, -1, -.3)}, armR='ik', hand='w', root='fix2', gear=gear, camera=(.35, .24, 1), **kw)
LE = dict(uL=(.02, -1, .06), elL=(.2, 0, -1), ebL=10, twL=88)
def lean_ex(name, prop, gear, lo=LE): ex(name, 'sd fd.4 tp.4', [lo, dict(uL=(1, .06, .14), elL=(0, -.25, -1), ebL=12, twL=94)], 3.2, REP, {'hip': (-.13, .935, .0), 'pside': 16, 'fwL': .03, 'fwR': .055, 'fo': 6, 'kn': (.1, 0, 1), 'h': (.375, 1.33, .02), 'th': (0, 1, 0), 'elR': (.2, -1, -.3)}, prop=prop, held='L' if prop else None, armR='ik', hand='w', root='fix', rig='grip', gear=gear, camera=(.35, .24, 1))
lean_ex('Leaning Single Arm Dumbbell Lateral Raise', 'dumbbell', lean_post); lean_ex('Leaning Cable Lateral Raise', None, lambda g: (lambda p: (g.cable(p, g.d_handle('L', p)), g.tube(g.grip('R', 0) - Y * .12, g.grip('R', 0) + Y * .12, .016), g.beam(g.grip('R', 0) + Y * .1, V(.80, g.grip('R', 0)[1] + .1, .30), .03), g.beam(g.grip('R', 0) - Y * .1, V(.80, g.grip('R', 0)[1] - .1, .30), .03)))(g.side_tower(.66, .16, .30)), lo={**LE, 'uL': (-.10, -1, .36)})
def lateral_machine(g):
    a, c = seat_back(g)
    for s, k in SIDES_: ax = g.at('shoulder' + k) + V(0, .02, -.24); e = lambda i, k=k, s=s: g.at('elbow' + k, i) + (g.at('elbow' + k, i) - g.at('shoulder' + k, i)) * .02 + unit(np.cross(g.at('elbow' + k, i) - g.at('shoulder' + k, i), Z)) * -s * .062; g.move(1, .09, .06, PAD, lambda i, e=e: e(i) - Z * .09, lambda i, e=e: e(i) + Z * .12); q = lambda i, e=e, z=ax[2]: V(*e(i)[:2], z); g.move(1, .05, .05, FRAME, lambda i, ax=ax: ax, q); g.move(1, .04, .04, FRAME, q, lambda i, e=e: e(i) - Z * .08); g.beam([0, ax[1] + .02, ax[2] - .05], ax - Z * .05, .06)
    g.beam([0, 0, ax[2] - .05], [0, ax[1] + .05, ax[2] - .05], .08); g.tower(ax[2] - .15, .5, height=1.6)
import numpy as np
ex('Machine Lateral Raise', 'sd fd.3 tp.4', [dict(u=(.20, -1, .05), el=(.1, 0, -1)), dict(u=(1, -.06, .10), el=(0, .1, -1))], 3.2, REP, {**SITTING, 'eb': 90, 'tw': 92}, root='fix', rig='grip', gear=lateral_machine, camera=(.8, .28, 1))
# lying on the side, on a bench
def side_bench(g):
    q = g.skin(('chest', 'pelvis')); y = q[:, 1].min() + .008; z = g.at('hips')[2]; g.box([-.18, y - .04, z], [1.30, .08, .32], PAD, .028); [(g.beam([x, .03, z], [x, y - .07, z], .06), g.box([x, .025, z], [.06, .05, .5])) for x in (-.62, .26)]; g.beam([-.62, .10, z], [.26, .10, z], .045)
SB = {**SIDELIE, 'floor': .44, 'hf': 34, 'kb': 58, 'ha': 0, 'nod': 0}; SBK = dict(root='rest', on=('pelvis', 'chest'), leg='fk', af='c', prop='dumbbell-small', held='R', rig='grip', gear=side_bench, camera=(.2, .3, 1))
ex('Lying Single Arm Lateral Raise', 'sd fd.3 tp.3', [dict(uR=(.02, -1, .10), elR=(.1, 0, -1), ebR=10, twR=88), dict(uR=(1, -.35, .12), elR=(0, -.2, -1), ebR=12, twR=92)], 3.2, REP, SB, **SBK)
ex('Dumbbell Lying Single Arm Rear Lateral Raise', 'rd ub.6 sd.4', [dict(uR=(-.22, -.10, 1), elR=(1, 0, .1), ebR=10, twR=10), dict(uR=(1, -.10, .10), elR=(0, -.2, -1), ebR=16, twR=10)], 3.2, REP, SB, **SBK)
def incline_side(g):
    a = np.radians(48); n = V(np.sin(a), np.cos(a), 0); t = V(-np.cos(a), np.sin(a), 0); q = g.skin(('chest',)); d = np.sort(q @ n)[8] + .008; m = (g.at('waist') + g.at('shoulderL')) / 2; c = n * d + t * (m @ t) + V(0, 0, m[2]); g.slab(c, n, (.32, .72, .08), x=Z); e = c - n * .11; g.beam(e - t * .3, e + t * .3, .06); z = m[2]; f = e + t * .22; g.beam([f[0], .03, z], f, .06); h = e - t * .28; g.beam([h[0], .03, z], h, .06); g.beam([h[0], .03, z], [f[0], .03, z], .06); [g.box([x, .025, z], [.06, .05, .55]) for x in (h[0], f[0])]
ex('Single Arm Incline Lateral Raise', 'sd fd.3 tp.3', [dict(uR=(.06, -1, .14), elR=(.1, 0, -1), ebR=10, twR=88), dict(uR=(1, -.10, .12), elR=(0, -.2, -1), ebR=12, twR=92)], 3.2, REP, {'pside': 48, 'hip': (0, .765, 0), 'uL': (.12, 1, .22), 'elL': (.2, .3, 1), 'ebL': 118, 'twL': 90, 'ha': 0, 'hfR': 10, 'hfL': -4, 'kb': 18, 'apR': 10}, root='fix', leg='fk', af='c', prop='dumbbell', held='R', rig='grip', gear=incline_side, camera=(.25, .24, 1))
# --- to the front
FA, FB = dict(u=(.10, -1, .16), el=(1, 0, -.4), eb=10, tw=92), dict(u=(.02, .02, 1), el=(1, -.25, 0), eb=9, tw=92)
def front(name, m='fd sd.4 ch.3', a=FA, b=FB, **kw): raise_(name, m, a, b, **kw)
front('Dumbbell Front Raise'); front('Barbell Front Raise', prop='bar-light', held=None, a={**FA, 'u': (-.02, -1, .22)}, b={**FB, 'u': (-.02, .02, 1)}); front('Kettlebell Front Raise', prop='goblet-kettlebell', held=None, arm='ik', keys=[dict(h=(-.135, -.60, .16)), dict(h=(-.135, -.02, .62))], base={**SW, 'th': (-1, 0, 0), 'el': (1, -.4, -.3)})
def steer(g):
    """A plate held at both sides of its rim, like a steering wheel."""
    def at(i): y = g.M[i][g.J.index('gripR')][:, :3] @ X; y = y if y[1] + y[2] > 0 else -y; y = unit(y * V(0, 1, 1)); return np.stack([X, y, np.cross(X, y)], 1), g.mid(i)
    g.carry('plate-front', at)
front('Plate Front Raise', prop=None, held=None, gear=steer, rig='grip', arm='ik', keys=[dict(h=(.025, -.52, .30)), dict(h=(.025, .04, .60))], base={**SW, 'th': (0, .85, .6), 'el': (1, -.5, -.3)}); ALL[-1]['spec']['keys'][1]['th'] = (0, 1, -.1)
raise_('Lateral Raise to Front Raise', 'sd fd.9 tp.4', keys=[LA, LB, dict(u=(.03, .0, 1), el=(.9, -.5, 0), eb=10, tw=94), LB], sec=4.6, times=[0, .27, .5, .73], flow=True)
front('Cable Front Raise', prop=None, a={**FA, 'u': (-.02, -1, .10)}, b={**FB, 'u': (-.02, .02, 1)}, gear=lambda g: (lambda p: (g.bar(), g.cable(p, lambda i: g.mid(i))))(g.tower(-.55, .16)))
def prone_incline(a=40):
    def g_(g):
        n = g.M[0][1][:, :3] @ V(0, 0, -1); c = g.pad(('chest',), n, (.28, .52, .08), centre=g.at('waist') + g.M[0][1][:, :3] @ Y * .27); t = g.M[0][1][:, :3] @ Y; e = c - n * .11; g.beam(e - t * .22, e + t * .22, .06); f = e + t * .16; h = e - t * .18; g.beam([0, .03, f[2]], f, .06); g.beam([0, .03, h[2] - .02], h, .06); g.beam([0, .03, h[2]], [0, .03, f[2]], .06); [g.box([0, .025, z], [.55, .05, .06]) for z in (f[2], h[2])]
    return g_
PRONEI = dict(lean=52, hip=(0, .70, -.32), fw=.115, fo=8, fz=-.62, fp=44, kn=(.12, 0, 1), nod=-6); PIK = dict(root='fix', af='c', gear=prone_incline(), camera=(1, .25, .5))
REAR = [dict(u=(.02, -.10, 1), el=(1, -.2, 0), eb=14, tw=6), dict(u=(1, -.04, .05), el=(0, -.2, -1), eb=18, tw=6)]
RM = 'rd ub.7 tp.4 sd.4'
ex('Dumbbell Incline Front Raise', 'fd sd.4 ub.3', [dict(u=(.04, -.75, .85), el=(1, 0, -.2), eb=10, tw=92), dict(u=(.03, .78, .62), el=(1, -.2, -.2), eb=8, tw=92)], 3.2, REP, PRONEI, prop='dumbbell', held='LR', **PIK)
ex('Dumbbell Laying Reverse Fly', RM, REAR, 3.2, REP, PRONEI, prop='dumbbell', held='LR', apart=True, **PIK)
ex('Dumbbell Rear Delt Fly', RM, REAR, 3.2, REP, {**SW, 'lean': 74, 'drop': .055}, prop='dumbbell', held='LR', apart=True, af='c', camera=(1, .25, .7)); ex('Dumbbell Seated Rear Delt Fly', RM, REAR, 3.2, REP, {**SEATB, 'lean': 66, 'bend': 6, 'fz': .30, 'fw': .055}, prop='dumbbell', held='LR', apart=True, af='c', root='fix', gear=bench_seat, camera=(1, .25, .7))
def cross(y):
    def g_(g):
        z = g.at('shoulderR')[2] + .42
        for s, k in ((-1, 'R'), (1, 'L')): p = g.side_tower(s * 1.12, y, z); g.cable(p, lambda i, k=k: g.grip(k, i)); g.move(2, .045, .045, RUBBER, lambda i, k=k: g.grip(k, i) - Y * .0225, lambda i, k=k: g.grip(k, i) + Y * .0225)
    return g_
ex('Cable Crossover Rear Delt Fly', RM, [dict(u=(-.42, .08, 1), el=(1, -.4, 0), eb=12, tw=20), dict(u=(1, -.02, -.05), el=(0, -.6, -1), eb=16, tw=40)], 3.4, REP, {**SW, 'lean': 4}, rig='grip', gear=cross(1.62), camera=(.5, .26, 1))
Y_, T_ = dict(u=(.42, .92, -.10), el=(1, .3, -.3), eb=8, tw=88), dict(u=(1, .04, -.12), el=(.0, -.3, -1), eb=8, tw=10)
DOWN = dict(u=(.04, .05, 1), el=(1, 0, -.1), eb=8, tw=60)
ex('Prone Y T Raises', 'tp rd.9 ub.8', [DOWN, Y_, DOWN, T_], 5.2, [(0, 0), (.04, 0), (.22, 1), (.28, 1), (.47, 0), (.53, 0), (.72, 3), (.78, 3), (.97, 0), (1, 0)], PRONEI, **PIK)
def press_prone(g): prone_incline()(g)
ex('Anti Gravity Press', 'fd rd.7 tp.7 ub.6', [dict(h=(.10, .02, .06), el=(.8, -.8, -.4)), dict(h=(.02, .62, .06), el=(1, .0, -.5))], 3.6, REP, {**PRONEI, 'th': (-1, 0, 0)}, prop='bar-empty', arm='ik', rig='overhead', **PIK)
# --- upright rows: the elbows lead
UA, UB = dict(u=(.03, -1, .14), el=(1, 0, -.15), eb=10, tw=92), dict(u=(.96, .10, .22), el=(.10, 1, -.05), eb=124, tw=92)
UM = 'sd tp.9 fd.5 bi.3'
raise_('Barbell Upright Row', UM, UA, UB, prop='bar-light', held=None); raise_('EZ Bar Upright Row', UM, UA, UB, prop='ez', held=None); raise_('Dumbbell Upright Row', UM, {**UA, 'u': (.08, -1, .14)}, {**UB, 'eb': 122}); raise_('Dumbbell Single Arm Upright Row', UM, R1({**UA, 'u': (.06, -1, .16)}), R1({**UB, 'eb': 118}), base=one_arm, held='L')
low_front = lambda at: (lambda g: at(g, g.tower(.62, .18, back=1)))
raise_('Cable Upright Row', UM, UA, UB, prop=None, gear=low_front(lambda g, p: (g.bar(), g.cable(p, lambda i: g.mid(i)))), camera=(1, .24, .5)); raise_('Cable Rope Upright Row', UM, {**UA, 'u': (-.10, -1, .16)}, {**UB, 'eb': 128}, prop=None, gear=low_front(lambda g, p: g.cable(p, g.rope(p, .10))), camera=(1, .24, .5))
ex('Cuban Press', 'fd sd.9 rd.6 tr.5 tp.5', [UA, dict(u=(1, .0, .12), el=(.05, 1, 0), eb=92, tw=92), dict(u=(1, .0, .12), el=(.05, -.05, -1), eb=92, tw=92), dict(u=(1, .06, .08), el=(.1, -1, .1), eb=92, tw=92), dict(u=(.10, 1, .02), el=(1, -.3, .2), eb=8, tw=92), dict(u=(1, .06, .08), el=(.1, -1, .1), eb=92, tw=92), dict(u=(1, .0, .12), el=(.05, -.05, -1), eb=92, tw=92), dict(u=(1, .0, .12), el=(.05, 1, 0), eb=92, tw=92)], 6.4, [0, .15, .25, .35, .48, .61, .71, .82], SW, prop='bar-light', rig='overhead', flow=True)
# --- shrugs
S0, S1 = dict(sh=(0, -.014, .004)), dict(sh=(-.006, .062, -.012)); SM = 'tp ub.4 fa.3'
def shrug(name, base, m=SM, **kw): ex(name, m, [S0, S1], 2.6, (.05, .40, .52, .92), {**SW, 'lean': 4, **base}, **{'rig': 'grip', 'camera': (.9, .22, 1), **kw})
shrug('Barbell Shrug', dict(gw=.155), prop='bar-heavy', arm='hang'); shrug('Dumbbell Shrug', HANG, prop='dumbbell', held='LR'); shrug('Kettlebell Shrug', HANG, prop='kettlebell', held='LR'); shrug('Trap Bar Shrug', dict(gw=.3175, th=(0, 0, 1), el=(.5, 0, -1), bz=.02), prop='trapbar', arm='hang', free=True, real=('gw',))
shrug('Smith Machine Standing Shrugs', dict(gw=.155), prop='bar-heavy', arm='hang', gear=smith, root='high'); shrug('Dumbbell Seated Shrug', {**SEATB, **HANG, 'u': (.22, -1, .02)}, prop='dumbbell', held='LR', root='fix', gear=bench_seat); shrug('Band Shrug', HANG, gear=under)
shrug('Barbell Behind The Back 30 Degree Shrug', dict(lean=28, drop=.02, u=(.12, -1, -.22), el=(.4, 0, -1), eb=6, tw=178), 'tp ub.7 rd.4', prop='bar', camera=(1, .22, .6)); shrug('Cable 30 Degree Shrug', dict(lean=26, drop=.02, u=(.22, -1, .18), el=(.4, 0, -1), eb=6, tw=92), 'tp ub.7 rd.4', gear=lambda g: [(lambda p, k: g.cable(p, g.d_handle(k, p)))(g.side_tower(s * .95, .16, .15), k) for s, k in SIDES_])
# --- rotations
RO = dict(u=(.14, -1, .02), eb=90, tw=92)
def band_between(g): g.stretch(lambda i: g.grip('L', i), lambda i: g.grip('R', i), .026); [g.handle(k, .045, BAND) for k in 'LR']
ex('Band External Rotation', 'rd ub.5', [dict(el=(.45, 0, -1)), dict(el=(-.85, 0, -.75))], 3.0, REP, {**SW, **RO}, rig='grip', gear=band_between)
ex('Cable External Rotation', 'rd ub.5', [dict(elL=(.92, 0, -.6)), dict(elL=(-.8, 0, -.7))], 3.0, REP, {**SW, **REST, 'uL': RO['u'], 'ebL': 90, 'twL': 92}, rig='grip', gear=lambda g: (lambda p: g.cable(p, g.d_handle('L', p)))(g.side_tower(.95, 1.06, .22)), camera=(.5, .26, 1))
def band_out(g): x = -1.15; p = V(x, 1.06 * g.S, .20); g.beam([x - .04, 0, .20], [x - .04, 1.5, .20], .07); g.box([x - .04, .02, .20], [.4, .04, .5]); g.stretch(p, lambda i: g.grip('L', i), .024); g.handle('L', .05, BAND)
ex('Band Internal Rotation Endurance Test', 'fd ch.5 la.4', [dict(elL=(-.7, 0, -.8)), dict(elL=(.88, 0, -.6))], 2.4, REP, {**SW, **REST, 'uL': RO['u'], 'ebL': 90, 'twL': 92}, rig='grip', gear=band_out, camera=(.5, .26, 1))
# --- around the head, landmine, holds
def ring(X, y, z, el): return dict(hL=(-(X - .045) - .185, y, z), hR=((X + .045) - .185, y, z), el=el)
TB, TS, TF = (0, -1, -.15), (0, .1, -1), (0, 1, -.25)      # the thumbs look up in front, back beside the head and down behind it
HALO = [{**ring(0, .06, .26, (.6, -1, .1)), 'th': TF}, {**ring(-.24, .20, .04, (.9, .1, .5)), 'th': TS}, {**ring(0, .22, -.16, (.8, .6, .6)), 'th': TB}, {**ring(.24, .20, .04, (.9, .1, .5)), 'th': TS}]
def turned(kind):
    """A weight that turns with the hands."""
    def g_(g):
        s = {k: np.sign(g.across(k, 0)[1]) for k in 'LR'}; ax = lambda i: unit(sum(g.across(k, i) * s[k] for k in 'LR')); m = lambda i, d: g.mid(i) + ax(i) * d
        if kind == 'dumbbell': g.rod(lambda i: m(i, -.12), lambda i: m(i, .12), .017, STEEL); [g.move(0, .135, .135, RUBBER, lambda i, a=a: m(i, a), lambda i, b=b: m(i, b)) for a, b in ((-.165, -.075), (.075, .165))]
        else: g.move(2, .19, .19, RUBBER, lambda i: m(i, .06), lambda i: m(i, .25)); [g.rod(lambda i, k=k: g.grip(k, i) - ax(i) * .05, lambda i, k=k: g.grip(k, i) + ax(i) * .07, .015, STEEL) for k in 'LR']; g.rod(lambda i: g.grip('L', i) - ax(i) * .05, lambda i: g.grip('R', i) - ax(i) * .05, .015, STEEL)
    return g_
for n, p in (('Dumbbell Halo', 'dumbbell'), ('Kettlebell Halo', 'kettlebell')): ex(n, 'fd sd.7 co.6 tr.4 ub.4', HALO, 3.8, [0, .25, .5, .75], {**SW, 'fw': .095}, gear=turned(p), arm='ik', rig='overhead', flow=True)
def landmine(pick='mid', z=1.45, L=None):
    def g_(g):
        P = V(0, .06, z); h = (lambda i: g.mid(i)) if pick == 'mid' else (lambda i: g.grip(pick, i)); D = max(np.linalg.norm(h(i) - P) for i in range(g.n)) + .06; d = lambda i: unit(h(i) - P); g.rod(lambda i: P, lambda i: P + d(i) * (D - .42), .014); g.rod(lambda i: P + d(i) * (D - .42), lambda i: P + d(i) * D, .025); g.move(0, .34, .34, RUBBER, lambda i: P + d(i) * (D - .40), lambda i: P + d(i) * (D - .35)); g.box([0, .015, z], [.5, .03, .5], DARK); g.tube([0, .02, z], [0, .09, z], .035, FRAME)
    return g_
LMS = {**SPLIT, 'lean': 12, 'fzR': .16, 'fzL': -.22}
ex('Landmine Press', 'fd ch.7 tr.7 co.4', [dict(h=(-.14, -.10, .20), el=(.6, -1, -.2)), dict(h=(-.14, .26, .52), el=(.9, -.6, .1))], 3.2, REP, {**LMS, 'fzR': 0, 'fzL': 0, 'fpL': 0, 'fw': .10, 'th': (.2, 1, .3)}, arm='ik', root='high', rig='grip', gear=landmine(), camera=(1, .22, .8))
ex('Single-Arm Landmine Press', 'fd ch.7 tr.7 co.5', [dict(hL=(.0, -.06, .17), elL=(.35, -1, -.2)), dict(hL=(-.08, .30, .50), elL=(.8, -.7, .1))], 3.2, REP, {**LMS, **REST, 'th': (.1, .8, -.6)}, armL='ik', root='high', rig='grip', gear=landmine('L'), camera=(1, .22, .8))
ex('Overhead Hold with Load', 'fd sd.8 tp.7 co.6 tr.5', [dict(bend=0), dict(bend=1.5, lean=1)], 4.0, HOLD, {**SW, 'bar': (.60, -.02), 'gw': .20, 'th': (-1, 0, 0), 'el': (1, -.4, .3)}, prop='bar', arm='bar', barf='front2', rig='overhead', load=.2)
ex('Smith Machine Single Arm Shoulder Press Seated Side On', 'fd sd.9 tr.7 co.3', [dict(hL=(.06, .10, .06), elL=(.7, -1, .3)), dict(hL=(.06, .60, .06), elL=(1, -.4, .3))], 3.2, REP, {**SEATB, 'uR': (.30, -1, .20), 'elR': (.4, 0, -1), 'ebR': 26, 'twR': 90, 'th': (0, 0, -1)}, armL='ik', root='fix', rig='overhead', gear=lambda g: (bench_seat(g), side_smith(g)), camera=(.6, .24, 1))
def side_smith(g): smith(g, 'L')
# --- mobility with a stick or a band
PASS = [dict(u=(.42, -1, .22), el=(1, 0, -.3)), dict(u=(.62, .30, 1), el=(1, -.3, 0)), dict(u=(.62, 1, -.02), el=(1, 0, -.1)), dict(u=(.75, .10, -1), el=(.6, .4, .2)), dict(u=(.50, -1, -.36), el=(.5, 0, -1))]
def passes(name, gear, tw=None): ks = [{**k, 'tw': t} for k, t in zip(PASS, (92, 92, 92, 96, 150))]; ex(name, 'fd.8 rd.7 ch.4 ub.4', ks, 5.0, [(0, 0), (.03, 0), (.16, 1), (.30, 2), (.42, 3), (.49, 4), (.53, 4), (.60, 3), (.72, 2), (.86, 1), (.98, 0), (1, 0)], {**SW, 'eb': 6}, rig='overhead', gear=gear)
passes('Broomstick Pass Throughs', lambda g: g.bar(.16, .012, WOOD)); passes('Band Shoulder Dislocates', lambda g: (g.stretch(lambda i: g.grip('L', i), lambda i: g.grip('R', i), .026), [g.handle(k, .05, BAND) for k in 'LR']))
circ = lambda a: dict(u=(1, .30 * np.sin(np.radians(a)), .30 * np.cos(np.radians(a)) + .05)); ex('Arm Circles Front / Back', 'sd fd.7 rd.7 tp.3', [circ(a) for a in range(0, 360, 45)], 2.6, None, {**SW, 'el': (.0, -.3, -1), 'eb': 5, 'tw': 90}, flow=True)
ex('Plate Pinch', 'fa tp.4', [dict(sh=(0, 0, 0)), dict(sh=(0, .004, 0))], 4.0, HOLD, {**SW, 'u': (.20, -1, .02), 'el': (.3, 0, -1), 'eb': 8, 'tw': 90}, prop='pinch-plate', held='LR')
