"""How an exercise is written down, and the equipment that is held."""
import re
import numpy as np
import shapes
from flow import Flow, rep, mirror, REP, LOWER, TRAY, DIAMOND, BALL, FISTS, ENDS, BELL
from body import V, X, Y, Z, unit, pitch, yaw, roll, rot

ALL = []
SHORT = dict(q='Quads', g='Glutes', h='Hamstrings', ad='Adductors', ab='Abductors', ca='Calves', ti='Tibialis', hf='Hip Flexors', ch='Chest', fd='Front Delts', sd='Side Delts', rd='Rear Delts', tr='Triceps', bi='Biceps',
             fa='Forearms', la='Lats', ub='Upper Back', tp='Traps', lb='Lower Back', co='Core', ob='Obliques', ne='Neck')
def muscles(text):
    """'q g.85 h.4' -> [('Quads', 1), ('Glutes', .85), ('Hamstrings', .4)]"""
    out = []
    for w in text.split(): m = re.fullmatch(r'([a-z]+)([\d.]*)', w); out.append((SHORT[m[1]], float(m[2] or 1)))
    return out
slug = lambda name: re.sub(r'[^a-z0-9]+', '-', name.lower().replace('’', '').replace("'", '')).strip('-')

G = lambda name, R=None, t=(0, 0, 0): (lambda: shapes.load('gym-held-' + name, R, t))      # from gym3d
def K(out, across=(1, 0, 0), at=(0, 0, 0)):
    """Kettlebell with its handle through `at` along `across`, the ball in direction `out`."""
    o = unit(V(*out)); a = V(*across); a = unit(a - o * (a @ o)); return G('kettlebell', np.stack([a, -o, np.cross(a, -o)], 1), at)
UPRIGHT = np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.]])
HELD = {
    **{n: G(n) for n in ('bar', 'bar-heavy', 'bar-light', 'bar-empty', 'bar-small', 'dumbbell', 'dumbbell-small', 'trapbar')},
    'kettlebell': K((0, 1, 0)), 'kettlebell-rack': K((0, -.55, -1)), 'kettlebell-down': K((0, -1, 0)), 'kettlebell-up': K((0, 1, 0)),
    'swing-bell-R': K((0, 1, 0), at=(-.042, 0, 0)), 'swing-bell-L': K((0, 1, 0), at=(.042, 0, 0)),
    'goblet-dumbbell': G('dumbbell', UPRIGHT, (0, -.055, 0)), **{n: G('dumbbell', *a.place(UPRIGHT, (0, -.079, 0))) for n, a in (('tray-dumbbell', TRAY), ('diamond-dumbbell', DIAMOND))},
    'goblet-kettlebell': K((0, -1, 0), at=(0, .035, 0)), 'goblet-kettlebell-up': K((0, 1, 0), at=(0, -.075, 0)),
    'plate-turn': G('plate', None, (-.185, 0, 0)), 'pinch-plate': G('plate', None, (0, .215, 0)), 'plate-front': G('plate'), 'plate-flat': G('plate', [[1, 0, 0], [0, 0, 1], [0, -1, 0]]), 'plate-side': G('plate', [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]),
    'backpack': lambda: shapes.make(lambda m: (shapes.rounded_box(m, [0, -.27, 0], [.30, .40, .17], .06, 0x46617F), shapes.rounded_box(m, [0, -.33, .095], [.22, .20, .05], .025, 0x3A516B), shapes.tube(m, [-.05, -.07, 0], [-.05, 0, 0], .010, 0x2B2F36), shapes.tube(m, [.05, -.07, 0], [.05, 0, 0], .010, 0x2B2F36), shapes.tube(m, [-.10, 0, 0], [.10, 0, 0], .012, 0x2B2F36))),
    'ez': G('ez', [[1, 0, 0], [0, 0, 1], [0, -1, 0]]), 'cambered': lambda: shapes.make(lambda m: shapes.cambered(m)),
    'medball': lambda: shapes.make(lambda m: shapes.ball(m, [0, 0, 0], .15, 0x4A5560)), 'stick': lambda: shapes.make(lambda m: shapes.tube(m, [-.75, 0, 0], [.75, 0, 0], .012, 0xC9A67B)),
}

def ex(name, muscle, keys, seconds=3.4, times=None, base=None, rig=None, camera=(.9, .24, 1), prop=None, held=None, gear=None, bar=(0, 0, 0), id=None, flow=False, **modes):
    """keys: key poses. times: [(time, key)] or REP / LOWER for there and back. held: 'LR', 'L' or 'R' for equipment in the hand, None for a bar in the middle of both.
    gear(g): extra equipment. Everything else sets the modes of the engine."""
    if times is None: times = [j / len(keys) for j in range(len(keys))] if flow else REP
    if isinstance(times, tuple) and len(times) == 4 and not isinstance(times[0], tuple): times = rep(times)
    if rig is None: rig = 'palm-bend' if 'flat' in (modes.get('arm'), modes.get('armL'), modes.get('armR')) else 'grip' if prop or modes.get('arm') in ('bar', 'hang') else 'palm'
    ALL.append(dict(id=id or slug(name), name=name, muscles=muscles(muscle), seconds=seconds, rig=rig, camera=camera, prop=prop, held=held, gear=gear, bar=bar,
                    spec=dict(base=base or {}, keys=keys, times=times, flow=flow, modes=modes)))

def fit(name, keys, base=None, **kw):
    """The same exercise with other equipment: takes the place of the one with this name and keeps what is not given again."""
    i = next(j for j, e in enumerate(ALL) if e['name'] == name); old = ALL[i]; n = len(ALL); m = kw.pop('muscle', None)
    ex(name, m or 'q', keys, kw.pop('seconds', old['seconds']), kw.pop('times', old['spec']['times']), base, **{'camera': old['camera'], 'rig': 'grip', 'flow': old['spec']['flow'], 'id': old['id'], **kw}); new = ALL.pop()
    new.update(set=old['set'], **({} if m else {'muscles': old['muscles']})); ALL[i] = new

# --- common holds, all as (out, up, forward)
HANG = dict(u=(.14, -1, .02), el=(.3, 0, -1), eb=9, tw=88)                                   # weights by the side
LOOSE = dict(u=(.24, -1, .05), el=(.3, 0, -1), eb=14, tw=72)                                 # empty hands
FRONT = dict(u=(.06, 0, 1), el=(.9, -.5, 0), eb=8, tw=95)                                    # arms straight ahead
SHOULDERS = dict(u=(.20, -.62, .80), el=(.2, -1, .1), eb=141, tw=92)                           # dumbbells on the shoulders
def both(prop, arm, **kw): return dict(prop=prop, held='R', arm='own', own_arm=arm, **{'rig': 'palm-wrap', **kw})      # both hands hold one thing that turns with them
CUPPED = both('tray-dumbbell', TRAY); CHALICE = dict(h=(0, .05, .19), th=(0, 1, .08), el=(1, -1, -.3))      # at the upper chest, the elbows under the hands
def back_bar(y=0, z=0, gw=.20): return dict(bar=(y, z), gw=gw, th=(-1, 0, 0), el=(.25, -1, -.55))
def front_bar(gw=.122): return dict(bar=(.0, 0), gw=gw, th=(-1, 0, 0), el=(.22, -1, .3))
GOBLET = dict(h=(-.130, -.13, .20), th=(.1, 1, .15), el=(.55, -1, -.1))                       # both hands in front of the chest: arm='ik', af='c'
HIPS = dict(u=(.804, -.516, -.297), el=(1, 0, -.5), eb=121, tw=40)                                 # hands on the hips
HEAD = dict(hd=(.120, .142, .0), el=(1, -.25, .50))                                          # hands on the sides of the head, in the axes of the head
CHEST = dict(h=(0, -.19, .31), th=(0, 1, .25), el=(1, -.5, 0)); CLASP = dict(arm='own', own_arm=FISTS, rig='grip')      # the fists together in front of the chest
READY = dict(u=(.25, -1, .10), el=(.25, -.5, -1), eb=118, tw=150)                          # open hands in front of the shoulders, to catch the body
ALT = [(0, 0), (.03, 0), (.24, 1), (.28, 1), (.48, 0), (.53, 0), (.74, 2), (.78, 2), (.98, 0), (1, 0)]
def alt(a, b): return [a, b, mirror({**b})]
HOLD = [(0, 0), (.5, 1), (1, 0)]

# --- lying on the back with the feet on the floor. The upper back stays where it is
BRIDGE = dict(u=(.34, -.015, 1), el=(1, 0, -.1), eb=10, tw=175, pin=(0, .042, -1.03), fw=.062, fo=5, kn=(.06, 1, 0))
ONBACK = dict(root='pin', at='back', axes=(0, 1, 1), camera=(1, .22, .5))
def up_(t, **m): return dict(lean=-90 - t, bend=.22 * t, nod=5 + .6 * t, **m)
def down_(t, **m): return up_(t, u=(.30, -.123 + .0012 * t, 1), **m)       # with the palms flat on the floor
PALMS = dict(el=(1, 0, -.1), eb=8, tw=80)
# on hands and knees
QUAD = dict(lean=90, hf=90, kb=90, ap=62, ha=1, h=(.185, 0, .50), el=(.5, 0, -1), hy=0, pin=(0, .056, 0), nod=-10)
FOURS = dict(root='pin', at='kneeR', axes=(0, 1, 1), leg='fk', arm='flat', camera=(1, .25, .45))
# on the left side of the picture's body: head to -x, face to the camera
SIDELIE = dict(pside=90, uL=(.07, 1, .18), elL=(.2, .3, 1), ebL=112, twL=90, uR=(-.05, -1, .28), elR=(.6, 0, -1), ebR=30, twR=80, sideR=0)

# --- on a bench, head to the back. Directions are those of the trunk: up is towards the head
def lying(a=0, y=.53, **m):
    """a: slope of the back in degrees, up (+) or down (-)."""
    if a < 0: return dict(lean=-90 + a, hip=(0, .66, 0), hf=96 - a, kb=100, ha=6, nod=6, **m)
    return dict(lean=-90 + a, hip=(0, y, -.40), fw=.135, fo=18, fz=.03 if a < 30 else .0, kn=(.35, .8, .8), nod=6 if a < 30 else 10, bend=-3, **m)
def LIE(a=0): return dict(root='fix', af='c', camera=(1, .3, .7), **(dict(leg='fk', lf='w') if a < 0 else {}))
SITTING = dict(hip=(0, .55, -.30), lean=-6, fw=.12, fo=14, fz=.12, kn=(.3, .4, 1))
