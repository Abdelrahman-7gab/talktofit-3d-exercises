"""Common mistakes. Each one is the good form of the exercise with a few angles and places changed, and is solved again from there.

A mistake is (id, label, region, view, changes). `region` is what the page marks, `view` is where the camera goes: side, front, high (from above), or home for the camera
of the exercise. The changes are functions of (keys, w): `keys` are the full key poses, `w[j]` says how much of the effort is in key j (0 where the
movement starts).
"""
import re
import numpy as np
from body import V, unit
from flow import AIM, ONE, SIDED, ground, settle, spread

LR = ('L', 'R')
num = lambda v: np.asarray(v, float)

# --- changes
ARM = {'u': 1., 'el': .5, 'eb': 1 / 60, 'tw': 1 / 90, 'h': 3.}
def busy(K, w):
    """How much each arm works in each key pose. An arm that only rests or holds on stays as it is, and arms that take turns get their mistake in turn."""
    d = {s: np.array([sum(np.linalg.norm((unit(num(k[n + s])) - unit(num(K[0][n + s])) if n in AIM else num(k[n + s]) - num(K[0][n + s])) * c) for n, c in ARM.items()) for k in K]) for s in LR}
    top_ = {s: d[s].max() for s in LR}
    if max(top_.values()) < .1: return {s: w for s in LR}, {s: True for s in LR}
    works = {s: top_[s] > .25 * max(top_.values()) for s in LR}; turns = all(works.values()) and np.abs(d['L'] - d['R']).max() > .5 * max(top_.values())
    return {s: list(d[s] / top_[s]) if turns else w for s in LR}, works
def change(end, start, only, d, how):
    def f(K, w):
        own, works = busy(K, w)
        for j, k in enumerate(K):
            for n, v in d.items():
                for s in ((only or LR) if n in SIDED else ('',)):
                    arm = n in ('u', 'el', 'eb', 'tw', 'wr', 'h', 'th')
                    if arm and not works[s]: continue
                    x = own[s][j] if arm else w[j]; o = unit(num(k[n + s])) if n in AIM else num(k[n + s]); k[n + s] = how(o, start + (end - start) * x, num(v))
    return f
def add(end=1., start=0., only='', **d):
    """Adds to angles and places. end and start: how much of it at the end and at the start of the movement."""
    return change(end, start, only, d, lambda o, a, v: o + a * v)
def put(end=1., start=0., only='', **d):
    """Moves angles and places towards these values."""
    return change(end, start, only, d, lambda o, a, v: o + a * (v - o))
def share(f_, only=None, leave=()):
    """Only a part of the movement, or more than all of it."""
    def f(K, w):
        o = K[0].copy()
        for k in K[1:]:
            for n in k:
                b = n[:-1] if n[-1] in LR and n[:-1] in SIDED else n
                if n in o and b not in leave and (only is None or b in only): a = unit(num(o[n])) if b in AIM else num(o[n]); c = unit(num(k[n])) if b in AIM else num(k[n]); k[n] = a + f_ * (c - a)
    return f
def each(g):
    """g(key, w) changes one key pose."""
    return lambda K, w: [g(k, x) for k, x in zip(K, w)]

def rounded(k, x):
    """The back rounds as the trunk goes down. The hips tuck under with it, or the head would go into the floor in a plank."""
    down = min(1, max(0, (float(k['lean']) - 10) / 40)); k.update(bend=num(k['bend']) + 30 * down, lean=num(k['lean']) - 20 * down)

def bent_over(K):
    """How far down each key pose is in a hinge: 1 at the lowest, 0 standing."""
    a = np.array([float(k['lean']) + .5 * float(k['bend']) for k in K]); lo = min(a.min(), 5); return np.clip((a - lo) / max(1., a.max() - lo), 0, 1)
def low(**d): return lambda K, w: add(1, 0, **d)(K, bent_over(K))
def top(**d): return lambda K, w: add(1, 0, **d)(K, (1 - bent_over(K)) ** 2)

def expand(b, spec):
    """The key poses of an exercise with every angle and place written out."""
    m = spec['modes']; base = {**spec['base'], **(m['own'](b.h / 1.82) if 'own' in m else {})}; spec = ground(b, settle(b, {**spec, 'base': base}))
    all_ = {k + s: v for k, v in SIDED.items() for s in LR}; return [{**all_, **ONE, **spread(base), **spread(k)} for k in spec['keys']]

def effort(spec):
    """0 for the key poses where the movement starts and ends, 1 for the others."""
    n = len(spec['keys']); return [1.] * n if spec['flow'] else [0.] + [1.] * (n - 1)

def part(o, k, amount):
    """A key pose this much of the way from the good one to the spoiled one."""
    for n, v in k.items():
        if n not in o or v is o[n]: continue
        try: a, c = np.asarray(o[n], float), np.asarray(v, float)
        except (TypeError, ValueError): continue
        if a.shape == c.shape: k[n] = a + amount * (c - a) if a.shape else float(a + amount * (c - a))

def spoil(b, e, mistake, amount=1.):
    """The description of the exercise with this mistake, or with only part of it."""
    s = e['spec']; K = expand(b, s); K0 = [dict(k) for k in expand(b, s)]; w = effort(s); modes = {k: v for k, v in s['modes'].items() if k not in ('own', 'fit')}; opts = {}; modes['ground'] = [q for q in modes.get('ground', []) if len(q) < 5]
    for c in mistake[4]:
        if isinstance(c, dict): opts.update(c)
        else: c(K, w)
    if amount < 1:
        for o, k in zip(K0, K): part(o, k, amount)
    if opts.pop('refit', False) and 'fit' in s['modes']: modes['fit'] = s['modes']['fit']
    if 'loose' in opts: modes['sit'] = [q for q in modes.get('sit', []) if not (isinstance(q[0], tuple) and opts['loose'] in q[0])] or modes.get('sit'); opts.pop('loose')
    if 'lone' in opts:      # the pads only carry this part of the skin
        name = opts.pop('lone'); modes['sit'] = [((name,), *q[1:]) if isinstance(q[0], tuple) and name in q[0] else q for q in modes['sit']]
    modes.update(opts); return {**s, 'base': {k: v for k, v in s['base'].items() if k[:2] == 'hd'}, 'keys': K, 'modes': modes}

# --- the mistakes, by what goes wrong
M = lambda id_, label, region, view, *c: (id_, label, region, view, c)
TEMPO = ('tempo', 'Rushing the reps', 'torso', 'home', None)       # the good form at double speed
def knees(a=.44, side=''): return M('knees', 'Knees cave in', 'knees', 'front', add(1, .10, side, kn=(-1.3 * a, 0, 0)))
def back(a=30, start=.4, lean=-8, **o): return M('back', 'Back rounds', 'back', 'side', add(1, start, bend=1.3 * a, lean=lean, nod=-a * .3), dict(refit=True, **o))
def half(label, region, f=.5, view='home', **k): return M('half', label, region, view, share(f, **k))
def heels(a=22): return M('heels', 'Heels come off the floor', 'feet', 'side', add(1, 0, fp=a))
def tip(a=24, label='Chest falls forward', start=0.): return M('lean', label, 'torso', 'side', add(1, start, lean=a, nod=-a * .3))
def swing(a=-15, b=7, label='Body swings to help'): return M('swing', label, 'back', 'side', add(1, 0, lean=a, bend=a * .25), add(0, 1, lean=b))
def shrug(y=.045, start=0., label='Shoulders creep up to the ears'): return M('shrug', label, 'shoulders', 'home', add(1, start, sh=(.006, 1.4 * y, .008), nod=4))
def neck(a=30, start=.3, label='Head drops forward'): return M('neck', label, 'neck', 'side', add(1, start, nod=a))
def arch(a=-20, start=.3, label='Lower back arches', lean=6): return M('arch', label, 'back', 'side', add(1, start, bend=1.4 * a, lean=1.3 * lean))
def flare(label='Elbows flare out', el=(1, .1, .0), amount=.9, start=.4): return M('flare', label, 'elbows', 'high', put(amount, start, el=el))
def bent(a=48, label='Elbows bend too much', start=.8): return M('bent', label, 'elbows', 'home', add(1, start, eb=a))
def drift(d=(0, .35, .75), label='Elbows drift forward', start=0.): return M('drift', label, 'elbows', 'side', add(1, start, u=d))
def far(label, region, f=1.3, view='home', **k): return M('far', label, region, view, share(f, **k))
def wrists(a=-46, label='Wrists bend back', start=.8): return M('wrists', label, 'wrists', 'home', add(1, start, wr=1.3 * a))
def sag(a=11, label='Hips sag'): return M('sag', label, 'hips', 'side', add(1, 1, lean=-a, hf=-1.75 * a, nod=-a * .5))
def pike(a=13, label='Hips are too high'): return M('pike', label, 'hips', 'side', add(1, 1, lean=a, hf=1.9 * a))
def turnin(a=16, label='Trunk turns with the arm'): return M('twist', label, 'torso', 'home', add(1, 0, twist=a, pturn=a * .4))
def slouch(a=24, start=1., label='Upper back slouches'): return M('slouch', label, 'back', 'side', add(1, start, bend=1.3 * a, nod=a * .35, sh=(0, .012, .026)))
def flat_arms(label, param='twist'): return M('arms', label, 'torso', 'home', put(1, 0, **{param: 0}))
def stiff(f=.15, label='Landing on stiff legs', all_=True):
    """The legs stay nearly straight in the landing or the catch. With all_=False the dip before it stays as it is."""
    def g(K, w):
        d = [float(k['drop']) for k in K]; i = next((j for j in range(len(d)) if d[j] > .05 and (j + 1 == len(d) or d[j + 1] < d[j])), 0); n = next((j for j in range(i, len(d)) if d[j] < .04), 0)
        if all_ or max(d[n:]) < .05: n = 0
        for k, x in zip(K[n:], d[n:]): k['drop'] = x if x < .012 else .012 + f * (x - .012)
    return M('stiff', label, 'knees', 'side', g)
def close(x=0., z=.12, label='Weight drifts away from the body'): return M('away', label, 'arms', 'side', add(1, .5, h=(x, 0, z)))

def stride(K, w):
    for k in K:
        for s in LR:
            z = float(k['fz' + s])
            if z > 0: k['fz' + s] = z * 1.55
            if z > .12 and float(k['fy' + s]) < .08: k['fp' + s] = num(k['fp' + s]) - 14
def bounce(K, w):
    d = np.array([float(k['drop']) for k in K]); m = d.mean()
    for k, x in zip(K, d): k['drop'] = m + 2.6 * (x - m) + .012
def armcross(K, w):
    for k in K:
        for s in LR: u = unit(num(k['u' + s])); k['u' + s] = u + V(-.05, 0, .1); k['twL' if s == 'L' else 'twR'] = num(k['tw' + s]) + 0; k['el' + s] = V(1, -.1, -.6)
RUN = [M('stride', 'Foot lands too far in front', 'feet', 'side', stride), slouch(22), M('bounce', 'Too much up and down', 'hips', 'side', bounce)]

HOLDS = re.compile(r'hold|plank|hang|wall-sit|balance|stretch|test|isometric|rkc')

def of(e):
    """The mistakes of an exercise, most common first."""
    s, i, set_ = e['spec'], e['id'], e['set']; m = s['modes']; arm = m.get('arm', m.get('armL', 'fk')); legs = m.get('leg', m.get('legL', 'plant')); has = lambda *w: any(x in i for x in w); base = s['base'] if isinstance(s['base'], dict) else {}
    lean = max([float(k.get('lean', base.get('lean', 0))) for k in s['keys']]); one = has('single-arm', 'single-leg', 'alternating', 'unilateral')
    if set_ == 'a_squat':
        shallow = half('Squat is too shallow', 'hips', .52, 'side')
        if i == 'wall-sit': return [M('high', 'Sitting too high', 'hips', 'side', each(lambda k, x: k.update(hip=num(k['hip']) + V(0, .17, 0)))), tip(16, 'Back leaves the wall', 1.), knees(.27)]
        if has('barbell', 'front-squat', 'smith', 'pause', 'banded'): return [knees(), tip(18), shallow]
        if has('heel-elevated', 'thruster'): return [knees(), back(26, 0), shallow]
        return [knees(), heels(), back(26, 0)]
    if set_ == 'b_lunge':
        cave = knees(.36); tilt = tip(26, 'Torso tips over the front leg')
        if has('isometric'): return [cave, tilt, M('half', 'Back knee stays too high', 'knees', 'side', each(lambda k, x: k.update(drop=num(k['drop']) * .55)))]
        if has('pistol', 'single-leg'): return [M('knees', 'Knee caves in', 'knees', 'front', share(.82), add(1, .1, kn=(-.6, 0, 0))), back(28, .1), half('Not deep enough', 'hips', .55, 'side')]
        if has('step-up'): return [cave, tip(24, 'Leaning over to push off'), slouch(20, .4)]
        if has('lateral', 'cossack'): return [cave, back(28, 0), half('Not deep enough', 'hips', .55, 'front', leave=('fw',))]
        if has('walking'): return [cave, tilt, slouch(20)]
        return [cave, tilt, half('Back knee stays too high', 'knees', .55, 'side', only=('drop',))]
    if set_ == 'c_legs' or set_ == 'c_pull':
        if i == 'dumbbell-curl': return curls(e, has)
        if has('leg-press', 'horizontal'): return [knees(.55), half('Only half of the way down', 'knees', .5)]
        if i == 'calf-press': return [half('Only half of the way', 'feet', .45), TEMPO]
        if has('hack', 'pendulum', 'sissy'): return [knees(.34), half('Not deep enough', 'hips', .55, 'side'), TEMPO]
        if has('extension'): return [half('Knees do not straighten', 'knees', .6), M('lift', 'Back leaves the pad', 'back', 'side', add(1, 0, lean=15, bend=8)), TEMPO]
        if has('nordic'): return [M('hips', 'Hips bend', 'hips', 'side', add(1, .2, lean=26, hf=34)), half('Stopping too early', 'knees', .5, 'side')]
        LIFT = M('lift', 'Hips lift to help', 'hips', 'side', add(1, 0, lean=11, bend=-21, hip=(0, .035, 0)))
        if i in ('seated-leg-curl', 'seated-single-leg-curl'): LIFT = M('lean', 'Body leans forward to help', 'torso', 'side', add(1, 0, lean=16, bend=10))
        if i == 'hamstring-curl': LIFT = M('lean', 'Body tips forward to help', 'torso', 'side', add(1, 0, lean=20, bend=6))
        if has('towel'): return [M('drop', 'Hips drop', 'hips', 'side', put(1, .5, lean=-90, bend=0)), half('Feet stay too far out', 'knees', .5, 'side')]
        return [half('Only half of the way', 'knees', .55, 'side'), LIFT, TEMPO]
    if set_ == 'd_hinge':
        BACK = M('back', 'Back rounds', 'back', 'side', low(bend=32, lean=-8, nod=-9), dict(refit=True)); OVER = M('over', 'Leaning back at the top', 'back', 'side', top(lean=-10, bend=-13) if not has('kettlebell-sumo') else top(lean=-6, bend=-9))
        if has('carry'): return [M('side', 'Body tips to one side', 'torso', 'front', add(1, 1, side=13, pside=3)), slouch(24), shrug(.05, 1.)]
        if has('swing'): return [BACK, M('squat', 'Squatting instead of hinging', 'knees', 'side', low(lean=-22, drop=.05)), neck(-26, 1., 'Head is thrown back')]
        if has('jefferson'): return [M('straight', 'Back stays straight', 'back', 'side', put(1, 0, bend=0), add(1, 0, lean=14)), M('soft', 'Knees bend', 'knees', 'side', add(1, 0, drop=.055)), TEMPO]
        if has('hip-thrust', 'glute-bridge', 'frog-pump', 'slider-leg-curl', 'stability-ball'): return [half('Hips stop too low', 'hips', .5, 'side'), M('arch', 'Lower back arches', 'back', 'side', add(1, 0, bend=-20, nod=26)), TEMPO]
        if has('pull-through', 'good-morning', 'romanian', 'stiff', 'hinge', 'hamstring-sweeps', 'single-leg'):
            return [BACK, M('squat', 'Squatting instead of hinging', 'knees', 'side', low(lean=-20, drop=.065)), OVER]
        return [BACK, M('squat', 'Hips start too low', 'hips', 'side', low(lean=-14, drop=.055) if i != 'sumo-deadlift' else low(lean=-9.5), dict(refit=True)), OVER]
    if set_ == 'e_glutes':
        if has('shrug'): return shrugs()
        if i == 'eccentric-calf-lowers': return [half('Heels sink only half of the way', 'feet', .45, 'side'), M('soft', 'Body rocks forward', 'torso', 'side', add(1, 0, lean=18)), TEMPO]
        if has('calf', 'soleus'): return [half('Heels rise only half of the way', 'feet', .45, 'side'), M('soft', 'Body rocks forward', 'torso', 'side', add(1, 0, lean=18)), TEMPO]
        if has('tibialis'): return [half('Toes lift only half of the way' if not has('eccentric') else 'Feet move only half of the way', 'feet', .45, 'side'), TEMPO]
        if has('back-extension', 'superman', 'hyperextension'): return [M('over', 'Going up too far', 'back', 'side', share(1.35) if has('reverse', 'superman', 'machine-back') else top(lean=-13, bend=-20)), M('neck', 'Head is thrown back', 'neck', 'side', add(1, .3, nod=-34)), TEMPO]
        if has('side-bend'): return [M('twist', 'Trunk twists', 'torso', 'home', add(1, .3, twist=24)), half('Only half of the way', 'torso', .5)]
        if has('quadruped', 'hydrant', 'kickback'): return [M('arch', 'Lower back arches', 'back', 'side', add(1, 0, bend=-20) if not has('quadruped', 'hydrant', 'bench') else add(1, 0, lean=10, bend=-17, nod=5)), M('open', 'Hips roll open', 'hips', 'home', add(1, 0, pside=-13, side=6)), half('Leg stops halfway', 'hips', .5)]
        if has('abduction', 'clamshell', 'adduct', 'hip-circles', 'monster'): return [half('Legs open only halfway' if not has('adduct') else 'Legs close only halfway' if has('machine') else 'Leg slides only halfway', 'knees', .5, 'home') if has('machine', 'clamshell', 'slider') else M('side', 'Body leans away', 'torso', 'front', add(1, .1, pside=-7, side=-9)), slouch(20) if not has('clamshell', 'bodyweight') else M('roll', 'Hips roll back', 'hips', 'home', add(1, 0, pturn=-15)), TEMPO]
        return [half('Only half of the way', 'hips', .5), TEMPO]
    if set_ == 'f_bench':
        lying = m.get('root') == 'sit' and legs != 'on' and lean < -80
        lift = [M('hips', 'Hips come off the bench', 'hips', 'side', add(1, .5, lean=-13, bend=6, nod=9), dict(lone='chest'))] if lying else []
        if has('fly'): return [bent(50 if not has('twist') else 34, 'Elbows bend into a press'), far('Arms go too low', 'shoulders', 1.28), *lift][:3]
        if has('tate'): return [M('wide', 'Elbows spread apart', 'elbows', 'home', add(1, .6, h=(.085, 0, 0)), put(1, .6, el=(1, .45, .1))), half('Only half of the way', 'elbows', .5, 'side'), *lift]
        if has('skullcrusher', 'jm-press'): return ([M('wide', 'Elbows spread apart', 'elbows', 'home', add(1, .8, u=(.42, 0, 0), el=(.8, 0, 0)))] if arm == 'fk' else [flare(start=.8)]) + [half('Only half of the way', 'elbows', .5, 'side'), *lift]
        if has('pullover'): return [M('arch', 'Ribs lift and the back arches', 'back', 'side', add(1, .1, lean=20, bend=-31, nod=4)), half('Only half of the way', 'shoulders', .5, 'side'), TEMPO]
        return [flare(el=(1, .05, .15), amount=.9 if arm == 'bar' and not has('close') else .5), half('Only half of the way down', 'chest', .48, 'side'), *lift]
    if set_ == 'g_push':
        if has('dip'): return [half('Only half of the way down', 'elbows', .45, 'side'), shrug(.05, .6), flare(el=(1, 0, -.1))]
        if has('support-hold'): return [shrug(.05, 1.), slouch(22)]
        if has('pike'): return [half('Only half of the way down', 'elbows', .45, 'side'), flare()]
        return [M('sag', 'Hips sag', 'hips', 'side', add(.15 if has('knee') else .5, 1, lean=-11, hf=-19, nod=-5)), pike(10), half('Only half of the way down', 'elbows', .45, 'side') if not has('plus', 'jump', 'test') else neck()]
    if set_ == 'h_press':
        if has('fly', 'pec'): return [bent(46, 'Elbows bend into a press'), far('Arms go too far back', 'shoulders', 1.15) if has('reverse') else slouch(18, .4), TEMPO]
        if has('chest'): return [half('Only half of the way', 'elbows', .5), shrug(.045, .5), flare(el=(1, .2, 0))] if arm != 'on' else [half('Only half of the way', 'elbows', .5), M('off', 'Back leaves the pad', 'back', 'side', add(1, 0, lean=13, bend=14)), neck(28, .5)]
        front = [] if arm in ('on', 'fk') or has('smith') else [M('front', 'Weight drifts forward', 'arms', 'side', add(1, 0, h=(0, -.03, .19), bar=(-.03, .19)))]
        return [arch(-20, .1, lean=6 if e['spec']['modes'].get('root') not in ('sit', 'fix') else 12), half('Arms stop short', 'elbows', .55), *front, *([TEMPO] if not front else [])][:3]
    if set_ == 'i_raise':
        if has('shrug'): return shrugs()
        if has('rotation'): return [M('away', 'Elbow leaves the side', 'elbows', 'home', add(1, .3, u=(.65, .1, 0))), half('Only half of the way', 'arms', .45), TEMPO]
        if has('halo', 'pass-through', 'dislocat', 'cuban', 'circles'): return [arch(-20, .8 if not has('dislocat') else 0.), neck(26, 1.), TEMPO]
        if has('press', 'overhead-hold'): return [arch(-20, .2), half('Arm stops short', 'elbows', .5) if not has('hold') else slouch(20), TEMPO]
        if has('upright'): return [M('high', 'Elbows go too high', 'elbows', 'home', add(1, 0, u=(.1, .45, 0))), swing(), shrug()]
        if has('pinch'): return [slouch(22), shrug(.05, 1.)]
        if has('rear', 'reverse', 'prone'): return [bent(48, 'Elbows bend into a row'), M('swing', 'Chest swings up' if lean > 20 else 'Leaning back to help', 'back', 'side', add(1, 0, lean=-24, bend=-8)) if m.get('root', 'bal') in ('bal', 'sit', 'high') and not has('prone', 'laying') else M('neck', 'Head is thrown back', 'neck', 'home' if has('lying') else 'side', add(1, .3, nod=-30)), shrug()]
        high = M('high', 'Arms go too high', 'shoulders', 'home', add(1, 0, u=(0, .62, 0))) if arm == 'fk' else M('high', 'Arms go too high', 'shoulders', 'home', add(1, 0, h=(0, .24, -.02)))
        return [swing() if not has('leaning', 'lying', 'machine', 'incline') else shrug(), high, bent(45 if not has('front') else 30, 'Elbows bend too much') if arm == 'fk' else shrug()]
    if set_ == 'j_arms': return curls(e, has)
    if set_ == 'k_rows':
        if has('face-pull'): return [M('low', 'Elbows drop', 'elbows', 'home', put(.9, .2, el=(.5, -1, -.4)), add(1, 0, h=(0, -.14, 0))), M('swing', 'Leaning back to pull', 'back', 'side', add(1, 0, lean=-17)), shrug()]
        if has('seated', 'bench-mid', 'supinating', 'high-row-bench', 'underhand-grip-row') or legs == 'on' or arm == 'on': return [M('swing', 'Leaning far back', 'back', 'side', add(1, 0, lean=-22, bend=-4)) if arm != 'on' and legs != 'on' and 'supported' not in i else half('Elbows stop too early', 'elbows', .5), slouch(26 if i != 'machine-underhand-row' else 22, .9) if 'supported' not in i else neck(28, .4), shrug()]
        if has('renegade'): return [sag(), M('twist', 'Hips turn with the row', 'hips', 'home', each(lambda k, x: k.update(pturn=num(k['pturn']) + 16 * x))), half('Elbows stop too early', 'elbows', .5)]
        if has('inverted', 'towel-doorframe'): return [M('sag', 'Hips sag', 'hips', 'side', add(1, 1, bend=8, hf=13)), half('Chest stays far from the ' + ('door' if has('door') else 'bar'), 'chest', .5, 'side'), neck(28, .4)]
        if has('seal', 'chest-supported', 'elbows-in', 'lying'): return [half('Elbows stop too early', 'elbows', .5), M('neck', 'Head is thrown back', 'neck', 'side', add(1, .3, nod=-32)), shrug()]
        if lean > 25: return [back(32, 1., -18), M('swing', 'Body jerks up', 'back', 'side', add(1, 0, lean=-22)), half('Elbows stop too early', 'elbows', .5)]
        return [swing(-15, 6), slouch(24, .8), shrug()]
    if set_ == 'l_pulls':
        if has('straight-arm', 'rope-pullover', 'lat-pullover'): return [bent(52, 'Elbows bend, it becomes a pushdown') if not has('lat-pullover') else half('Only half of the way', 'elbows', .5), slouch(24, .5), swing(-12, 0) if not has('lat-pullover') else TEMPO]
        if has('machine-pulldown', 'lever'): return [M('swing', 'Leaning back to pull', 'back', 'side', add(1, 0, lean=-9, bend=-4)), half('Handles stop too high', 'elbows', .5), shrug()]
        if has('pulldown'): return [M('swing', 'Leaning far back', 'back', 'side', add(1, 0, lean=-20, bend=-6)), half('Bar stops too high' if arm == 'on' else 'Hands stop too high', 'elbows', .5), shrug() if has('lat-pulldown', 'narrow') and not has('single-arm') else M('hunch', 'Chest caves in', 'chest', 'side', add(1, 0, bend=25, lean=-6, nod=-5, sh=(0, .02, .02)))]
        if has('hang', 'scapular'): return [M('neck', 'Head pokes forward', 'neck', 'side', add(1, 1, nod=30)), M('knees', 'Knees pull up', 'hips', 'side', add(1, 1, hf=42, kb=55))]
        if has('muscle-up'): return [M('kick', 'Legs kick to help', 'hips', 'side', add(1, 0, hf=48, kb=30, lean=-7)), M('neck', 'Chin reaches for the bar', 'neck', 'side', add(1, 0, nod=-32)), TEMPO]
        if has('foot-assisted', 'machine-assisted', 'band-assisted', 'weighted'): return [half('Chin stays below the bar', 'elbows', .5), M('neck', 'Chin reaches for the bar', 'neck', 'side', add(1, 0, nod=-32)), TEMPO]
        if has('l-sit'): return [half('Chin stays below the bar', 'elbows', .5), M('legs', 'Legs drop', 'hips', 'side', add(1, .5, hf=-34)), M('neck', 'Chin reaches for the bar', 'neck', 'side', add(1, 0, nod=-32))]
        return [half('Chin stays below the bar', 'elbows', .5), M('kick', 'Legs kick to help', 'hips', 'side', add(1, 0, hf=48, kb=30, lean=-7)), M('neck', 'Chin reaches for the bar', 'neck', 'side', add(1, 0, nod=-32))]
    if set_ == 'm_core': return core(e, has, arm)
    if set_ == 'n_power':
        if has('burpee', 'thrust', 'maker', 'devil'): return [M('back', 'Back rounds', 'back', 'side', each(rounded)), neck(28, 1.), TEMPO]
        if has('get-up'): return [M('look', 'Eyes leave the weight', 'neck', 'home', add(1, 1, nod=34)), TEMPO]
        if has('windmill'): return [M('knees', 'Knees bend too much', 'knees', 'home', add(1, 0, drop=.11)), M('back', 'Back rounds', 'back', 'home', add(1, 0, bend=28)), TEMPO]
        if has('jump', 'hop', 'landing', 'bound', 'jack'): 
            cave = M('knees', 'Knees cave in', 'knees', 'front', each(lambda k, x: [k.update({'kn' + s: num(k['kn' + s]) + V(-.36, 0, 0)}) for s in LR if abs(float(k['fyL']) - float(k['fyR'])) < .05])) if has('box-jump') else knees(.36)
            if has('jack'): return [cave, half('Arms stop too early', 'shoulders', .55), tip(20, 'Chest falls forward', 1.)]
            return [cave if not has('rope', 'pogo') else slouch(20), stiff() if not has('rope') else TEMPO, tip(20, 'Chest falls forward', 1.)]
        if has('ball'): return [slouch(26), TEMPO] if has('medicine') else [TEMPO, back(26, .4), M('half', 'Squat is too shallow', 'hips', 'side', each(lambda k, x: k.update(drop=min(float(k['drop']), .06 + .25 * float(k['drop'])))))]
        pull = arch(-22, 0.) if has('jerk') and not has('clean') else M('back', 'Back rounds in the pull', 'back', 'side', each(lambda k, x: k.update(bend=num(k['bend']) + 32 * min(1, max(0, (float(k['lean']) - 8) / 25)))))
        return [pull, M('knees', 'Knees cave in', 'knees', 'front', each(lambda k, x: [k.update({'kn' + s: unit(num(k['kn' + s])) + V(-.55, 0, 0) * min(1, max(0, float(k['drop']) / .10))}) for s in LR])), TEMPO if has('snatch-pull', 'high-pull', 'clean-pull', 'power-clean', 'power-snatch', 'clean-and-press', 'dumbbell-snatch') else stiff(.2, 'Catching with stiff legs', False) if not has('push-jerk') else M('lock', 'Arms do not lock out', 'elbows', 'home', each(lambda k, x: k.update(bar=num(k['bar']) - np.array([.13, 0])) if num(k['bar'])[0] > .5 else None))]
    if set_ == 'p_straps': return straps(e, has, arm, legs)
    if set_ == 'q_mobility': return mobility(e, has)
    if set_ == 'r_cardio':
        if has('swim'): return [M('head', 'Head lifts out of the water', 'neck', 'side', add(1, 1, nod=-34)), M('sink', 'Legs sink', 'hips', 'side', add(1, 1, hf=26, kb=10))]
        if has('rowing-machine', 'rowing-'): return [slouch(19), M('over', 'Leaning too far back', 'back', 'side', each(lambda k, x: k.update(lean=num(k['lean']) - 20) if float(k['lean']) < 0 else None)), M('early', 'Arms bend too early', 'elbows', 'side', each(lambda k, x: k.update(hwL=num(k['hwL']) + V(0, .02, -.20), hwR=num(k['hwR']) + V(0, .02, -.20)) if .3 < float(k['swL']) < .9 else None))][:2]
        if has('cycl', 'steady-state-ride', 'bike'): return [slouch(26), M('knees', 'Knees point outwards', 'knees', 'front', add(1, 1, kn=(.75, 0, 0))), shrug(.05, 1.)]
        if has('elliptical', 'arc-trainer', 'stair', 'versa'): return [M('lean', 'Hanging on the handles', 'back', 'side', add(1, 1, lean=14, bend=14)), knees(.6), shrug(.05, 1.)][:2 if has('versa') else 3]
        if has('sled'): return [back(26, 1.), neck(28, 1.), stiff(.5, 'Legs stay too straight')] if has('push') else [back(26, 1.), neck(28, 1.)]
        if has('ski'): return [back(26, 1.), TEMPO]
        if has('ropes'): return [back(28, 1.), stiff(.35, 'Legs stay too straight'), shrug(.05, 1.)]
        if has('boxing'): return [M('guard', 'Hands drop from the face', 'arms', 'home', each(lambda k, x: [k.update({'h' + s: num(k['h' + s]) + V(0, -.26, .02)}) for s in LR if np.linalg.norm(num(k['h' + s])) < .42])), slouch(22)]
        if has('single-leg-bound'): return [M('knees', 'Knee caves in', 'knees', 'front', add(1, 1, kn=(-.38, 0, 0))), stiff()]
        if has('high-knees', 'bounds', 'sprint') and not has('interval'): return [slouch(24), M('low', 'Knees stay too low', 'knees', 'side', each(lambda k, x: [k.update({'fy' + s: num(k['fy' + s]) * .45}) for s in LR])), TEMPO][:2]
        if has('walk', 'hiking'): return [RUN[0], RUN[1]]
        return RUN
    return [TEMPO]

def shrugs(): return [M('roll', 'Shoulders roll forward', 'shoulders', 'side', add(1, 0, sh=(0, -.012, .045), bend=8)), half('Shoulders rise only a little', 'shoulders', .4), M('neck', 'Head pushes forward', 'neck', 'side', add(1, .2, nod=24))]

def curls(e, has):
    arm = e['spec']['modes'].get('arm', 'fk'); seated = e['spec']['modes'].get('root') in ('sit', 'fix')
    if has('wrist-curl', 'wrist-ext', 'wrist-flex', 'pronation', 'roller'): return [half('Only half of the way', 'wrists', .45), M('lift', 'Forearms lift off the legs', 'elbows', 'side', add(1, 0, eb=24)) if not has('roller') else slouch(24), TEMPO]
    if has('kickback'): return [M('drop', 'Elbow drops', 'elbows', 'side', add(1, .2, u=(0, -1.5, 0))), M('swing', 'Body jerks up', 'back', 'side', add(1, 0, lean=-20)), half('Arm does not straighten', 'elbows', .5)]
    if has('isometric'): return [drift(start=1.), wrists(start=1.), slouch(20)]
    if has('overhead', 'single-arm-tricep-extension'): return [M('wide', 'Elbows flare out', 'elbows', 'front', add(1, .7, u=(.50, 0, 0), el=(.9, 0, 0))) if arm == 'fk' else M('wide', 'Elbows flare out', 'elbows', 'front', put(1, .8, el=(1, .2, .1))), arch(-20, .5, lean=6 if not seated else 13), half('Arms do not straighten', 'elbows', .5)]
    if has('pushdown', 'push-down', 'tricep-ext') and arm == 'fk': return [drift((.05, .1, .75), 'Elbows drift forward', 0.) if False else M('drift', 'Elbows drift forward', 'elbows', 'side', add(0, 1, u=(.0, .1, .75))), M('lean', 'Leaning on the weight', 'torso', 'side', add(1, 0, lean=20, bend=10)), half('Arms do not straighten', 'elbows', .5)]
    if has('tricep-extension'): return [half('Arms do not straighten', 'elbows', .5), shrug(.04, .5), TEMPO]
    if has('preacher', 'spider', 'concentration', 'isometric'): return [half('Only half of the way', 'elbows', .5), wrists() if arm == 'fk' else shrug(.04, .5), TEMPO]
    if arm != 'fk': return [swing(), slouch(22), TEMPO]
    return [swing() if not seated else half('Only half of the way', 'elbows', .5), drift(), wrists()]

def core(e, has, arm):
    m = e['spec']['modes']
    if has('hanging', 'toes-to-bar'): return [half('Legs lift only a little', 'hips', .45, 'side'), M('swing', 'Body swings', 'torso', 'side', add(1, -.8, lean=-17)), M('straight', 'Shoulders sink to the ears', 'shoulders', 'home', add(1, 1, sh=(0, .045, 0)))][:2]
    if has('dip-bar', 'captain', 'parallel'): return [shrug(.05, 1.), half('Legs lift only a little', 'hips', .45, 'side') if not has('hold') else slouch(26), M('swing', 'Body swings', 'torso', 'side', add(1, -.6, lean=-13)) if not has('captain') else M('swing', 'Back leaves the pad', 'back', 'side', add(1, .2, lean=15, bend=6))][:3 if not has('hold') else 2]
    if has('side-plank', 'copenhagen'): return [M('sag', 'Hips drop', 'hips', 'front', share(-.35) if has('copenhagen') else add(1, 1, side=16, pside=-9, haL=0)), M('roll', 'Chest rolls forward', 'torso', 'home', add(1, 1, twist=26)), M('neck', 'Head drops forward', 'neck', 'home', add(1, 1, nod=30))]
    if has('plank', 'body-saw'): return [sag(), pike(), neck(28, 1.)]
    if has('mountain-climber'): return [pike(9), neck(28, 1.), TEMPO]
    if has('bear-crawl'): return [M('pike', 'Hips are too high', 'hips', 'side', each(lambda k, x: k.update(hip=num(k['hip']) + V(0, .13, 0), lean=num(k['lean']) + 12))), neck(28, 1.)]
    if has('bird-dog'): return [M('arch', 'Lower back arches', 'back', 'side', add(1, .3, bend=-20)), M('open', 'Hips roll open', 'hips', 'home', add(1, 0, pside=12)), neck(28, .5)]
    if has('dead-bug', 'hollow', 'lying-straight', 'reverse-crunch', 'bicycle', 'v-up', 'dragon'): return [M('arch', 'Lower back lifts off the floor' if not has('dragon', 'v-up') else 'Lower back arches', 'back', 'side', add(1, .5, bend=-18, lean=4, nod=12)), M('neck', 'Chin is pulled to the chest', 'neck', 'side', add(1, .5, nod=34)), TEMPO]
    if has('twist', 'torso-rotation', 'chop'): return [M('arms', 'Only the arms move', 'torso', 'home', lambda K, w: [k.update(twist=.15 * num(k['twist']), pturn=.15 * num(k['pturn'])) for k in K]), *([] if has('torso-rotation') else [slouch(26, 1.) if not has('russian') else neck(28, 1.)]), TEMPO]
    if has('pallof'): return [M('twist', 'Trunk gives way to the pull', 'torso', 'front', add(1, 0, twist=18, pturn=8)), slouch(22, .8), half('Arms do not straighten', 'elbows', .5)]
    if has('side-bend'): return [M('lean', 'Bending forward as well', 'torso', 'side', add(1, 0, lean=16, bend=12)), M('twist', 'Trunk twists', 'torso', 'home', add(1, 0, twist=22))]
    if has('kneeling-cable'): return [M('hips', 'Hips sit back to pull', 'hips', 'side', add(1, 0, hf=26, kb=26, lean=10)), M('flat', 'Back stays flat', 'back', 'side', each(lambda k, x: k.update(lean=float(k['lean']) + .5 * float(k['bend']), bend=.1 * float(k['bend']))))]
    return [M('neck', 'Pulling on the neck', 'neck', 'side', add(1, .2, nod=34 if not has('decline') else 46)), half('Only half of the way', 'torso', .5, 'side'), TEMPO]

def straps(e, has, arm, legs):
    if has('squat', 'lunge', 'sprinter'): return [knees(.36), M('lean', 'Hanging on the straps', 'torso', 'side', add(1, 0, lean=-15)) if not has('lunge', 'sprinter') else tip(24, 'Torso tips over the front leg'), back(26, .1)]
    if has('hinge'): return [back(32, 0), M('squat', 'Squatting instead of hinging', 'knees', 'side', add(1, 0, lean=-18, drop=.06))]
    if has('hamstring-stretch'): return [M('neck', 'Head lifts off the mat', 'neck', 'side', add(1, 1, nod=30)), half('Not far enough', 'hips', .5, 'side')]
    if has('stretch', 'rotation'): return [slouch(26), TEMPO]
    if has('burpee'): return [neck(28, 1.), TEMPO]
    if has('hamstring-curl', 'hip-press'): return [half('Hips stop too low', 'hips', .5, 'side') if has('press') else M('drop', 'Hips drop', 'hips', 'side', add(1, 0, hf=20, bend=8)), TEMPO]
    if has('side-plank'): return [M('sag', 'Hips drop', 'hips', 'front', add(1, 1, side=16, pside=-9)), M('neck', 'Head drops forward', 'neck', 'home', add(1, 1, nod=30))]
    if has('plank', 'push-up', 'tuck', 'pike', 'climber', 'saw', 'rollout', 'chest-press', 'chest-fly', 'split-fly', 'clock', 'triceps', 'shoulder-press', 'shoulder-single'):
        last = half('Only half of the way', 'hips' if has('tuck', 'pike', 'climber', 'atomic') else 'elbows' if not has('fly', 'rollout', 'saw') else 'shoulders', .5) if not has('plank') else neck(28, 1.)
        return [M('sag', 'Hips sag', 'hips', 'side', add(1, 1, lean=-9, hf=-17)), last, pike(12) if has('plank', 'saw', 'push-up', 'climber') else neck(28, .6)]
    if has('curl'): return [M('drop', 'Elbows drop', 'elbows', 'side', put(.8, .1, el=(.4, -1, -.6)), share(.8)), M('sag', 'Hips sag', 'hips', 'side', add(1, 1, lean=10, bend=3, hf=19)), half('Only half of the way', 'elbows', .5)]
    return [M('sag', 'Hips sag', 'hips', 'side', add(1, 1, lean=11, bend=3, hf=21)), half('Elbows stop too early' if has('row', 'pull') else 'Only half of the way', 'elbows' if has('row', 'pull') else 'shoulders', .5), shrug(.045, .3)]

def mobility(e, has):
    if has('cat-camel'): return [half('Back moves only a little', 'back', .35, 'side'), TEMPO]
    if has('neck-curl', 'neck-extension'): return [M('lift', 'Shoulders lift to help', 'shoulders', 'side', add(1, 0, bend=16 if has('curl') else -14)), half('Head moves only a little', 'neck', .45, 'side'), TEMPO]
    if has('chin-tuck', 'lateral'): return [M('shrug', 'Shoulders lift', 'shoulders', 'front', add(1, .6, sh=(0, .05, 0))), slouch(20), TEMPO]
    if has('balance'): return [M('side', 'Hip drops to the side', 'hips', 'front', add(1, 1, pside=13, side=-15, hip=(.05, -.012, 0))), M('knees', 'Knee caves in', 'knees', 'front', add(1, 1, kn=(-.42, 0, 0), drop=.02))]
    if has('pelvic', 'shoulder-roll', 'ankle-circles', 'hip-rotation'): return [slouch(26), half('Movement is too small', 'hips' if has('pelvic', 'hip') else 'shoulders' if has('shoulder') else 'feet', .4), TEMPO]
    if has('heel-and-toe', 'leg-swings', 'knee-hugs'): return [slouch(26), TEMPO]
    if has('variation-four'): return [M('arch', 'Lower back arches too much', 'back', 'side', add(1, .4, bend=-14, lean=5, nod=10)), bent(40)]
    if has('prone', 'abdominals'): return [M('shrug', 'Shoulders sink to the ears', 'shoulders', 'home', add(1, .3, sh=(0, .05, 0))), M('neck', 'Head is thrown back', 'neck', 'side', add(1, .2, nod=-32))]
    if has('ankle-dorsi'): return [M('heels', 'Heel comes off the floor', 'feet', 'side', add(1, 0, fp=16)), M('knees', 'Knee caves in', 'knees', 'front' if not has('wall') else 'home', add(1, 0, kn=(-.42, 0, 0)))]
    if has('knee-flexion'): return [half('Knee bends only a little', 'knees', .45, 'side'), TEMPO]
    if has('supine-overhead'): return [M('half', 'Arms stop too early', 'shoulders', 'side', each(lambda k, x: k.update(uL=V(.12, .35, 1), uR=V(.12, .35, 1)) if num(k['uL'])[1] > .8 else None)), arch(-18, .4), TEMPO]
    if has('thomas'): return [M('arch', 'Lower back arches', 'back', 'side', add(1, 1, bend=-13, lean=5, nod=12)), half('Leg does not reach down', 'hips', .45, 'side')]
    if has('open-book'): return [M('hips', 'Hips roll back with the chest', 'hips', 'home', each(lambda k, x: k.update(pturn=num(k['pturn']) + 0.5 * num(k['twist'])))), half('Not far enough', 'torso', .55), TEMPO]
    if has('foam-roller'): return [M('neck', 'Head hangs back', 'neck', 'side', add(1, 0, nod=-28)), half('Not far enough', 'torso', .45), TEMPO]
    if has('wall-shoulder'): return [shrug(.05, 1.), half('Not far enough', 'torso', .45), TEMPO]
    if has('wrist'): return [slouch(26, .8), half('Not far enough', 'wrists', .45), TEMPO]
    if has('half-kneeling', 'groin', 'frog', 'switches'): return [slouch(26 if not has('switches') else 13, .8), half('Not far enough', 'hips', .45), TEMPO]
    if has('spiderman', 'worlds', 'mermaid', 'thoracic'): return [slouch(26, .8), half('Not far enough', 'torso', .45), TEMPO]
    return [half('Not far enough', 'torso', .45), TEMPO]
