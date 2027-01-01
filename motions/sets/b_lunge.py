"""Lunges, split squats, step-ups and squats on one leg."""
from lib import *
from sets.a_squat import smith, UP_, SIDES_
WOODC, DARK = 0xC9A67B, 0x1F2328
ON = dict(fw=.058, fo=5, kn=(.10, 0, 1))
BB = dict(prop='bar', arm='bar', barf='back'); DB = dict(prop='dumbbell', held='LR'); BACK = back_bar()
S0 = dict(drop=.004, lean=2, hip=(0, 0, 0))
def fwd(k='R', far=.62, deep=.215, lean=6, **m): o = 'L' if k == 'R' else 'R'; return {'drop': deep, 'lean': lean, 'hip': (0, 0, far * .50), f'fz{k}': far, f'fp{o}': 50, f'kn{o}': (.06, -.35, 1), **m}
def back(k='L', far=.62, deep=.215, lean=9, **m): o = 'L' if k == 'R' else 'R'; return {'drop': deep, 'lean': lean, 'hip': (0, 0, -far * .46), f'fz{k}': -far, f'fp{k}': 50, f'kn{k}': (.06, -.35, 1), **m}
STEP = dict(root='high', stepping=True)
def lunge(name, m, a, b, base, sec=5.6, alternate=True, **kw):
    ex(name, m, alt({**S0, **a}, b) if alternate else [{**S0, **a}, b], sec if alternate else 3.6, ALT if alternate else (.05, .46, .54, .95), {**ON, **base}, **{**STEP, **kw})
M = 'q g.9 h.45 ad.4 ca.3'
GOB = dict(**CUPPED, af='c')
lunge('Alternating Barbell Forward Lunges', M, {}, fwd(), BACK, **BB)
lunge('Forward Lunge', M, {}, fwd(), LOOSE)
lunge('Dumbbell Alternating Forward Lunge', M + ' fa.3', {}, fwd(), HANG, **DB)
lunge('Dumbbell Goblet Forward Lunge', M + ' co.3', {}, fwd(), CHALICE, **GOB)
lunge('Plate Forward Lunge', M + ' co.3', {}, fwd(), dict(h=(-.02, -.16, .26), th=(0, 1, 0), el=(.9, -.6, 0)), prop='plate-front', arm='ik', af='c')
lunge('Barbell Reverse Lunge', M, {}, back(), BACK, **BB)
lunge('Bodyweight Reverse Lunge', M, {}, back(), CHEST, alternate=False, **CLASP)
lunge('Bodyweight Alternating Reverse Lunges', M, {}, back(), LOOSE)
lunge('Dumbbell Reverse Lunge', M + ' fa.3', {}, back(), HANG, **DB)
lunge('Dumbbell Goblet Reverse Lunge', M + ' co.3', {}, back(), CHALICE, **GOB)
DEF = .13
def deficit(g): g.box([0, DEF * g.S / 2, .02], [.62, DEF * g.S, .40], WOODC, .012)
lunge('Bodyweight Deficit Reverse Lunge', M, {'fy': DEF, 'drop': .004 - DEF / 1.82}, back(deep=.215 - .5 * DEF / 1.82, fyR=DEF, fyL=0), {**CHEST}, alternate=False, gear=deficit, **CLASP)
def curtsy(k='L'): return {'drop': .20, 'lean': 14, 'hip': (.03, 0, -.20), 'fzL': -.46, 'fwL': -.085, 'fpL': 50, 'foL': 4, 'knL': (.25, -.3, 1), 'knR': (.05, 0, 1), 'pturn': 6}
lunge('Dumbbell Goblet Alternating Curtsy Lunge', 'g q.85 ab.7 ad.5', {}, curtsy(), CHALICE, **GOB)
lunge('Kettlebell Alternating Curtsy Lunge', 'g q.85 ab.7 ad.5', {}, curtsy(), GOBLET, prop='goblet-kettlebell', arm='ik', af='c')
# walking: the ground moves back under the body
def walk(arms, twist=0, low=.205, prop=None):
    down = {'drop': low, 'lean': 5, 'fzR': .32, 'fzL': -.32, 'fpL': 50, 'knL': (.06, -.35, 1), 'twist': -twist}; up = {'drop': .012, 'lean': 2, 'fzR': -.02, 'fzL': .06, 'fyL': .22, 'fpL': 16, 'knL': (.08, .5, 1), 'twist': 0}
    a = {**down, **arms}; b = {**up, **arms}; near = {'drop': .10, 'lean': 4, 'fzR': .18, 'fzL': -.24, 'fyL': .04, 'fpL': 44, 'knL': (.06, -.1, 1), **arms}; reach = {'drop': .055, 'lean': 3, 'fzR': -.20, 'fzL': .30, 'fyL': .10, 'fpL': -10, 'fpR': 12, 'twist': twist * .4, **arms}
    half = [a, near, b, reach]; return half + [mirror(k) for k in half]
def walking(name, m, arms, twist=0, **kw): ex(name, m, walk(arms, twist), 5.2, [0, .13, .25, .37, .5, .63, .75, .87], ON, flow=True, root='high', **kw)
walking('Walking Lunge', M, LOOSE); walking('Barbell Walking Lunge', M, BACK, **BB); walking('Dumbbell Walking Lunges', M + ' fa.3', HANG, **DB); walking('Kettlebell Walking Lunges', M + ' fa.3', HANG, prop='kettlebell', held='LR')
walking('Walking Lunge with Twist', M + ' ob.6 co.5', dict(h=(0, -.16, .34), th=(0, 1, 0), el=(.8, -1, 0)), twist=38, prop='medball', arm='own', own_arm=BALL, rig='palm-cup', af='c')
# split squats: the feet stay
SPLIT = dict(fzR=.30, fzL=-.36, fpL=48, knL=(.05, -.3, 1), hip=(0, 0, 0))
def split(name, m, arms, sec=3.8, base=SPLIT, top=.035, deep=.215, lean=6, times=LOWER, **kw): ex(name, m, [dict(drop=top, lean=lean * .6), dict(drop=deep, lean=lean)], sec, times, {**ON, 'fw': .066, **base, **arms}, root='high', **kw)
split('Barbell Split Squat', M, BACK, **BB); split('Dumbbell Goblet Split Squat', M + ' co.3', CHALICE, **GOB)
ex('Split Squat Isometric Hold', M, [dict(bend=0), dict(bend=2, drop=.208)], 4.0, HOLD, {**ON, 'fw': .066, **SPLIT, **HIPS, 'drop': .204, 'lean': 4}, root='high')
FR = .14
split('Front-Foot-Elevated Split Squat', M, HANG, base={**SPLIT, 'fyR': FR}, top=.005, deep=.215, gear=lambda g: g.box([.066 * g.b.h, FR * g.S / 2, g.at('ankleR')[2] + .07], [.34, FR * g.S, .42], WOODC), **DB)
# Bulgarian: the foot behind lies on a bench
BULG = dict(fzR=.26, fzL=-.62, fyL=.42, fpL=112, knL=(.05, -1, .15), hip=(0, 0, -.06))
def rear(g):
    q = g.skin('footL'); y = q[:, 1].min(); z = q[:, 2].mean() - .05; x = 0
    g.slab([x, y + .006, z], UP_, (1.0, .32, .08)); 
    for s in (-1, 1): g.beam([s * .40, 0, z], [s * .40, y - .07, z], .05); g.box([s * .40, .02, z], [.05, .04, .40])
def bulg(name, m, arms, **kw): kw.setdefault('gear', rear); split(name, m, arms, base=BULG, top=.03, deep=.225, lean=14, **kw)
bulg('Barbell Bulgarian Split Squat', M, BACK, **BB); bulg('Bulgarian Split Squat', M, HIPS); bulg('Dumbbell Bulgarian Split Squat', M + ' fa.3', HANG, **DB); bulg('Dumbbell Goblet Bulgarian Split Squat', M + ' co.3', CHALICE, **GOB)
def assist(g): rear(g); x, y, z = g.grip('R', 0); g.beam([x, 0, z], [x, 1.7, z], .05, color=0xBAC1C2); g.box([x, .02, z], [.4, .04, .4], 0x3A4048)
bulg('Kettlebell Assisted Bulgarian Split Squat', M + ' fa.3', {**HANG, 'h': (.28, .97, .29), 'th': (0, 1, 0), 'elR': (.6, -1, -.3)}, prop='kettlebell', held='L', armR='ik', hand='w', gear=assist)
def smith_rear(g): rear(g); smith(g)
bulg('Smith Machine Bulgarian Split Squat', M, {**BACK, 'pin': (0, 0, .02)}, zpin='hands', gear=smith_rear, **BB)
# step-ups
def step(h, z=.36):
    def g_(g): g.box([0, h * g.S / 2, (z + .02) * g.S], [.56, h * g.S, .42], WOODC, .015)
    return g_
def stepup(name, m, arms, h=.40, knee=False, sec=5.6, back=0., **kw):
    sec *= 1.2 if knee else 1.
    S = h / 1.82; a = dict(drop=.004, lean=2, hip=(0, 0, 0)); b = dict(drop=.012, lean=20, hip=(0, 0, .03), fzR=.36, fyR=h); c = dict(drop=.10 - S * .35, lean=28, hip=(0, 0, .20), fzR=.36, fyR=h, fpL=34 + 60 * back, fzL=-.06 - back)
    top = dict(drop=.006 - S, lean=2, hip=(0, 0, .36), fzR=.36, fyR=h, fzL=.36, fyL=h); drive = dict(drop=.006 - S, lean=0, hip=(0, 0, .36), fzR=.36, fyR=h, fzL=.60, fyL=h + .46, fpL=12, knL=(.05, .8, 1)); e = drive if knee else top
    mid = dict(drop=.04 - S * .7, lean=18, hip=(0, 0, .32), fzR=.36, fyR=h, fzL=-.05 - back, fyL=h + .09, fpL=30)
    ex(name, m, [a, b, c, mid, e], sec, [(0, 0), (.03, 0), (.18, 1), (.23, 1), (.33, 2), (.42, 3), (.52, 4), (.60, 4), (.70, 3), (.79, 2), (.86, 1), (.97, 0), (1, 0)], {**ON, **arms}, root='high', lift=.05, box=True, gear=step(h), **kw)
stepup('Bodyweight Step-Up', M, LOOSE); stepup('Dumbbell Step-Up (Low)', M, HANG, h=.24, **DB); stepup('Dumbbell Step-Up High', M, HANG, h=.50, back=.09, **DB); stepup('Step-Up with Knee Drive', M + ' hf.5', LOOSE, knee=True)
stepup('Barbell Step Up Knee Drive', M + ' hf.5', BACK, h=.36, knee=True, **BB); stepup('Barbell Front Rack Step Up Knee Drive', M + ' hf.5 co.4', front_bar(), h=.36, knee=True, prop='bar', arm='bar', barf='front')
# one leg
ONE_ = dict(fwR=.02, foR=4, knR=(.05, 0, 1))
ex('Pistol Squat', 'q g.9 ad.4 hf.4', [dict(drop=.006, lean=4, hf=22, kb=14, **LOOSE), dict(drop=.268, lean=44, hf=86, kb=6, ap=-8, **FRONT)], 4.4, LOWER, ONE_, legL='fk', lf='w', root='balx')
def post_hold(g): x, y, z = g.grip('R', 0); g.tube([x, 0, z], [x, 1.9, z], .02, 0xB4BBBF); g.box([x + .10, .02, z], [.34, .04, .5], 0x3A4048)
ex('Assisted Pistol Squat', 'q g.9 ad.4 hf.4', [dict(drop=.006, lean=2, hf=22, kb=14, hR=(.30, 1.12, .30)), dict(drop=.262, lean=26, hf=86, kb=6, ap=-8, hip=(0, 0, -.03), hR=(.30, .86, .30))], 4.4, LOWER, {**ONE_, 'th': (0, 1, 0), 'elR': (.6, -1, -.2), 'uL': (.10, -.06, 1), 'elL': (.9, -.5, 0), 'ebL': 10, 'twL': 100, 'hip': (0, 0, -.04)}, legL='fk', lf='w', root='balx', armR='ik', hand='w', rig='grip', gear=post_hold)
def lowbox(g):
    q = g.skin(('pelvis', 'thighR')); y = q[:, 1].min(); z = g.W[int(np.argmin([w['hips'][1] for w in g.W]))]['hips'][2]; g.box([0, y / 2, z - .08], [.5, y, .36], WOODC, .015)
ex('Single-Leg Barbell Squat (Low Box)', 'q g.9 ad.4 h.4', [dict(drop=.006, lean=6, hf=18, kb=20), dict(drop=.185, lean=40, hf=84, kb=16)], 4.2, LOWER, {**ONE_, **BACK}, legL='fk', lf='w', root='balx', gear=lowbox, **BB)
H = .26
ex('Single-Leg Step-Down', 'q g.8 ab.5 ca.3', [dict(drop=.006 - H / 1.82, lean=2, hf=14, kb=16), dict(drop=.115 - H / 1.82, lean=22, hf=34, kb=8, ap=-6)], 4.0, LOWER, {**ONE_, 'fyR': H, **HIPS}, legL='fk', lf='w', root='balx', gear=lambda g: g.box([.072, H * g.S / 2, .0], [.20, H * g.S, .40], WOODC))
def lateral(k='L', deep=.20, arms={}): return {'drop': deep, 'lean': 36, 'hip': (-.46, 0, 0), 'fwL': .36, 'foL': 14, 'knL': (.25, 0, 1), 'foR': 4, **arms}
lunge('Bodyweight Alternating Lateral Lunge', 'ad g.9 q.9 h.35', LOOSE, {**lateral(), 'h': (0, 0, 0), **FRONT}, {}, root='bal')
lunge('Dumbbell Lateral Lunge', 'ad g.9 q.9 h.35', CHALICE, lateral(arms=CHALICE), {}, root='bal', **{**GOB})
COS = dict(fw=.27, fo=22, kn=(.6, 0, 1)); cos = lambda arms: {'drop': .268, 'lean': 26, 'hip': (-.375, 0, 0), 'fwL': .27, 'foL': 28, 'knL': (.75, 0, 1), 'fpR': -14, 'foR': 34, 'fyR': .012, **arms}
ex('Cossack Squat', 'ad q.9 g.85 h.35', alt(dict(drop=.055, lean=6), cos({})), 6.4, ALT, {**COS, **CHEST}, root='bal', **CLASP)
ex('Dumbbell Cossack Squat', 'ad q.9 g.85 h.35', alt(dict(drop=.055, lean=6), cos({})), 6.4, ALT, {**COS, **CHALICE}, root='bal', **GOB)
