"""Hinges, bridges and back extensions."""
from lib import *
from flow import cup_arm
from sets.a_squat import smith, UP_, SIDES_
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
(MUSCLE := 'g h.9 lb.75 q.6 ub.45 tp.4 fa.4')
FT = dict(fw=.078, fo=8, gw=.150)
TOP = dict(drop=.004, lean=0)
def pull(name, m, lean=62, y=.225, base={}, top=TOP, sec=4.2, prop='bar-heavy', **kw):
    ex(name, m, [dict(drop=.21, lean=lean, nod=-6), top], sec, (.05, .44, .52, .93), {**FT, **base}, prop=prop, arm='hang', load=kw.pop('load', .7), fit={0: ('hands', y)}, camera=(1, .22, .85), **kw)
pull('Barbell Deadlift', MUSCLE); pull('Barbell Rack Pull', 'lb g.9 h.7 tp.6 ub.5 fa.5', 48, .50, gear=lambda g: [g.box([s * .52, .215, g.bars[0][2]], [.10, .43, .30], WOOD) for s in (-1, 1)])
pull('Snatch-Grip Deadlift', 'g h.9 ub.8 lb.75 tp.6 q.5', 66, .225, dict(gw=.245))
def stand_on(h): return lambda g: g.box([0, h * g.S / 2, g.at('ankleR')[2] + .05], [.62, h * g.S, .40], RUBBER, .01)
pull('Deficit Deadlift', MUSCLE, 66, .225, dict(fy=.07), dict(drop=.004 - .07 / 1.82, lean=0), gear=stand_on(.07))
SUMO = dict(fw=.235, fo=40, kn=(.95, 0, 1), gw=.095)
pull('Sumo Deadlift', 'g ad.9 q.8 h.6 lb.55 fa.4', 40, .225, SUMO)
def rdl(name, m, lean=66, drop=.055, base={}, top=TOP, sec=4.0, prop='bar-heavy', low={}, times=LOWER, **kw):
    ex(name, m, [top, dict(drop=drop, lean=lean, **low)], sec, times, {**FT, **base}, prop=prop, **{'arm': 'hang', 'load': .6, 'camera': (1, .22, .75), **kw})
HM = 'h g.9 lb.65 ad.4 fa.35 ub.3'
AT_LEGS = dict(bz=-.30)      # the lats keep the bar at the legs, it does not hang straight down from the shoulders
rdl('Barbell Romanian Deadlift', HM, low=AT_LEGS); rdl('Barbell Stiff Leg Deadlifts', HM, 82, .016, low=AT_LEGS); rdl('Hip Hinge Speed Romanian Deadlift', HM, 52, .05, sec=2.4, prop='bar-light', times=(.04, .56, .59, .90), load=.3)
rdl('Deficit Barbell Romanian Deadlift', HM, 78, .055 - .1 / 1.82, dict(fy=.10), dict(drop=.004 - .1 / 1.82, lean=0), low=AT_LEGS, gear=stand_on(.10))
rdl('Smith Machine Sumo Romanian Deadlift', 'g h.8 ad.8 lb.5', 58, .06, SUMO, gear=smith)
D = dict(u=(.10, -1, .05), el=(.4, 0, -1), eb=5, tw=168); DEND = dict(u=(-.02, -1, .10))
NEAR = lambda z: dict(u=(.10, -1, -z))      # the lats keep the weights at the legs, they do not hang straight down from the shoulders
def dumb(name, m, *a, prop='dumbbell', base={}, top={}, low={}, **kw): rdl(name, m, *a, prop=prop, held='LR', base={**D, **base}, arm='fk', load=.3, top={**TOP, 'u': (.10, -1, .30), **top}, low=low, **kw)
dumb('Dumbbell Stiff Leg Deadlift', HM, 80, .014, low=NEAR(.29)); dumb('Deficit Dumbbell Romanian Deadlift', HM, 80, .055 - .1 / 1.82, base=dict(fy=.10), top=dict(drop=.004 - .1 / 1.82), low=NEAR(.13), gear=stand_on(.10))
dumb('Kettlebell Romanian Deadlift', HM, 66, .055, prop='kettlebell', base=dict(eb=5), top=dict(u=(.14, -1, .36)), low=dict(u=(.16, -1, -.13)))
ex('Dumbbell Deadlift', MUSCLE, [dict(drop=.155, lean=60, nod=-6), TOP], 4.0, REP, {**FT, 'u': (.12, -1, .06), 'el': (.4, 0, -1), 'eb': 5, 'tw': 95}, prop='dumbbell', held='LR', load=.35)
ex('Bodyweight Deadlift', HM, [{**TOP, **LOOSE}, dict(drop=.06, lean=66, u=(.10, -1, .1), eb=8, tw=100)], 3.8, LOWER, FT)
ex('Dumbbell Cross Body Romanian Deadlift', HM + ' ob.4', [{**TOP, 'u': (.12, -1, .1)}, dict(drop=.055, lean=66, twist=-16, uL=(-.42, -1, .05), uR=(.50, -1, -.45))], 4.0, LOWER, {**FT, 'el': (.4, 0, -1), 'eb': 5, 'tw': 150}, prop='dumbbell', held='L', load=.2)
KICK = dict(fzL=-.22, fpL=42, fwL=.055, fwR=.055, knL=(.1, -.2, 1))
dumb('Kickstand Dumbbell Romanian Deadlift', HM, 64, .06, base=KICK, stand='R')
# on one leg
ONEL = dict(fwR=.018, foR=3, knR=(.05, 0, 1)); SL = dict(legL='fk', lf='w', root='balx')
def single(name, m, arms, dy=0, low={}, **kw): ex(name, m, [dict(drop=.006 - dy / 1.82, lean=2, hf=6, kb=62, ap=6), dict(drop=.045 - dy / 1.82, lean=74, hf=-72, kb=10, ap=20, pside=0, **low)], 4.4, LOWER, {**ONEL, 'fyR': dy, **arms}, **{**SL, **kw}, camera=(1, .22, .6))
single('Single Legged Romanian Deadlifts', HM + ' ab.4', dict(u=(.16, -1, .02), el=(.4, 0, -1), eb=8, tw=100)); single('Single-Leg Dumbbell Romanian Deadlift', HM + ' ab.4', D, low=NEAR(.18), prop='dumbbell', held='LR', load=.25)
single('Single-Leg Dumbbell Romanian Deadlift (Deficit)', HM + ' ab.4', D, .12, NEAR(.18), prop='dumbbell', held='LR', load=.25, gear=lambda g: g.box([.018 * g.b.h, .06 * g.S, .02], [.30, .12 * g.S, .40], WOOD))
# rounding the back on purpose
def jeff(name, prop, dy=.30, **kw): ex(name, 'lb h.8 g.4 co.4', [dict(drop=.002 - dy / 1.82, lean=0, bend=0), dict(drop=.006 - dy / 1.82, lean=16, bend=44, nod=34), dict(drop=.012 - dy / 1.82, lean=74, bend=44, nod=26)], 6.4, [(0, 0), (.04, 0), (.24, 1), (.50, 2), (.56, 2), (.78, 1), (.97, 0), (1, 0)], {**FT, 'fw': .055, 'fy': dy, **kw.pop('base', {})}, prop=prop, camera=(1, .22, .5), gear=(lambda g: g.box([0, dy * g.S / 2, .02], [.55, dy * g.S, .42], WOOD, .015)) if dy else None, **kw)
jeff('Barbell Spinal Jefferson Curl', 'bar-light', arm='hang', load=.2); jeff('Bodyweight Spinal Jefferson Curl', None, base=dict(u=(.10, -1, .12), el=(.4, 0, -1), eb=6, tw=120)); jeff('Dumbbell Spinal Jefferson Curl', 'dumbbell', held='LR', base=dict(u=(.10, -1, .14), el=(.4, 0, -1), eb=6, tw=150)); jeff('Kettlebell Spinal Jefferson Curl', 'goblet-kettlebell', arm='ik', base=dict(h=(-.135, -.62, .10), th=(-1, 0, 0), el=(.5, 0, -1)), load=.15)
# good mornings
def gm(name, m, base, lean=68, **kw): ex(name, m, [TOP, dict(drop=.045, lean=lean)], 4.0, LOWER, {**FT, **base}, camera=(1, .22, .75), **kw)
gm('Good Mornings', 'h g.8 lb.8 ub.3', back_bar(), prop='bar', arm='bar', barf='back', load=.4); gm('Dumbbell Good Morning', 'h g.8 lb.8 ub.3', {**CHALICE}, **CUPPED, af='c', load=.15)
def band_neck(g):
    for s, k in SIDES_: g.wrap(g.underfoot(k), lambda i, k=k: g.grip(k, i), V(s, 0, .25))
gm('Band Good Morning', 'h g.8 lb.8 ub.3', SHOULDERS, af='c', rig='grip', gear=band_neck)
rdl('Band Romanian Deadlift', HM, 64, .055, {}, prop=None, rig='grip', load=0, gear=lambda g: (g.bar(.05, .012, BAND), [g.wrap(g.underfoot(k), lambda i, k=k: g.grip(k, i), V(s, 0, .25)) for s, k in SIDES_]))
def dowel(g): d = lambda i: g.M[i][g.J.index('chest')][:, :3] @ Y; g.rod(lambda i: g.at('waist', i) + g.M[i][1][:, :3] @ V(0, -.32, -.16), lambda i: g.at('waist', i) + g.M[i][1][:, :3] @ V(0, .78, -.16), .013, WOOD)
gm('Hip Hinge Drill', 'g h.9 lb.4', HIPS, 62)
def sweep(k): o = 'R' if k == 'L' else 'L'; return {'drop': .078, 'lean': 72, f'fz{k}': .20, f'fp{k}': -16, f'fz{o}': 0, 'hip': (.03 if k == 'L' else -.03, 0, -.06), 'u': (.10, -1, .28), 'eb': 8, 'tw': 120}
ex('Romanian Deadlift Hamstring Sweeps', 'h g.6 ca.4 lb.3', alt({**TOP, **LOOSE}, sweep('L')), 5.6, ALT, {**FT, 'fw': .05}, root='high')
# kettlebell
KB = dict(th=(-1, 0, 0), el=(.7, 0, -1))
ex('Kettlebell Sumo Deadlift', 'g ad.9 q.8 h.6 lb.5', [dict(drop=.19, lean=40, h=(-.135, -.63, .06)), dict(drop=.004, lean=0, h=(-.135, -.62, .10))], 3.8, REP, {**SUMO, 'fw': .16, 'fo': 30, **KB}, prop='goblet-kettlebell', arm='ik', load=.4, fit={0: ('hands', .27)})
ex('Kettlebell Swing', 'g h.95 lb.6 co.5 fd.4 fa.4', [dict(drop=.075, lean=66, h=(.042, -.40, -.46), nod=-16), dict(drop=.010, lean=10, h=(.042, -.58, .22)), dict(drop=.002, lean=-3, h=(.042, -.06, .62)), dict(drop=.010, lean=10, h=(.042, -.58, .22))], 2.0, [0, .24, .5, .76], {'fw': .125, 'fo': 18, 'kn': (.4, 0, 1), 'th': (-1, 0, 0), 'el': (.8, -.6, -.2)}, prop='swing-bell-R', held='R', arm='own', own_arm=cup_arm, load=.2, flow=True, root='bal', camera=(1, .2, .6))
# trap bar
TB = dict(fw=.070, fo=6, gw=.3175, th=(0, 0, 1), el=(.5, 0, -1), bz=.03)
ex('Trap Bar Deadlift', 'q g.95 h.6 tp.5 lb.5 fa.4', [dict(drop=.20, lean=40, nod=-6), dict(drop=.004, lean=0)], 4.0, REP, TB, prop='trapbar', arm='hang', free=True, load=.7, fit={0: ('hands', .411)}, real=('gw',))
# walking with weights: the ground moves back
def stride(arms, L=.26, knee=.10, sway=0): 
    a = {'fzR': L, 'fzL': -L * .9, 'fpR': -12, 'fpL': 36, 'knL': (.06, -.1, 1), 'drop': .022, 'twist': -3, 'pturn': 4}; b = {'fzR': .02, 'fzL': -.02, 'fyL': knee, 'fpL': 24, 'fpR': 0, 'drop': .008, 'twist': 0, 'pturn': 0, 'pside': 2, 'knL': (.06, .2, 1)}
    half = [{**a, **arms}, {**b, **arms}]; return half + [mirror(k) for k in half]
def carry(name, m, arms, base={}, sec=1.4, **kw): ex(name, m, stride(arms), sec * 2, [0, .25, .5, .75], {'fw': .045, 'fo': 6, 'kn': (.08, 0, 1), 'lean': 3, **base}, flow=True, root='high', lift=0, **kw)
CM = 'fa tp.8 co.7 g.4 q.4'
carry('Dumbbell Farmer Carry', CM, HANG, prop='dumbbell', held='LR'); carry('Kettlebell Farmers Carry', CM, HANG, prop='kettlebell', held='LR'); carry('Trap Bar Carry', CM, dict(gw=.3175, th=(0, 0, 1), el=(.5, 0, -1), bz=.02), real=('gw',), prop='trapbar', arm='hang', free=True)
def suit(name, prop): ex(name, 'ob fa.9 co.8 tp.5', stride({**HANG, 'uR': (.26, -1, .05), 'ebR': 14}), 2.8, [0, .25, .5, .75], {'fw': .045, 'fo': 6, 'kn': (.08, 0, 1), 'lean': 2}, flow=True, root='high', lift=0, prop=prop, held='L')
suit('Dumbbell Suitcase Carry', 'dumbbell'); suit('Kettlebell Suitcase Carry', 'kettlebell')
# pull-throughs: the pull comes from behind between the legs
def through(cab):
    def g_(g):
        if cab: p = g.tower(-1.15, .30, height=2.0); c = g.rope(p); g.cable(p, c)
        else: q = V(0, .30, -1.2); g.beam([0, 0, -1.24], [0, 1.0, -1.24], .08); g.box([0, .02, -1.2], [.6, .04, .3]); [g.wrap(q + V(s * .03, 0, 0), lambda i, k=k: g.grip(k, i), V(0, -1, 0), .02) for s, k in SIDES_]
    return g_
for n, c in (('Cable Pull Through', True), ('Band Pull Through', False)): ex(n, 'g h.9 lb.5', [dict(drop=.065, lean=68, h=(-.13, -.44, -.44), hip=(0, 0, .02)), dict(drop=.004, lean=-2, h=(-.13, -.60, .16), hip=(0, 0, .05))], 3.6, REP, {'fw': .125, 'fo': 16, 'kn': (.3, 0, 1), 'th': (-.5, 0, 1), 'el': (.8, -.2, -.4)}, arm='ik', rig='grip', gear=through(c), camera=(1, .22, .6))
def lever_rdl(g):
    p = V(0, .42, -1.15)
    for s, k in SIDES_: g.move(1, .05, .05, FRAME, lambda i, s=s: V(s * .52, p[1], p[2]), lambda i, s=s: V(s * .52, g.bars[i][1], g.bars[i][2])); g.move(0, .44, .44, RUBBER, lambda i, s=s: V(s * .58, g.bars[i][1], g.bars[i][2]), lambda i, s=s: V(s * .66, g.bars[i][1], g.bars[i][2])); g.beam([s * .52, 0, p[2]], [s * .52, p[1] + .05, p[2]], .07)
    g.rod(lambda i: g.bars[i] - V(.66, 0, 0), lambda i: g.bars[i] + V(.66, 0, 0), .0145); g.box([0, .03, p[2]], [1.12, .06, .08]); [g.box([s * .52, .03, -.55], [.07, .06, 1.25]) for s in (-1, 1)]
rdl('Lever Romanian Deadlift Plate Loaded', HM, prop=None, rig='grip', gear=lever_rdl)

# --- bridges
def on_hips(g, w=.40): g.rod(lambda i: g.bars[i] - V(w / 2, 0, 0), lambda i: g.bars[i] + V(w / 2, 0, 0), .045, PAD)
FLOORB = {**BRIDGE}; HB = dict(bar=(0, 0), gw=.17, th=(-1, 0, 0), el=(1, -.4, -.3))
def bridge(name, m, base={}, t=27, lo=-4.8, sec=3.2, mat=True, gear=None, keys=None, **kw):
    if 'arm' not in kw: base, kw = {**PALMS, **base}, {'rig': 'palm-flat', **kw}
    ex(name, m, keys or [down_(lo), down_(t)], sec, REP, {**FLOORB, **base}, gear=lambda g: (g.mat(-1.45, .15) if mat else 0, gear(g) if gear else 0), **{**ONBACK, **kw})
GM = 'g h.7 q.3 co.3'
bridge('Glute Bridge', GM); bridge('Barbell Glute Bridge', GM, HB, prop='bar-heavy', arm='bar', barf='hips', gear=on_hips)
def knee_band(g): g.loop('thigh', .84, .05)
bridge('Band Glute Bridge', GM + ' ab.6', dict(kn=(.2, 1, 0), fw=.075), gear=knee_band)
bridge('Frog Pump', 'g ab.4 ad.4', dict(fw=.022, fo=62, kn=(1, .62, .0), pin=(0, .042, -.86)), t=22, sec=2.6)
SLB = dict(legL='fk', lf='w')
bridge('Single Leg Glute Bridge', 'g h.8 co.4 ab.3', dict(fwR=.03), keys=[down_(-4.8, hf=140, kb=8), down_(27, hf=118, kb=6)], **SLB)
def bench_across(g, w=1.1):
    y = g.at('waist')[1] * 0 + BENCH * g.S; z = PZ * g.S - .18; g.slab([0, y - .016, z], UP_, (w, .34, .10)); 
    for s in (-1, 1): g.beam([s * w * .36, 0, z], [s * w * .36, y - .09, z], .05); g.box([s * w * .36, .02, z], [.05, .04, .44])
BENCH, PZ = .385, -.955
TH = {**BRIDGE, 'pin': (0, BENCH, PZ), 'fw': .075, 'fo': 10, 'kn': (.18, 1, 0)}
def th(t, **m): return dict(lean=-90 - t, bend=max(0, -t * .10), nod=max(6, 12 - t * .55), **m)
def thrust(name, m, base={}, lo=-34, hi=0, keys=None, gear=None, sec=3.4, **kw): ex(name, m, keys or [th(lo), th(hi)], sec, REP, {**TH, **base}, gear=lambda g: (bench_across(g), gear(g) if gear else 0), **{**ONBACK, 'camera': (1, .22, .55), **kw})
thrust('Barbell Hip Thrust', GM, HB, prop='bar-heavy', arm='bar', barf='hips', gear=on_hips); thrust('B-Stance Hip Thrust', GM, {**HB, 'fzL': .16, 'fpL': -22}, prop='bar', arm='bar', barf='hips', gear=on_hips)
ACROSS = dict(u=(.95, -.12, -.20), el=(.2, -1, .2), eb=70, tw=90)
OVER = dict(u=(.95, -.12, -.03))      # the arms at the top, where the chest lies flat: along the bench and not into it
ONE_UP = [th(-32, hf=108, kb=28), th(0, hf=99, kb=28)]      # the free leg stays up, well clear of the floor
thrust('Single-Leg Hip Thrust', 'g h.8 co.4', {**ACROSS, 'fwR': .03}, keys=[ONE_UP[0], {**ONE_UP[1], **OVER}], af='c', **SLB)
LAP = dict(th=(0, 1, 0), el=(1, .2, -.4), h=(.055, .165, .03))
def lap_db(prop='goblet-dumbbell'): return dict(prop=prop, arm='ik', hand='hip')
LAPS = ('pelvis', 'thighL', 'thighR', 'chest')
def flat_db(g, z=.03): c = g.lay(lambda i: g.at('hips', i) + V(0, .10, z), UP_, LAPS, .16, .075, press=.012); g.rod(lambda i: c(i) - V(.075, 0, 0), lambda i: c(i) + V(.075, 0, 0), .017); [g.move(0, .15, .15, RUBBER, lambda i, s=s: c(i) + V(s * .07, 0, 0), lambda i, s=s: c(i) + V(s * .16, 0, 0)) for s in (-1, 1)]
LAPD = dict(th=(0, 1, 0), el=(1, -.4, -.2)); ID = dict(arm='own', own_arm=ENDS, rig='palm-cup')
def on_db(z, lo, hi): return dict(h=(0, lo, z)), dict(h=(0, hi, z))      # where the dumbbell lies on the hips, low and high: the folded hip lifts it
thrust('Dumbbell Single Leg Hip Thrust', 'g h.8 co.4', {**LAPD, 'fwR': .03}, keys=[{**k, **h} for k, h in zip(ONE_UP, on_db(-.046, .275, .199))], gear=lambda g: flat_db(g, -.045), **SLB, **ID)
def kb_lap(g): c = lambda i: g.mid(i) * V(0, 1, 1); g.move(2, .19, .19, 0x3A3F45, lambda i: c(i) - V(0, .06, 0), lambda i: c(i) + V(0, .13, 0)); g.rod(lambda i: c(i) + V(-.055, .02, -.13), lambda i: c(i) + V(.055, .02, -.13), .016, 0x3A3F45)
thrust('Kettlebell Hip Thrust', GM, {**LAPD, 'h': (0, .155, .03)}, gear=kb_lap, **{**ID, 'own_arm': BELL})
def feet_box(h, z=.10):
    return lambda g: g.box([0, h * g.S / 2, z], [.70, h * g.S, .42], WOOD, .015)
HE = dict(fy=.0, fz=.10, fp=-32)
thrust('Dumbbell Heels Elevated Hip Thrust', 'g h.9', {**LAPD, 'fy': .20, 'fz': .08, 'fp': -20}, keys=[th(t, **h) for t, h in zip((-26, 4), on_db(-.072, .266, .188))], gear=lambda g: (flat_db(g, -.07), feet_box(.20)(g)), **ID)
thrust('Dumbbell Figure Four Heels Elevated Hip Thrust', 'g h.8 ab.5', {**LAPD, 'fyR': .20, 'fzR': .08, 'fpR': -20, 'fwR': .04, 'ftL': (-.165, .20, .34), 'foL': -60, 'fpL': -40, 'knL': (1, .35, .2)}, keys=[th(t, ftL=f, **h) for t, f, h in zip((-26, 4), ((-.17, .33, .30), (-.17, .13, .40)), on_db(-.072, .266, .188))], legL='ik', gear=lambda g: (flat_db(g, -.07), feet_box(.20)(g)), **ID)
ex('Dumbbell Feet Elevated Glute Bridge', 'g h.9 co.3', [up_(t, **h) for t, h in zip((4, 28), on_db(-.170, .225, .172))], 3.4, REP, {**BRIDGE, **LAPD, 'fy': .30, 'fz': -.03, 'fp': -14}, gear=lambda g: (g.mat(-1.45, -.3), flat_db(g, -.17), feet_box(.30, .02)(g)), **{**ONBACK, **ID})
def thrust_machine(g):
    ax = V(0, .50, -1.25 * g.S); b = g.lay(lambda i: g.at('hips', i) + V(0, .10, .02), UP_, LAPS, .24, .055, press=.012); g.rod(lambda i: b(i) - V(.24, 0, 0), lambda i: b(i) + V(.24, 0, 0), .055, PAD)
    for s in (-1, 1): g.lever(ax, b, s * .41); g.beam([s * .41, 0, ax[2]], [s * .41, .55, ax[2]], .06); g.box([s * .41, .03, -.55], [.07, .06, 1.7]); g.move(0, .40, .40, RUBBER, lambda i, s=s: V(s * .45, *(b(i) * .7 + ax * .3)[1:]), lambda i, s=s: V(s * .51, *(b(i) * .7 + ax * .3)[1:]))
    g.slab([0, .085 * g.S * 0 + .06, g.at('ankleR')[2] + .06], UP_, (.72, .42, .05), FRAME, .008)
thrust('Machine Hip Thrust', GM, {**LAPD, 'th': (-1, 0, 0), 'fy': .06, 'h': (.245, .20, .05)}, gear=thrust_machine, arm='ik', hand='hip', rig='grip')
def one_slider(g): g.mat(-1.5, -.45); k = 'R'; g.move(0, .20, .20, DARK, lambda i: g.sole(k, i, -.004, -.03) * V(1, 0, 1), lambda i: g.sole(k, i, -.004, -.03) * V(1, 0, 1) + V(0, .014, 0))
ex('Single-Leg Slider Leg Curl', 'h g.7 ca.3 lb.3', [{**down_(8), 'fzR': .27, 'fpR': -28, 'hf': 118, 'kb': 40}, {**down_(27), 'fzR': 0, 'fpR': 0, 'hf': 112, 'kb': 84}], 4.0, None, {**BRIDGE, **PALMS, 'fy': .012, 'fwR': .03}, rig='palm-flat', gear=one_slider, **ONBACK, **SLB)
BALL = .28
def swiss(g): a = lambda i: (g.at('ankleL', i) + g.at('ankleR', i)) / 2; g.mat(-1.5, -.5); g.move(2, 2 * BALL, 2 * BALL, BLUE, lambda i: V(0, 0, a(i)[2] + .01), lambda i: V(0, 2 * BALL, a(i)[2] + .01))
ex('Stability Ball Leg Curl', 'h g.8 ca.4 co.4', [{**down_(20), 'fz': .21, 'fp': -52}, {**down_(35), 'fz': -.06, 'fp': -8, 'nod': 33}], 3.8, None, {**BRIDGE, **PALMS, 'fy': 2 * BALL - .01, 'fw': .05}, rig='palm-flat', gear=swiss, **ONBACK)
