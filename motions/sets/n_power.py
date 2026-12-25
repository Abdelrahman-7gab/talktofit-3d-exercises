"""Olympic lifts, throws, jumps and whole-body work on the floor."""
from lib import *
import numpy as np
from sets.a_squat import UP_, SIDES_
from sets.i_raise import SW
from sets.h_press import KBO
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
IN = (-1, 0, 0); CAM = (1, .20, .62)
def quicken(steps, sec, parts, f=.42):
    """The explosive parts (from, to) of a lift in a fraction f of the time; all the rest keeps its pace."""
    at = lambda t: t - sum((min(t, b) - a) * (1 - f) for a, b in parts if t > a); end = at(1.); return [(at(t) / end, k) for t, k in steps], sec * end
def seq(name, m, steps, sec, base, quick=(), **kw):
    if kw.get('barf') == 'sh':      # the elbows need a moment to come round
        sec *= 1.2; full = []
        for (t, k), (t1, k1) in zip(steps, steps[1:] + [(1., steps[0][1])]):
            full.append((t, k)); a, b = k.get('el', (1, 0, -.3)), k1.get('el', (1, 0, -.3))
            if a[1] * b[1] < -.2 and abs(k['bar'][0] - k1['bar'][0]) > .1: full.append(((t + t1) / 2, {**{n: (k.get(n, d) + k1.get(n, d)) / 2 for n, d in (('drop', 0), ('lean', 0), ('fp', 0))}, 'bar': tuple((V(*k['bar']) + V(*k1['bar'])) / 2 + V(0, .025)), 'el': (.55, -.10, -1)}))
        steps = full
    if quick: steps, sec = quicken(steps, sec, quick)
    """steps: (time, key pose) through which the movement flows."""
    ex(name, m, [k for _, k in steps], sec, [t for t, _ in steps], base, flow=True, **{'camera': CAM, **kw})
# --- bar from the floor
OL = dict(arm='bar', barf='sh', shy=True, rig='grip', load=.4, fast=170, prop='bar'); CB = dict(fw=.090, fo=14, kn=(.3, 0, 1), th=IN, gw=.150, el=(1, 0, -.3))
FLOOR_ = dict(drop=.205, lean=54, bar=(-.66, -.02), nod=-12); KNEE = dict(drop=.085, lean=50, bar=(-.66, .0), nod=-8); HANGK = dict(drop=.045, lean=44, bar=(-.66, .02), nod=-8); POWER = dict(drop=.050, lean=10, bar=(-.62, .10)); TALL = dict(drop=.004, lean=0, bar=(-.66, .08))
EXT = dict(drop=-.024, lean=-6, fp=26, bar=(-.52, .13), el=(1, .2, -.3), sh=(0, .055, 0)); HIGH = dict(drop=-.004, lean=-2, fp=12, bar=(-.24, .19), el=(1, .75, -.1), sh=(0, .05, 0))
RACKB = (.018, .125); RE = (.35, -1, .75)
def catch(d, lean): return dict(drop=d, lean=lean, bar=RACKB, el=RE)
RACK = dict(drop=.004, lean=-1, bar=RACKB, el=RE); LOWR = dict(drop=.03, lean=6, bar=(-.30, .20), el=(1, .3, -.2)); OH = dict(bar=(.63, -.03), el=(1, -.4, .3), drop=.004, lean=1, sh=(0, .03, 0)); PRESSM = dict(drop=.004, lean=-3, bar=(.30, .10), el=(1, -.7, .4))
SPLT = dict(fzR=.30, fzL=-.36, fpL=34, foR=2, foL=-2, knL=(.05, -.2, 1), drop=.12, lean=0)
CM = 'g q.9 h.7 tp.8 ub.5 fd.5 ca.4 lb.6'
seq('Power Clean - no overhead press', CM, [(0, FLOOR_), (.14, KNEE), (.23, POWER), (.29, EXT), (.345, HIGH), (.42, catch(.075, 6)), (.54, RACK), (.62, RACK), (.72, LOWR), (.80, TALL), (.90, KNEE)], 5.2, CB, **OL, quick=[(0.23, 0.42)])
seq('Hang Power Clean', CM, [(0, TALL), (.16, HANGK), (.27, POWER), (.34, EXT), (.405, HIGH), (.49, catch(.075, 6)), (.62, RACK), (.74, RACK), (.86, LOWR)], 4.2, CB, **OL, quick=[(0.27, 0.49)])
seq('Hang Clean', CM, [(0, TALL), (.14, HANGK), (.235, POWER), (.295, EXT), (.35, HIGH), (.46, catch(.27, 16)), (.52, catch(.28, 16)), (.68, RACK), (.77, RACK), (.88, LOWR)], 4.8, CB, **OL, quick=[(0.235, 0.46)])
PCM = CM + ' tr.6 sd.4'
seq('Barbell Clean And Press', PCM, [(0, FLOOR_), (.11, KNEE), (.18, POWER), (.225, EXT), (.27, HIGH), (.33, catch(.075, 6)), (.42, RACK), (.51, PRESSM), (.60, OH), (.67, OH), (.755, RACK), (.785, RACK), (.86, LOWR), (.905, TALL), (.955, KNEE)], 6.8, CB, **OL, quick=[(0.18, 0.33)])
DIPJ = dict(drop=.055, lean=1, bar=RACKB, el=RE); DRIVE = dict(drop=-.020, fp=22, lean=-2, bar=(.26, .10), el=(1, -.7, .4)); JCATCH = {**OH, 'drop': .060, 'lean': 4}; SCATCH = {**OH, **SPLT}; REC = {**OH, 'fzR': .12, 'fzL': -.10, 'drop': .012, 'fpL': 8}
seq('Barbell Clean and Jerk', PCM, [(0, FLOOR_), (.09, KNEE), (.145, POWER), (.18, EXT), (.215, HIGH), (.28, catch(.25, 15)), (.38, RACK), (.43, RACK), (.48, DIPJ), (.525, DRIVE), (.575, SCATCH), (.62, SCATCH), (.69, REC), (.74, OH), (.80, RACK), (.825, RACK), (.885, LOWR), (.92, TALL), (.96, KNEE)], 8.6, CB, **OL, quick=[(0.145, 0.28), (0.48, 0.575)])
JM = 'fd sd.7 tr.8 q.7 g.6 ca.4 co.4'
seq('Push Jerk', JM, [(0, RACK), (.14, RACK), (.26, DIPJ), (.35, DRIVE), (.44, JCATCH), (.57, OH), (.70, OH), (.85, {**RACK, 'drop': .02})], 3.8, CB, **{**OL, 'shy': False}, quick=[(0.26, 0.44)]); seq('Split Jerk', JM, [(0, RACK), (.10, RACK), (.20, DIPJ), (.28, DRIVE), (.36, SCATCH), (.46, SCATCH), (.60, REC), (.70, OH), (.77, OH), (.89, {**RACK, 'drop': .02})], 4.6, CB, **{**OL, 'shy': False}, quick=[(0.2, 0.36)])
# snatch grip
SN = {**CB, 'gw': .285}; SF = dict(drop=.225, lean=60, bar=(-.60, -.02), nod=-14); SK = dict(drop=.10, lean=56, bar=(-.60, .0), nod=-10); SH_ = dict(drop=.050, lean=48, bar=(-.60, .02), nod=-8); SP = dict(drop=.050, lean=8, bar=(-.56, .10)); ST_ = dict(drop=.004, lean=0, bar=(-.60, .08))
SE = dict(drop=-.026, lean=-7, fp=27, bar=(-.46, .13), el=(1, .3, -.3), sh=(0, .055, 0)); SHI = dict(drop=-.004, lean=-3, fp=12, bar=(-.10, .20), el=(1, .8, -.1), sh=(0, .05, 0)); TURN = dict(drop=.03, lean=0, bar=(.26, .10), el=(1, .0, .3), sh=(0, .04, 0))
def soh(d=.004, lean=1, z=-.03): return dict(drop=d, lean=lean, bar=(.55, z), el=(1, -.2, .3), sh=(0, .035, 0))
SM_ = 'g q.8 h.7 tp.9 ub.7 sd.6 fd.4 ca.4 lb.6'; DOWNS = dict(drop=.02, lean=4, bar=(-.05, .24), el=(.75, -.1, -1))
seq('Barbell Snatch', SM_, [(0, SF), (.12, SK), (.20, SP), (.25, SE), (.295, SHI), (.345, {**TURN, 'drop': .14, 'lean': 10}), (.41, soh(.27, 20, -.12)), (.47, soh(.275, 20, -.12)), (.61, soh()), (.70, soh()), (.80, DOWNS), (.87, ST_), (.94, SK)], 6.0, SN, **OL, quick=[(0.2, 0.41)])
seq('Barbell Power Snatch', SM_, [(0, SF), (.13, SK), (.22, SP), (.275, SE), (.325, SHI), (.375, TURN), (.45, soh(.075, 7, -.06)), (.58, soh()), (.69, soh()), (.80, DOWNS), (.87, ST_), (.94, SK)], 5.4, SN, **OL, quick=[(0.22, 0.45)])
seq('Hang Snatch', SM_, [(0, ST_), (.13, SH_), (.22, SP), (.275, SE), (.325, SHI), (.38, {**TURN, 'drop': .14, 'lean': 10}), (.45, soh(.26, 19, -.12)), (.51, soh(.265, 19, -.12)), (.66, soh()), (.76, soh()), (.88, DOWNS)], 5.2, SN, **OL, quick=[(0.22, 0.45)])
seq('Barbell Muscle Snatch', SM_, [(0, SF), (.15, SK), (.26, SP), (.32, SE), (.38, SHI), (.45, {**TURN, 'drop': .004}), (.54, soh()), (.67, soh()), (.79, DOWNS), (.87, ST_), (.94, SK)], 5.4, SN, **OL, quick=[(0.26, 0.54)])
seq('Snatch Pull', 'g h.8 q.8 tp.9 lb.7 ub.6 ca.4', [(0, SF), (.20, SK), (.34, SP), (.42, SE), (.50, {**SE, 'bar': (-.50, .12)}), (.62, ST_), (.80, SK)], 3.8, SN, **OL, quick=[(0.34, 0.5)])
seq('Snatch-Grip High Pull', 'tp g.9 sd.7 ub.7 h.7 q.7 ca.4', [(0, SF), (.18, SK), (.31, SP), (.385, SE), (.46, {**SHI, 'bar': (-.06, .17)}), (.58, {**ST_, 'bar': (-.50, .12), 'el': (1, .2, -.3)}), (.68, ST_), (.83, SK)], 4.0, SN, **OL, quick=[(0.31, 0.46)])
# --- one dumbbell, two kettlebells
R1 = dict(uR=(.34, -1, .02), elR=(.4, 0, -1), ebR=16, twR=80)
def onearm(keys): return [(t, {(n + 'L' if n in ('h', 'el', 'th', 'sh') else n): v for n, v in k.items()}) for t, k in keys]
DS = dict(fw=.125, fo=18, kn=(.35, 0, 1), th=(-1, 0, .3), el=(.9, 0, -.5), **R1); OA = dict(armL='ik', rig='grip', prop='dumbbell', held='L', load=.15, root='bal', fast=True, camera=(-.75, .20, 1))
D0 = dict(drop=.20, lean=56, h=(-.13, -.62, .02), nod=-12, side=3); D1 = dict(drop=.05, lean=16, h=(-.08, -.60, .14)); D2 = dict(drop=-.020, lean=-4, fp=22, h=(-.02, -.34, .22), el=(1, .7, -.1), sh=(0, .05, 0)); D3 = dict(drop=.03, lean=2, h=(.03, .16, .24), el=(1, .1, .4), th=(-1, 0, .1)); D4 = dict(drop=.05, lean=3, h=(.0, .63, -.01), el=(1, -.4, .3), th=(-1, 0, -.2), sh=(0, .03, 0)); D5 = {**D4, 'drop': .004, 'lean': 0}
DR = dict(drop=.06, lean=4, h=(.06, .07, .205), el=(.5, -1, .4), th=(-.6, 0, -.8)); DRS = {**DR, 'drop': .004, 'lean': 0}
seq('Single Arm Dumbbell Snatch', 'g sd.8 tp.8 h.7 q.7 fd.6 co.4', onearm([(0, D0), (.18, D1), (.26, D2), (.335, D3), (.42, D4), (.54, D5), (.66, D5), (.77, {**DRS}), (.88, dict(drop=.06, lean=22, h=(-.04, -.56, .20)))]), 4.0, DS, **OA, quick=[(0.18, 0.42)])
seq('Dumbbell Single Arm Clean And Press', 'fd g.8 sd.7 q.7 tr.7 tp.6 h.6', onearm([(0, D0), (.14, D1), (.21, D2), (.29, DR), (.38, DRS), (.45, DRS), (.58, D5), (.67, D5), (.78, DRS), (.88, dict(drop=.06, lean=22, h=(-.02, -.56, .22)))]), 5.0, DS, **OA, quick=[(0.14, 0.29)])
KS = dict(fw=.125, fo=16, kn=(.3, 0, 1), th=(-.8, 0, .5), el=(.8, -.4, -.4)); KR = {'h': (.0, .03, .24), 'el': (.45, -1, .35), 'th': (-.7, .1, -.7)}
seq('Double Kettlebell Clean and Press', 'fd g.8 sd.7 tr.7 h.7 q.6 tp.5', [(0, dict(drop=.055, lean=58, h=(-.10, -.50, -.30), nod=-14)), (.12, dict(drop=.01, lean=8, h=(-.04, -.58, .20))), (.20, dict(drop=.0, lean=-2, h=(.0, -.28, .28), el=(.7, -.6, -.5))), (.28, dict(drop=.025, lean=0, **KR)), (.38, dict(drop=.004, **KR)), (.45, dict(drop=.004, **KR)), (.58, dict(drop=.004, h=(.0, .63, .0), el=(1, -.4, .3), th=(-.9, 0, -.45), sh=(-.004, .03, 0))), (.67, dict(drop=.004, h=(.0, .63, .0), el=(1, -.4, .3), th=(-.9, 0, -.45), sh=(-.004, .03, 0))), (.79, dict(drop=.01, **KR)), (.90, dict(drop=.02, lean=14, h=(-.04, -.56, .22)))], 4.6, KS, arm='ik', root='bal', prop='kettlebell-rack', held='LR', load=.25, fast=True, quick=[(0.12, 0.28)])
# --- floor and standing: hands stay at hw while fl is 1
def sq(z=.30, x=.19): return dict(hip=(0, .475, -.28), lean=86, fp=40, fz=0, fl=1, hw=(x, 0, z), nod=-14, kn=(.4, .2, 1))
AIR = dict(hip=(0, .485, -.20), lean=87, fp=52, fz=-.56, fy=.10, fl=1); PL = dict(hip=(0, .405, -.195), lean=78, fp=62, fz=-1.052, fl=1, nod=-10, kn=(.05, -.3, 1)); LOWP = dict(hip=(0, .235, -.155), lean=91, fp=64, fz=-1.052, fl=1, nod=-14, kn=(.05, -.3, 1), el=(.75, .1, -.75))
UPJ = dict(hip=(0, 1.215, -.015), fy=.19, fp=36, h=(.06, .58, .14), el=(1, -.2, .3), th=(-1, .1, 0)); STAND = dict(hip=(0, .950, -.015), lean=2, h=(.06, -.56, .12)); TAKE = dict(hip=(0, .74, -.14), lean=30, h=(.12, -.40, .22), th=(-.6, .3, .8)); LAND = dict(hip=(0, .82, -.10), lean=22, h=(.12, -.10, .42))
BU = dict(fw=.075, fo=8, kn=(.2, 0, 1), th=(0, .2, 1), el=(.6, -.2, -.9), hw=(.19, 0, .30)); BK = dict(root='fix', arm='mix', palm=True, rig='palm-flat', fast=True, camera=(1, .20, .55))
BM = 'q ch.8 fd.7 co.7 tr.6 g.7 ca.4'
seq('Burpee', BM, [(0, STAND), (.13, sq()), (.215, AIR), (.29, PL), (.39, LOWP), (.50, PL), (.575, AIR), (.65, sq()), (.745, TAKE), (.80, {**UPJ, 'hip': (0, 1.045, -.02), 'fy': .02, 'fp': 32, 'lean': 4, 'h': (.05, .20, .40)}), (.85, UPJ), (.93, {**LAND, 'th': (-.6, .3, .8)})], 4.4, BU, **BK)
seq('Squat Thrusts', 'q co.8 fd.6 g.6 ca.4', [(0, STAND), (.20, sq()), (.32, AIR), (.43, PL), (.53, PL), (.64, AIR), (.76, sq())], 2.8, BU, **BK)
# with dumbbells
GP = dict(root='fix', arm='mix', rig='grip', prop='dumbbell', held='LR', fast=True, camera=(1, .20, .55)); GB = {**BU, 'th': (0, 0, 1), 'hw': (.19, .062, .30)}
gsq = {**sq(), 'hw': (.19, .062, .30), 'hip': (0, .485, -.27), 'lean': 82}; gpl = {**PL, 'hip': (0, .44, -.195), 'lean': 75}; glo = {**LOWP, 'hip': (0, .25, -.165), 'lean': 89}
BACKS = dict(hip=(0, .84, -.20), lean=62, h=(.075, -.46, -.34), nod=-12); FRONTS = dict(hip=(0, .945, .0), lean=2, h=(.02, -.20, .50), th=(-.4, 1, .1), el=(1, -.6, -.1)); OVERH = dict(hip=(0, .950, -.01), lean=0, h=(.0, .62, .02), th=(-.5, 0, -1), el=(1, -.4, .4), sh=(0, .03, 0)); DOWNH = dict(hip=(0, .94, -.02), lean=2, h=(.05, .05, .20), el=(.4, -1, .3), th=(-.3, .2, -1)); OPENH = dict(h=(.05, -.27, .42), el=(.6, -1, -.2), th=(-.2, 1, .1))
seq('Devil Press', 'fd g.9 ch.7 h.7 tr.6 q.6 co.6', [(0, gsq), (.09, {**AIR, 'hw': (.19, .062, .30)}), (.16, gpl), (.25, glo), (.35, gpl), (.42, {**AIR, 'hw': (.19, .062, .30)}), (.49, gsq), (.58, BACKS), (.655, FRONTS), (.73, OVERH), (.80, OVERH), (.86, DOWNH), (.905, dict(hip=(0, .90, -.06), lean=12, **OPENH)), (.95, dict(hip=(0, .72, -.18), lean=44, h=(.06, -.56, .18)))], 5.6, GB, **GP)
rowk = lambda s: {**gpl, f'fl{s}': 1, f'hw{s}': (.22, .47, .02), f'el{s}': (.3, .5, -1), 'twist': -6 if s == 'L' else 6, 'fw': .11}
RK_ = dict(h=(.07, .05, .205), el=(.35, -1, .5), th=(-.3, .2, -1))
seq('Man Maker', 'fd ub.9 ch.8 q.8 tr.7 la.7 co.7 g.6', [(0, gsq), (.07, {**AIR, 'hw': (.19, .062, .30)}), (.13, {**gpl, 'fw': .11}), (.20, {**glo, 'fw': .11}), (.27, {**gpl, 'fw': .11}), (.35, rowk('L')), (.42, {**gpl, 'fw': .11}), (.50, rowk('R')), (.57, {**gpl, 'fw': .11}), (.63, {**AIR, 'hw': (.19, .062, .30)}), (.68, gsq), (.725, dict(hip=(0, .52, -.20), lean=46, **OPENH)), (.77, dict(hip=(0, .56, -.18), lean=20, **RK_)), (.83, dict(hip=(0, .95, -.01), lean=0, **RK_)), (.87, OVERH), (.915, dict(hip=(0, .93, -.02), lean=2, **RK_)), (.945, dict(hip=(0, .86, -.10), lean=18, **OPENH)), (.975, dict(hip=(0, .66, -.20), lean=54, h=(.06, -.56, .18)))], 8.6, GB, **GP)
# --- get-up and windmill
def getup(name, prop):
    T = dict(hL=(.02, .64, .0), thL=(-1, 0, 0) if prop == 'dumbbell' else (-.8, 0, -.5), elL=(1, 0, .3))
    lie = dict(hip=(0, .135, 0), lean=-87, fzL=.46, fzR=.92, fpR=-68, fwR=.12, knL=(.15, 1, .2), knR=(.1, 1, 0), hwR=(.60, .045, -.42), flR=1, nod=6)
    elb = {**lie, 'lean': -46, 'pside': -16, 'twist': 20, 'bend': 12, 'hwR': (.50, .045, -.22), 'elR': (.3, -1, -.6), 'nod': -6, 'look': 10}
    hnd = {**lie, 'lean': -30, 'pside': -14, 'twist': 14, 'bend': 6, 'hwR': (.49, .045, -.20), 'elR': (.6, .2, -.8), 'nod': -10}
    brg = {**hnd, 'hip': (0, .33, .02), 'lean': -30, 'pside': -31, 'bend': 0, 'fpR': -45, 'fzR': .84}
    mid = {**hnd, 'hip': (.05, .46, -.10), 'lean': -4, 'pside': -56, 'twist': 4, 'bend': 0, 'fzR': .02, 'fyR': .09, 'fpR': 30, 'fwR': .15, 'knR': (.5, .2, 1), 'nod': 0}
    kn3 = {**hnd, 'hip': (.04, .49, -.12), 'lean': 4, 'pside': -56, 'twist': 0, 'bend': 0, 'fzR': -.49, 'fyR': .0, 'fpR': 74, 'fwR': .10, 'knR': (.15, -.6, 1), 'nod': 0}
    tall = dict(hip=(0, .525, -.02), lean=2, fzL=.46, fzR=-.49, fpR=74, fwR=.07, knR=(.1, -.6, 1), knL=(.15, .3, 1), hR=(.14, -.60, .02), elR=(.4, 0, -1), thR=(0, 0, 1), flR=0)
    rise = dict(hip=(0, .74, .20), lean=16, fzL=.46, fzR=-.24, fpR=56, fwR=.07, hR=(.14, -.60, .04), elR=(.4, 0, -1), thR=(0, 0, 1)); st = dict(hip=(0, .932, .44), lean=1, fzL=.46, fzR=.46, hR=(.14, -.60, .02), elR=(.4, 0, -1), thR=(0, 0, 1))
    up = [lie, elb, hnd, brg, mid, kn3, tall, rise]; ks = up + [st, {**st, 'hip': (0, .933, .44)}] + up[:0:-1]; n = len(ks); seq(name, 'sd co.9 g.8 q.7 fd.7 ob.7 tr.4', [(j / n, {**T, 'thR': (-1, 0, 0), **k}) for j, k in enumerate(ks)], 14.0, dict(fw=.10, fo=8, kn=(.15, 0, 1)), root='fix', arm='mix', palm=False, rig='grip', prop=prop, held='L', fast=True, camera=(1, .24, .75), gear=lambda g: g.mat(-1.1, 1.1, .9))
getup('Dumbbell Turkish Get-Up', 'dumbbell'); getup('Kettlebell Turkish Get-Up', 'kettlebell-rack')
for n, p, t in (('Dumbbell Windmill', 'dumbbell', 92), ('Kettlebell Windmill', 'kettlebell-rack', 60)):
    ex(n, 'ob g.7 h.7 sd.6 co.7', [dict(uR=(.30, -1, .05), ebR=12), dict(pside=-64, lean=26, twist=8, hip=(-.02, 0, 0), drop=.028, uR=(.0, -1, .06), ebR=6, look=20, nod=-8)], 5.2, REP, dict(fw=.17, foL=2, foR=36, knR=(.6, 0, 1), knL=(.1, 0, 1), uL=(.02, 1, .0), elL=(1, -.1, .2), ebL=5, twL=t, elR=(.4, 0, -1), twR=90, th=IN), prop=p, held='L', root='balx', rig='grip', load=.1, camera=(.35, .20, 1))
# --- throws: the ball leaves the hands
def thrown(free, target, r=.17, color=0x3F5870, wall=None):
    """free: (leaves, returns) as shares of the loop. target(g): where it turns round."""
    def g_(g):
        n = g.n - 1; a, b = free; A, B = g.mid(int(a * n)), g.mid(int(b * n)); T = target(g); h = 9.81 * .5
        def at(i):
            t = i / n
            if not a < t < b: return g.mid(i)
            s = (t - a) / (b - a); p, q, u = (A, T, s * 2) if s < .5 else (B, T, (1 - s) * 2); e = 1 - (1 - u) ** 2; return V(p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * e, p[2] + (q[2] - p[2]) * u)
        g.move(2, 2 * r, 2 * r, color, lambda i: at(i) - V(0, r, 0), lambda i: at(i) + V(0, r, 0))
        if wall: z = T[2] + r + .02; g.box([0, wall / 2, z + .03], [1.5, wall, .05], 0xDDE2E6)
    return g_
BH = dict(th=(-.35, 1, 0), el=(.7, -1, .1)); 
seq('Wall Ball', 'q g.9 fd.8 sd.4 tr.5 co.4', [(0, dict(drop=.265, lean=18, h=(-.055, -.10, .36))), (.16, dict(drop=.05, lean=4, h=(-.055, -.02, .35))), (.25, dict(drop=-.012, lean=-2, fp=14, h=(-.055, .40, .26))), (.33, dict(drop=.004, h=(-.02, .38, .26))), (.62, dict(drop=.004, h=(-.02, .38, .26))), (.70, dict(drop=.01, lean=2, h=(-.055, .34, .30))), (.82, dict(drop=.10, lean=10, h=(-.055, -.06, .36)))], 2.8, dict(fw=.105, fo=18, kn=(.4, 0, 1), **BH), arm='ik', far=.90, root='bal', fast=True, gear=thrown((.27, .68), lambda g: V(0, 2.75, .72), wall=3.0), camera=(1, .12, .75))
seq('Medicine Ball Throw', 'ch tr.7 fd.7 co.5 la.4', [(0, dict(h=(-.055, -.10, .37), drop=.03, lean=-2)), (.12, dict(h=(-.055, -.10, .36), drop=.045, lean=-4)), (.24, dict(h=(-.06, -.02, .60), drop=.03, lean=12)), (.34, dict(h=(-.03, .0, .58), drop=.03, lean=10)), (.62, dict(h=(-.05, .0, .56), drop=.03, lean=6)), (.80, dict(h=(-.055, -.10, .37), drop=.035, lean=0))], 2.4, {'fw': .062, 'fo': 8, 'fzR': .20, 'fzL': -.22, 'fpL': 24, 'kn': (.12, 0, 1), **BH}, arm='ik', root='high', fast=True, gear=thrown((.25, .66), lambda g: V(0, 1.52, 2.0), wall=2.2), camera=(1, .18, .5))
# --- jumps
JB = dict(fw=.080, fo=9, kn=(.2, 0, 1), el=(.35, 0, -1), eb=24, tw=86); LO_ = dict(drop=.155, lean=36, u=(.24, -.80, -.62), nod=-8); MID_ = dict(drop=-.016, lean=7, fp=28, u=(.20, -1, .30)); 
def fly(h, **m): return {'drop': -h / 1.82 - .060, 'fy': h, 'fp': 34, 'lean': 0, 'u': (.22, .45, 1), 'eb': 18, **m}
LN = dict(drop=.115, lean=26, u=(.22, -.7, .72)); SD = dict(drop=.006, lean=1, u=(.20, -1, .05)); JM_ = 'q g.9 ca.8 h.5 co.3'; JK = dict(root='bal', fast=True)
def jump(name, steps, sec, m=JM_, base={}, **kw): seq(name, m, steps, sec, {**JB, **base}, **{**JK, **kw})
SIMPLE = lambda air: [(0, SD), (.10, SD), (.32, LO_), (.43, MID_), (.56, air), (.68, {**LN, 'drop': .05, 'lean': 12, 'fp': 10}), (.77, LN), (.93, SD)]
jump('Vertical Jump', SIMPLE(fly(.34, u=(.24, .9, .9), eb=20)), 2.9); jump('Jump Squats', [(0, dict(drop=.24, lean=30, u=(.24, -.55, .80), eb=70)), (.26, MID_), (.42, fly(.24, u=(.26, -1, -.25))), (.58, {**LN, 'drop': .05, 'lean': 10, 'fp': 12})], 1.9)
HOLDE = dict(u=(.40, -1, .35), eb=92, tw=90)
jump('Pogo Hops', [(0, dict(drop=.022, lean=2, fp=6)), (.5, fly(.11, fp=36, u=HOLDE['u'], eb=92))], .62, 'ca q.4', {**HOLDE}, load=0); 
jump('Tuck Jump', [(0, SD), (.10, SD), (.30, LO_), (.41, MID_), (.54, dict(drop=-.40 / 1.82, fy=.88, fz=.24, fp=14, kn=(.15, .5, 1), lean=14, bend=8, u=(.15, -.35, 1), eb=60)), (.67, {**LN, 'drop': .04, 'lean': 10, 'fp': 12}), (.77, LN), (.93, SD)], 2.3, JM_ + ' hf.6')
jump('Snap Down Landing', [(0, dict(drop=-.050, fp=30, lean=-1, u=(.16, 1, .10), eb=6)), (.30, dict(drop=-.050, fp=30, lean=-1, u=(.16, 1, .10), eb=6)), (.38, dict(drop=.05, fp=6, lean=14, u=(.20, .0, 1), eb=20)), (.45, dict(drop=.145, lean=36, u=(.24, -.95, -.10), eb=20)), (.49, dict(drop=.150, lean=37, u=(.24, -.95, -.20), eb=20)), (.68, dict(drop=.150, lean=37, u=(.24, -.95, -.20), eb=20)), (.84, dict(drop=.03, lean=10, u=(.20, -.2, 1), eb=20))], 3.6)
jj = lambda t: None
jump('Jumping Jack', [(0, dict(fw=.045, u=(.16, -1, .05), drop=.012, fp=4)), (.25, dict(fw=.12, u=(1, -.05, .10), drop=-.064, fy=.06, fp=26)), (.5, dict(fw=.185, u=(.24, 1, .05), drop=.028, fp=8)), (.75, dict(fw=.12, u=(1, -.05, .10), drop=-.064, fy=.06, fp=26))], 1.2, 'ca sd.8 ab.6 q.6 ad.5', dict(eb=10, tw=90, el=(.2, -.2, -1)), camera=(.4, .16, 1))
def rope(g):
    n = g.n - 1; N = 12; hs = lambda i: (g.grip('L', i), g.grip('R', i)); 
    def pt(i, j):
        a, b = hs(i); th = 2 * np.pi * i / n; s = np.sin(np.pi * j / N) ** .55; m = a + (b - a) * j / N + (b - a) / np.linalg.norm(b - a) * -.13 * np.sin(2 * np.pi * j / N); R = .5 * (a[1] + b[1]) - .012; return m + V(0, -np.cos(th) * (R if np.cos(th) > 0 else R * 1.03), np.sin(th) * R * 1.0) * s
    for j in range(N): g.move(0, .009, .009, 0x2B2F36, lambda i, j=j: pt(i, j), lambda i, j=j: pt(i, j + 1))
    for k in 'LR': g.handle(k, .075, 0xC2553F, .014)
jump('Jump Rope', [(0, fly(.085, fp=34, u=(.42, -1, .12), eb=66)), (.5, dict(drop=.016, lean=1, fp=7))], .56, 'ca q.5 fa.5 co.3', dict(u=(.42, -1, .12), el=(.2, 0, -1), eb=66, tw=20, fw=.045), rig='grip', gear=rope, camera=(.75, .16, 1))
# along the floor and back
def box_(h, z0, d=.62): return lambda g: g.box([0, h * g.S / 2, z0], [.75, h * g.S, d], WOOD, .015)
BX = .50; top = lambda **m: {'fy': BX, 'fz': .60, 'hip': (0, 0, .60), **m}
jump('Box Jump', [(0, SD), (.07, SD), (.21, LO_), (.285, {**MID_, 'hip': (0, 0, .08)}), (.355, dict(drop=-.40 / 1.82, fy=.66, fz=.34, fp=18, lean=16, u=(.18, .1, 1), eb=30, hip=(0, 0, .34), kn=(.15, .4, 1))), (.43, top(drop=.13 - BX / 1.82, lean=30, u=(.2, -.5, 1), eb=30)), (.56, top(drop=.006 - BX / 1.82, u=(.2, -1, .05))), (.66, top(drop=.006 - BX / 1.82, u=(.2, -1, .05))), (.745, {'fzL': .28, 'fyL': BX * .95, 'fpL': 10, 'fzR': .60, 'fyR': BX, 'hip': (0, 0, .46), 'drop': .02 - BX / 1.82, 'lean': 6, 'u': (.28, -1, .1)}), (.83, {'fzL': .0, 'fyL': 0, 'fpL': 10, 'fzR': .56, 'fyR': BX, 'fpR': 22, 'hip': (0, 0, .08), 'drop': .03, 'lean': 10, 'u': (.28, -1, .1)}), (.92, {'fzR': .14, 'fyR': .16, 'fpR': 24, 'hip': (0, 0, .01), 'drop': .01, 'u': (.22, -1, .05)})], 4.4, root='high', gear=box_(BX, .66), camera=(1, .16, .55))
def travel(name, d, airs, sec, m=JM_, steps=2, **kw):
    A, B = -d / 2, d / 2; z = lambda q, **k: {'fz': q, 'hip': (0, 0, q), **k}
    s = [(0, z(A, **SD)), (.12, {**z(A, **LO_), 'hip': (0, 0, A - .05)}), (.19, {**z(A, **MID_), 'hip': (0, 0, A + .16), 'lean': 22}), (.265, {**fly(.24), 'fz': 0, 'hip': (0, 0, -.02), 'lean': 10}), (.335, {**z(B, **LN), 'fz': B, 'hip': (0, 0, B - .20), 'drop': .09, 'lean': 24, 'fp': -8}), (.39, {**z(B, **LN), 'drop': .16, 'lean': 34, 'hip': (0, 0, B - .05)}), (.50, z(B, **SD))]
    q = [B, B - d / 3, B - 2 * d / 3, A]; t = .54
    for j in range(3):      # walks back
        k = 'LR'[j % 2]; o = 'RL'[j % 2]; s.append((t + .07, {f'fz{k}': (q[j] + q[j + 1]) / 2, f'fy{k}': .07, f'fp{k}': 22, f'fz{o}': q[j], 'hip': (0, 0, q[j] - .03), 'drop': .012, 'u': (.2, -1, .05), 'lean': 2})); s.append((t + .145, {f'fz{k}': q[j + 1], f'fz{o}': q[j], f'fp{o}': -2, 'hip': (0, 0, (q[j] + q[j + 1]) / 2), 'drop': .014, 'u': (.2, -1, .05), 'lean': 2})); t += .145
    jump(name, s, sec, m, root='high', **kw)
travel('Broad Jump', 1.35, None, 4.6)
# on one leg
FREE = dict(hfL=8, kbL=70, apL=14); ONEB = dict(legL='fk', lf='w', stand='R'); OB = dict(fwR=.030, foR=4, knR=(.08, 0, 1))
jump('Single Leg Hop', [(0, dict(drop=.055, lean=14, fpR=2, hfL=6, kbL=76, u=(.25, -1, -.2))), (.5, dict(drop=-.128, fyR=.14, fpR=34, lean=5, hfL=34, kbL=84, u=(.25, -1, .5)))], .95, 'ca q.8 g.7 ab.5', {**OB, 'eb': 78, 'apL': 14}, root='bal', **ONEB)
def sidehop(k): return k
jump('Timed Side Hop Test', [(0, dict(hip=(-.14, 0, 0), fwR=-.075, drop=.045, fpR=3, pside=-3)), (.25, dict(hip=(0, 0, 0), fwR=.0, fyR=.13, drop=-.10, fpR=28)), (.5, dict(hip=(.14, 0, 0), fwR=.075, drop=.045, fpR=3, pside=3)), (.75, dict(hip=(0, 0, 0), fwR=.0, fyR=.13, drop=-.10, fpR=28))], 1.3, 'ca ab.7 q.7 g.6', dict(hfL=10, kbL=78, apL=14, foR=2, knR=(.05, 0, 1), lean=8, u=(.5, -1, .1), eb=60), root='high', legL='fk', lf='w', stand='R', gear=lambda g: [g.box([s * .075, .004, .05], [.03, .008, .9], 0xD9A441, .003) for s in (-1, 1)], camera=(.35, .2, 1))
sk = lambda: [dict(hip=(.30, 0, -.03), fwR=.175, drop=.125, lean=34, twist=10, hfL=-24, kbL=62, haL=-14, hrL=0, uL=(.1, -.55, .85), uR=(.3, -.8, -.6), side=4), dict(hip=(.17, 0, 0), fwR=.12, fyR=.03, fpR=30, drop=-.01, lean=18, hfL=4, kbL=30, haL=20, uL=(.4, -1, .2), uR=(.4, -1, .2))]
def skater(k):      # both legs by hand: the outer one carries, the other swings behind
    a = dict(hip=(.30, 0, -.02), fwR=.150, fzR=.0, drop=.110, lean=34, fwL=-.085, fzL=-.42, fyL=.10, fpL=46, knL=(-.1, -.3, 1), uL=(-.05, -.60, .80), uR=(.35, -.8, -.6), twist=8, pside=2, elL=(.8, -.2, -.6))
    b = dict(hip=(.0, 0, 0), fwR=.12, fyR=.12, fpR=36, fzR=-.10, fwL=.13, fyL=.14, fpL=16, fzL=.02, drop=-.055, lean=18, uL=(.45, -1, .1), uR=(.45, -1, .1)); return [(0, a), (.25, b), (.5, mirror(a)), (.75, mirror(b))]
jump('Skater Bound', skater(0), 2.0, 'g ab.9 q.8 ad.6 ca.6 h.4', dict(eb=52, fo=5, kn=(.1, 0, 1)), root='high', camera=(.35, .2, 1))
def two_one(g): box_(.30, -.42, .40)(g)
jump('2-to-1 Landing', [(0, dict(fy=.30, fz=-.42, hip=(0, 0, -.42), drop=.006 - .30 / 1.82, u=(.2, -1, .05))), (.14, dict(fy=.30, fz=-.42, hip=(0, 0, -.40), drop=.05 - .30 / 1.82, lean=22, u=(.24, -.9, -.4))), (.225, dict(fyL=.36, fyR=.34, fz=-.12, hip=(0, 0, -.10), drop=-.36 / 1.82, fp=22, lean=8, u=(.24, -.4, .9))), (.31, dict(fyR=.0, fzR=.16, fyL=.20, fzL=.0, fpL=40, fwR=.028, hip=(.02, 0, .10), drop=.055, lean=20, u=(.5, -.8, .5))), (.38, dict(fyR=.0, fzR=.16, fyL=.24, fzL=-.10, fpL=52, fwR=.028, hip=(.02, 0, .15), drop=.115, lean=32, u=(.6, -.8, .4))), (.58, dict(fyR=.0, fzR=.16, fyL=.24, fzL=-.10, fpL=52, fwR=.028, hip=(.02, 0, .15), drop=.105, lean=30, u=(.6, -.8, .4))), (.68, dict(fz=.16, hip=(0, 0, .15), drop=.01, u=(.2, -1, .05))), (.77, dict(fzR=.16, fzL=-.14, fyL=.20, fpL=24, hip=(0, 0, .06), drop=.014, lean=4)), (.84, dict(fzR=.12, fpR=16, fzL=-.42, fyL=.30, hip=(0, 0, -.18), drop=.04 - .15 / 1.82, lean=14)), (.92, dict(fzR=-.30, fyR=.40, fpR=20, fzL=-.42, fyL=.30, hip=(0, 0, -.38), drop=.02 - .30 / 1.82, lean=6))], 4.6, JM_ + ' ab.5', dict(u=(.2, -1, .05)), root='high', gear=two_one, camera=(1, .2, .6))
