"""Chest machines and cables, shoulder presses and raises."""
from lib import *
from sets.a_squat import smith, UP_, SIDES_
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
CH = 'ch fd.6 tr.6'; SP = 'fd sd.7 tr.7 tp.3'
IN, NEU = (-1, 0, 0), (0, 0, -1)
# --- seats
def seat_back(g, foot=True, high=.70, tower=True):
    """Seat and back rest under a sitting body."""
    if g.piece: a, c = g.rest_on(); return a - unit(g.M[0][1][:, :3] @ Z * V(0, 1, 1)) * .11, c
    n = unit(g.M[0][1][:, :3] @ Z * V(0, 1, 1)); h = g.at('hips'); c = g.pad(('pelvis', 'thigh'), UP_, (.38, .38, .08), centre=h * V(0, 1, 1) + V(0, 0, .09)); b = g.pad(('chest',), n, (.32, high, .08), centre=g.at('waist') + g.M[0][1][:, :3] @ Y * .18); t = np.cross(X, n); a = b - n * .11
    g.beam([0, .03, c[2]], [0, c[1] - .07, c[2]], .07); e = a - t * .30; g.beam([0, c[1] - .10, c[2]], [0, c[1] - .10, e[2] - .02], .05); g.beam([0, c[1] - .12, e[2] - .02], e + t * .06, .05); g.beam(a - t * .28, a + t * .30, .06); g.box([0, .03, c[2] - .05], [.07, .06, .95]); g.box([0, .03, c[2] + .30], [.30, .06, .07]); g.box([0, .03, c[2] - .5], [.5, .06, .07]); return a, c
def sit_machine(axle, x=.40, plates=False, stack=True):
    """Handles on levers. axle: (up, forward) from the middle of the shoulders at rest."""
    def g_(g):
        a, c = seat_back(g); m = (g.at('shoulderL') + g.at('shoulderR')) / 2; ax = V(0, *(m[1:] + np.array(axle) * g.S)); zb = c[2] - .52
        for s, k in SIDES_:
            g.handle(k); f = lambda i, k=k, s=s: V(s * x, *g.grip(k, i)[1:]); g.move(1, .045, .045, FRAME, lambda i, s=s: V(s * x, *ax[1:]), f); g.rod(f, lambda i, k=k: g.grip(k, i), .013); g.beam([s * x, 0, ax[2]], [s * x, ax[1] + .05, ax[2]], .055); g.box([s * x, .03, (ax[2] + c[2]) / 2], [.06, .05, abs(ax[2] - c[2]) + .7]); g.tube([s * x - .03, ax[1], ax[2]], [s * x + .03, ax[1], ax[2]], .035, DARK)
            if plates: q = lambda i, f=f, ax=ax, s=s: f(i) * .75 + V(s * x, *ax[1:]) * .25; g.move(0, .38, .38, RUBBER, lambda i, q=q, s=s: q(i) + V(s * .05, 0, 0), lambda i, q=q, s=s: q(i) + V(s * .10, 0, 0)); g.rod(lambda i, q=q: q(i), lambda i, q=q, s=s: q(i) + V(s * .16, 0, 0), .022)
        g.beam([-x, .08, ax[2]], [x, .08, ax[2]], .05); g.beam([-x, ax[1], ax[2]], [x, ax[1], ax[2]], .05) if ax[1] > m[1] + .3 else 0
        if stack and not plates: g.tower(min(ax[2], c[2] - .30) - .22, .5, height=1.7)
    return g_
SIT = dict(SITTING); MK = dict(root='fix', arm='ik', rig='grip', camera=(.9, .24, .9))
def mpress(name, m, start, end, th=IN, el=(.9, -.7, -.3), axle=(.55, .05), base={}, sec=3.4, **kw): ex(name, m, [dict(h=start), dict(h=end)], sec, REP, {**SIT, 'th': th, 'el': el, **base}, **{**MK, 'gear': sit_machine(axle, **kw.pop('mk', {})), **kw})
mpress('Machine Chest Press', CH, (.17, -.12, .15), (.02, -.10, .60)); mpress('Incline Machine Chest Press', 'ch.9 fd.8 tr.6', (.16, -.06, .15), (.02, .26, .55), base=dict(lean=-22), axle=(-.75, -.12)); mpress('Decline Machine Chest Press', 'ch tr.7 fd.4', (.16, -.20, .15), (.02, -.36, .50), axle=(.6, .0))
def one_side(g): sit_machine((-.75, -.12), plates=True)(g)
ex('Lever Incline Single Arm Chest Press', 'ch.9 fd.8 tr.6 co.3', [dict(hL=(.16, -.06, .15)), dict(hL=(.02, .26, .55))], 3.4, REP, {**SIT, 'lean': -22, 'h': (.16, -.06, .15), 'th': IN, 'el': (.9, -.7, -.3)}, gear=one_side, **MK)
def lying_lever(g):
    c = g.bench(False); ax = V(0, .75, c[2] - .85)
    for s, k in SIDES_: x = .44; g.handle(k); f = lambda i, k=k, s=s: V(s * x, *g.grip(k, i)[1:]); g.move(1, .05, .05, FRAME, lambda i, s=s: V(s * x, *ax[1:]), f); g.rod(f, lambda i, k=k: g.grip(k, i), .013); g.beam([s * x, 0, ax[2]], [s * x, ax[1] + .04, ax[2]], .06); q = lambda i, f=f, s=s: f(i) * .7 + V(s * x, *ax[1:]) * .3; g.move(0, .42, .42, RUBBER, lambda i, q=q, s=s: q(i) + V(s * .05, 0, 0), lambda i, q=q, s=s: q(i) + V(s * .11, 0, 0)); g.box([s * x, .03, ax[2] + .3], [.07, .06, .9])
    g.beam([-.44, .08, ax[2]], [.44, .08, ax[2]], .05); g.box([0, .03, ax[2] + .2], [.07, .06, .6])
ex('Lever Lying Chest Press Plate Loaded', CH, [dict(h=(.02, -.08, .63), el=(1, -.6, -.2)), dict(h=(.17, -.13, .16), el=(.8, -.6, -.6))], 3.6, (.05, .47, .52, .93), {**lying(0), 'th': IN}, arm='ik', rig='grip', gear=lying_lever, **LIE())
def pec(g):
    a, c = seat_back(g); m = (g.at('shoulderL') + g.at('shoulderR')) / 2; y = m[1] + .62
    for s, k in SIDES_: ax = V(s * .15, y, m[2] - .02); g.handle(k); f = lambda i, k=k: V(g.grip(k, i)[0], y, g.grip(k, i)[2]); g.move(1, .05, .05, FRAME, lambda i, ax=ax: ax, f); g.move(1, .04, .04, FRAME, f, lambda i, k=k: g.grip(k, i)); g.tube(ax - Y * .05, ax + Y * .05, .04, DARK)
    g.beam([-.30, y + .06, m[2] - .04], [.30, y + .06, m[2] - .04], .07); g.beam([0, y + .06, m[2] - .04], [0, y + .06, m[2] - .55], .07); g.beam([0, 0, m[2] - .55], [0, y + .08, m[2] - .55], .08); g.tower(m[2] - .62, .5, height=1.7)
ex('Machine Pec Fly', 'ch fd.5', [dict(u=(1, -.10, -.06)), dict(u=(.08, -.06, 1))], 3.4, REP, {**SIT, 'el': (.0, -1, -.5), 'eb': 24, 'tw': 40}, root='fix', rig='grip', gear=pec, camera=(.8, .3, 1))
ex('Reverse Pec Deck', 'rd ub.7 tp.4', [dict(u=(.06, -.06, 1)), dict(u=(1, -.04, -.18))], 3.4, REP, {**SIT, 'hip': (0, .55, -.30), 'lean': 4, 'el': (.8, -.6, -.2), 'eb': 16, 'tw': 95}, root='fix', rig='grip', gear=lambda g: reverse_pec(g), camera=(.8, .3, 1))
def reverse_pec(g):
    n = V(0, .07, -1); c = g.pad(('chest',), n, (.28, .42, .08)); h = g.pad(('pelvis', 'thigh'), UP_, (.36, .34, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .04)); g.beam([0, .03, h[2]], [0, h[1] - .07, h[2]], .07); g.beam([0, .03, c[2] + .12], [0, c[1], c[2] + .10], .07); g.box([0, .03, (h[2] + c[2]) / 2], [.07, .06, .9]); m = (g.at('shoulderL') + g.at('shoulderR')) / 2; y = m[1] + .62
    for s, k in SIDES_: ax = V(s * .15, y, m[2] - .02); g.handle(k); f = lambda i, k=k: V(g.grip(k, i)[0], y, g.grip(k, i)[2]); g.move(1, .05, .05, FRAME, lambda i, ax=ax: ax, f); g.move(1, .04, .04, FRAME, f, lambda i, k=k: g.grip(k, i)); g.tube(ax - Y * .05, ax + Y * .05, .04, DARK)
    z = c[2] + .55; g.beam([-.30, y + .06, m[2]], [.30, y + .06, m[2]], .07); g.beam([0, y + .06, m[2]], [0, y + .06, z], .07); g.beam([0, 0, z], [0, y + .08, z], .08); g.box([0, .03, z - .3], [.07, .06, .7]); g.tower(z + .08, .5, back=1, height=1.7)
# --- standing cables
SPLIT = dict(fw=.062, fo=8, fzR=.22, fzL=-.24, fpL=26, kn=(.12, 0, 1), drop=.030)
def two(y, x=1.12, dz=-.10, cross=False):
    def g_(g):
        z = g.at('shoulderR')[2] + dz
        for s, k in SIDES_: p = g.side_tower(s * x, y, z); g.cable(p, g.d_handle(k, p))
    return g_
CFLY = lambda a, b: [dict(u=a, el=(.0, -.8, -.9), eb=28, tw=20), dict(u=b, el=(1, -.3, -.3), eb=16, tw=20)]
CK = dict(root='high', rig='grip', camera=(.7, .25, 1))
ex('Cable Pec Fly', 'ch fd.5', CFLY((1, .02, .02), (.03, -.12, 1)), 3.4, REP, {**SPLIT, 'lean': 8}, gear=two(1.45), **CK); ex('Cable High-to-Low Fly', 'ch fd.4', CFLY((1, .28, .10), (.02, -.75, .75)), 3.4, REP, {**SPLIT, 'lean': 14}, gear=two(2.0), **CK); ex('Cable Low-to-High Fly', 'ch.9 fd.8', [dict(u=(.75, -.80, -.02), el=(.2, -.3, -1), eb=24, tw=10), dict(u=(.02, .22, 1), el=(1, -.4, 0), eb=16, tw=10)], 3.4, REP, {**SPLIT, 'lean': 4}, gear=two(.25), **CK)
def one(y, side='L', x=1.12, dz=-.10): return lambda g: (lambda p: g.cable(p, g.d_handle(side, p)))(g.side_tower((-1 if side == 'L' else 1) * x, y, g.at('shoulderR')[2] + dz))
ex('Single-Arm Cable Fly', 'ch fd.5 co.3', [dict(uL=(1, .02, .02), elL=(0, -.8, -.9), ebL=28, twL=20), dict(uL=(-.06, -.10, 1), elL=(1, -.3, -.3), ebL=16, twL=20)], 3.4, REP, {**SPLIT, 'lean': 6, 'uR': HIPS['u'], 'elR': HIPS['el'], 'ebR': 92, 'twR': 120}, gear=one(1.40), **CK)
def behind(y, dx=.24): 
    def g_(g):
        p = g.tower(g.at('hips')[2] - 1.05, y, height=2.15); m = p
        for s, k in SIDES_: q = p + V(s * dx, 0, .0); g.box([s * dx, y, p[2] - .02], [.05, .07, .06], DARK); g.cable(q, g.d_handle(k, q))
        g.box([0, y, p[2] - .05], [2 * dx, .04, .04])
    return g_
ex('Cable Chest Press', CH, [dict(h=(.16, -.12, .10)), dict(h=(-.02, -.08, .62))], 3.2, REP, {**SPLIT, 'lean': 10, 'th': IN, 'el': (.9, -.5, -.4)}, root='high', arm='ik', rig='grip', gear=behind(1.32), camera=(.9, .24, .9))
ex('Cable Standing Single Arm Chest Press', CH + ' co.4', [dict(hL=(.14, -.12, .06), twist=-10), dict(hL=(.0, -.06, .62), twist=8)], 3.2, REP, {**SPLIT, 'lean': 8, 'th': IN, 'elL': (.9, -.5, -.4), 'uR': HIPS['u'], 'elR': HIPS['el'], 'ebR': 92, 'twR': 120}, root='high', armL='ik', rig='grip', gear=lambda g: (lambda p: g.cable(p, g.d_handle('L', p)))(g.tower(g.at('hips')[2] - 1.05, 1.32, x=-.24)), camera=(-.9, .24, .9))
# --- overhead presses
STAND = dict(fw=.085, fo=10, drop=.004, lean=0)
OHP = [dict(bar=(.03, .040), el=(.35, -1, .45)), dict(bar=(.60, -.02), el=(1, -.4, .3), sh=(-.004, .03, 0), lean=1)]
def bar_ohp(name, m=SP, base={}, keys=OHP, prop='bar', sec=3.4, gear=None, **kw): ex(name, m, keys, sec, REP, {**STAND, 'th': IN, 'gw': .152, **base}, prop=prop, **{'arm': 'bar', 'barf': 'front2', 'rig': 'overhead', 'gear': gear, 'load': .2, **kw})
bar_ohp('Barbell Overhead Press')
SITP = {**SITTING, 'hip': (0, .55, -.25), 'lean': -5}; PB = lambda g: seat_back(g, high=.60)
bar_ohp('Seated Barbell Military Press', base=SITP, root='fix', gear=PB); bar_ohp('Z Press', SP + ' co.6', base=dict(hip=(0, .105, 0), lean=0, hf=90, kb=5, ha=14, ap=-8), root='fix', leg='fk', lf='w', gear=lambda g: g.mat(-.4, 1.1))
bar_ohp('Smith Machine Seated Overhead Press', base=SITP, root='fix', gear=lambda g: (PB(g), smith(g)), keys=[dict(bar=(.03, .055), el=(.35, -1, .45)), dict(bar=(.60, .055), el=(1, -.4, .3), sh=(-.004, .03, 0))], prop='bar-heavy')
NECK = [dict(bar=(.02, -.005), el=(.6, -1, -.1)), dict(bar=(.62, .02), el=(1, -.4, .1), sh=(-.004, .03, 0))]
bar_ohp('Behind-the-Neck Press', keys=NECK, base=dict(gw=.215), barf='back2'); bar_ohp('Bradford Press', keys=[dict(bar=(.03, .040), el=(.35, -1, .45)), dict(bar=(.36, -.04), el=(.8, -.8, .2)), dict(bar=(.06, -.215), el=(.8, -1, -.1)), dict(bar=(.36, -.09), el=(.8, -.8, .1))], base=dict(gw=.20), sec=1, prop='bar-light'); e_ = ALL[-1]; e_['seconds'] = 4.4; e_['spec'].update(times=[0, .25, .5, .75], flow=True)
DBO = [dict(h=(.145, .10, .07), el=(.75, -1, .25)), dict(h=(-.01, .64, -.01), el=(1, -.4, .3), sh=(-.004, .03, 0))]; NEO = [dict(h=(.05, .06, .17), el=(.15, -1, .5)), dict(h=(-.01, .64, .0), el=(.7, -.4, .8), sh=(-.004, .03, 0))]
def db_ohp(name, m=SP, keys=DBO, th=IN, base={}, prop='dumbbell', held='LR', sec=3.2, **kw): ex(name, m, keys, sec, REP, {**STAND, 'th': th, **base}, prop=prop, held=held, **{'arm': 'ik', 'rig': 'overhead', 'load': .15, **kw})
db_ohp('Standing Dumbbell Overhead Press'); db_ohp('Dumbbell Seated Overhead Press', base=SITP, root='fix', gear=PB); db_ohp('Standing Neutral Grip Dumbbell Overhead Press', keys=NEO, th=NEU)
def onearm(keys): return [{n + 'L': v for n, v in k.items()} for k in keys]
REST = dict(uR=(.30, -1, .06), elR=(.4, 0, -1), ebR=16, twR=80)
db_ohp('Single-Arm Dumbbell Overhead Press', SP + ' ob.3', keys=onearm(DBO), base=REST, held='L', arm='fk', armL='ik'); db_ohp('Dumbbell Single Arm Neutral Overhead Press', SP + ' ob.3', keys=onearm(NEO), th=NEU, base=REST, held='L', arm='fk', armL='ik')
lo, hi = DBO; both = lambda l, r: {**{n + 'L': v for n, v in l.items()}, **{n + 'R': v for n, v in r.items()}}; lo = {**lo, 'sh': (0, 0, 0)}
db_ohp('Standing Alternating Dumbbell Overhead Press', keys=[both(lo, lo), both(hi, lo), both(lo, hi)], sec=5.4); ALL[-1]['spec']['times'] = ALT
KBO = [dict(h=(.06, .03, .17), el=(.25, -1, .3), th=(-.7, .1, -.7)), dict(h=(.0, .63, .0), el=(1, -.4, .3), th=(-.9, 0, -.45), sh=(-.004, .03, 0))]
db_ohp('Two Arm Kettlebell Military Press', keys=KBO, prop='kettlebell-rack'); db_ohp('Kettlebell Seated Overhead Press', keys=KBO, prop='kettlebell-rack', base=SITP, root='fix', gear=PB)
db_ohp('Single Arm Kettlebell Military Press to Side', SP + ' ob.4', keys=onearm([KBO[0], dict(h=(.22, .58, .0), el=(1, -.7, .2), th=(-.9, 0, -.45), sh=(-.004, .03, 0))]), prop='kettlebell-rack', base=REST, held='L', arm='fk', armL='ik')
ex('Arnold Press', SP, [dict(h=(-.03, .02, .20), th=(1, .1, .1), el=(.25, -1, .2)), dict(h=(.13, .20, .10), th=(.1, .1, -1), el=(.8, -1, .4)), dict(h=(-.01, .64, -.01), th=(-1, 0, -.15), el=(1, -.4, .3), sh=(-.004, .03, 0))], 3.8, [(0, 0), (.04, 0), (.24, 1), (.46, 2), (.52, 2), (.74, 1), (.96, 0), (1, 0)], STAND, prop='dumbbell', held='LR', arm='ik', rig='overhead', load=.15)
ALL[-1]['spec'].update(flow=True, times=[0, .22, .48, .76], keys=ALL[-1]['spec']['keys'] + [ALL[-1]['spec']['keys'][1]])
# with the legs
def push(name, keys, prop, **kw): ex(name, 'fd sd.8 tr.8 q.6 g.5', keys, 3.4, [(0, 0), (.05, 0), (.20, 1), (.23, 1), (.40, 2), (.60, 2), (.88, 0), (1, 0)], {**STAND, 'th': IN, **kw.pop('base', {})}, prop=prop, rig='overhead', load=.2, **kw)
push('Dumbbell Push Press', [DBO[0], {**DBO[0], 'drop': .075, 'lean': 4}, {**DBO[1]}], 'dumbbell', held='LR', arm='ik'); push('Kettlebell Push Press', [KBO[0], {**KBO[0], 'drop': .075, 'lean': 4}, {**KBO[1]}], 'kettlebell-rack', held='LR', arm='ik')
# machines, cables and bands overhead
mpress('Selectorized Overhead Press Machine', SP, (.13, .10, .06), (.03, .58, .04), axle=(.12, -.62)); mpress('Machine Plate Loaded Front Military Press', SP, (.13, .10, .08), (.03, .58, .06), axle=(.15, -.62), mk=dict(plates=True)); [e['spec']['base'].update(sh=(0, .012, 0)) or e.update(rig='overhead') for e in ALL[-2:]]
def low_two(y=.18, x=.55): return lambda g: [(lambda p, k: g.cable(p, g.d_handle(k, p)))(g.side_tower(s * x, y, g.at('hips')[2] - .05, stack=True), k) for s, k in SIDES_]
ex('Cable Overhead Press', SP, DBO, 3.4, REP, {**STAND, 'th': IN}, arm='ik', rig='overhead', gear=low_two(x=1.0))
def under(g):
    for s, k in SIDES_: g.wrap(g.underfoot(k), lambda i, k=k: g.grip(k, i), V(s, 0, .25)); g.handle(k)
ex('Band Overhead Press', SP, DBO, 3.4, REP, {**STAND, 'th': IN}, arm='ik', rig='overhead', gear=under)
def smith_side(g): PB(g); smith(g, z=g.grip('L', 0)[2])
