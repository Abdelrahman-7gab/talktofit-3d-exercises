"""Everything on a bench: presses, flies, pullovers and extensions."""
from lib import *
from body import around
from flow import chest_front
from sets.a_squat import smith, UP_, SIDES_
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
CH = 'ch fd.6 tr.6'; INC = 'ch.9 fd.8 tr.6'
PRESS = (.05, .47, .52, .93)
def over(a, feet, up):
    """A place `up` straight above the shoulders and `feet` towards the feet, on a bench at `a` degrees, in the axes of the trunk."""
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return float(up * s - feet * c), float(up * c + feet * s)
def bar_press(name, m, a=0, gw=.225, low=-.155, top=None, el=(.85, -.55, -.5), prop='bar-heavy', gear=None, th=(-1, 0, 0), floor=None, sec=3.6, keys=None, rack=True, **kw):
    ex(name, m, keys or [dict(bar=top or over(a, .03, .62), el=(1, -.6, -.2)), dict(bar=(low, -.004), el=el)], sec, PRESS, {**lying(a), 'gw': gw, 'th': th, **(floor or {})}, prop=prop, arm='bar', barf='press', gear=gear or (lambda g: g.bench(rack)), **{**LIE(a), **kw})
bar_press('Barbell Bench Press', CH); bar_press('Wide-Grip Barbell Bench Press', 'ch fd.6 tr.4', gw=.272, low=-.13, el=(1, -.3, -.5)); bar_press('Barbell Close Grip Bench Press', 'tr ch.7 fd.5', gw=.115, low=-.19, el=(.45, -1, -.4)); bar_press('Reverse-Grip Barbell Bench Press', 'ch.9 tr.7 fd.7', gw=.150, low=-.20, el=(.08, -1, -.25), th=(1, 0, 0))
bar_press('Barbell Incline Bench Press', INC, 30, low=-.065, top=over(30, .115, .61)); bar_press('Barbell High Incline Bench Press', 'fd ch.8 tr.6', 50, low=.0, top=over(50, .10, .60), gw=.205); bar_press('Decline Barbell Bench Press', 'ch tr.6 fd.4', -18, low=-.18)
SM = lambda g: (g.bench(False), smith(g))
def smith_press(name, m, a=0, y=-.12, **kw):
    th = np.radians(90 - a if a >= 0 else 90 - a); L = .60; z = 0
    # the bar goes straight up: the point above the shoulders follows from the slope
    ex(name, m, [dict(bar=(y, L), el=(1, -.6, -.2)), dict(bar=(y, -.004), el=(.8, -.6, -.5))], 3.6, PRESS, {**lying(a), 'gw': kw.pop('gw', .225), 'th': (-1, 0, 0)}, prop='bar-heavy', arm='bar', barf='press', gear=SM, zbar=True, **{**LIE(a), **kw})
smith_press('Smith Machine Bench Press', CH); smith_press('Smith Machine Close Grip Bench Press', 'tr ch.7 fd.5', y=-.15, gw=.115); smith_press('Smith Machine Incline Bench Press', INC, 30, y=-.08); smith_press('Smith Machine Decline Bench Press', 'ch tr.6 fd.4', -18, y=-.16)
bar_press('JM Press', 'tr ch.5 fd.4', gw=.125, keys=[dict(bar=(-.06, .62), el=(.3, -1, .2)), dict(bar=(.03, .17), el=(.35, -1, .5))])
# on the floor
def on_floor(y=.115): return {'hip': (0, .155, -.40), 'fz': .10, 'fw': .10, 'kn': (.2, 1, 0), 'lean': -90, 'bend': 0, 'nod': 8}
FM = lambda g: g.mat(-1.15, .30)
bar_press('Barbell Floor Press', 'tr ch.9 fd.5', keys=[dict(bar=(-.04, .62), el=(1, -.6, -.2)), dict(bar=(-.165, .27), el=(.75, -.7, -.35))], gw=.20, floor=on_floor(), gear=FM, ground=[('upperL', 'bar', 1, -.004, (1,))])
# dumbbells and kettlebells
IN, NEU = (-1, 0, 0), (-.25, 1, 0)
def db_press(name, m, a=0, th=IN, low=(.235, -.12, .11), top=None, el=(.8, -.6, -.6), prop='dumbbell', floor=None, held='LR', gear=None, keys=None, sec=3.4, **kw):
    ex(name, m, keys or [dict(h=top or (.02, *over(a, .02, .64)), el=(1, -.6, -.2)), dict(h=low, el=el)], sec, PRESS, {**lying(a), 'th': th, **(floor or {})}, prop=prop, held=held, arm='ik', gear=gear or (lambda g: g.bench(False)), **{**LIE(a), **kw})
db_press('Dumbbell Bench Press', CH); db_press('Dumbbell Incline Bench Press', INC, 30, low=(.235, -.09, .11)); db_press('Dumbbell Decline Bench Press', 'ch tr.6 fd.4', -18)
db_press('Neutral-Grip Dumbbell Bench Press', 'ch tr.8 fd.6', th=NEU, low=(.10, -.20, .10), el=(.35, -1, -.6)); db_press('Dumbbell Neutral High Incline Bench Press', 'fd ch.8 tr.6', 50, th=NEU, low=(.12, -.09, .12), top=(.02, *over(50, .09, .60)), el=(.4, -1, -.5))
db_press('Floor Press', 'tr ch.9 fd.5', low=(.21, -.12, .265), el=(.75, -.65, -.3), floor=on_floor(), gear=FM, ground=[('upperL', 'h', 2, -.004, (1,))])
db_press('Dumbbell Single Arm Chest Press', CH + ' co.3', keys=[dict(hL=(.02, -.02, .64), el=(1, -.6, -.2)), dict(hL=(.235, -.12, .11), el=(.8, -.6, -.6))], held='L', floor={'uR': (.55, -1, .25), 'elR': (1, 0, -.4), 'ebR': 100, 'twR': 100}, armR='fk')
db_press('Kettlebell Bench Press', CH, prop='kettlebell-rack', th=(-.8, .6, 0)); db_press('Kettlebell Incline Bench Press', INC, 30, prop='kettlebell-rack', th=(-.8, .6, 0), low=(.22, -.09, .11)); db_press('Kettlebell Floor Press', 'tr ch.9 fd.5', prop='kettlebell-rack', th=(-.8, .6, 0), low=(.20, -.12, .265), el=(.75, -.65, -.3), floor=on_floor(), gear=FM, ground=[('upperL', 'h', 2, -.004, (1,))])
# flies
FLY = [dict(u=(.05, -.04, 1), el=(1, -.15, 0), eb=16, tw=4), dict(u=(1, -.14, -.04), el=(0, -.25, -1), eb=32, tw=4)]
def level(a, v):
    """A direction given for a flat bench that stays the same in the room on a bench at `a` degrees."""
    return v[0], *over(a, -v[1], v[2])
def fly(name, m='ch fd.5 bi.25', a=0, keys=FLY, **kw): ex(name, m, [{**k, 'u': level(a, k['u']), 'el': level(a, k['el'])} for k in keys], 3.8, PRESS, lying(a), **{'prop': 'dumbbell', 'held': 'LR', 'gear': lambda g: g.bench(False), **LIE(a), **kw})
fly('Dumbbell Chest Fly', apart=True); fly('Dumbbell Incline Chest Fly', a=30, apart=True); fly('Dumbbell Decline Chest Fly', a=-18, apart=True); fly('Incline Dumbbell Fly with Twist', a=30, apart=True, keys=[dict(u=(.03, -.05, 1), el=(1, -.15, 0), eb=16, tw=82), FLY[1]])
def cables(y=.22, bench=True, x=1.10, z=None):
    def g_(g):
        bench and g.bench(False); z_ = g.at('shoulderR')[2] if z is None else z
        for s, k in SIDES_: p = g.side_tower(s * x, y, z_); g.cable(p, g.d_handle(k, p))
    return g_
fly('Cable Bench Chest Fly', prop=None, held=None, rig='grip', gear=cables())
for n, m, a in (('Cable Bench Press', CH, 0), ('Cable Incline Bench Press', INC, 30), ('Cable Decline Bench Press', 'ch tr.6 fd.4', -18)): db_press(n, m, a, prop=None, held=None, rig='grip', gear=cables())
# pullovers
PO = [dict(h=(-.10, .02, .62)), dict(h=(-.10, .62, -.02))]
ex('Barbell Pullover', 'la ch.8 tr.4', PO, 3.8, PRESS, {**lying(0), 'th': (-1, 0, 0), 'el': (1, .2, -.2)}, prop='bar-light', arm='ik', gear=lambda g: g.bench(False), **LIE())
ex('Dumbbell Pullover', 'la ch.8 tr.4', [dict(h=(-.118, .02, .62)), dict(h=(-.118, .60, -.04))], 3.8, PRESS, {**lying(0), 'th': (-1, 0, 0), 'el': (1, .2, -.2)}, prop='cup-dumbbell', held='R', arm='ik', gear=lambda g: g.bench(False), **LIE())
ex('Front Raise and Pullover', 'la ch.7 fd.7', [dict(h=(-.03, -.60, .16)), dict(h=(-.03, .02, .62)), dict(h=(-.03, .60, -.02))], 5.2, [(0, 0), (.04, 0), (.28, 1), (.48, 2), (.54, 2), (.74, 1), (.97, 0), (1, 0)], {**lying(0), 'th': (-1, 0, 0), 'el': (1, .1, -.3)}, prop='bar-light', arm='ik', gear=lambda g: g.bench(False), **LIE())
def pull_band(g): g.mat(-1.2, .3); p = V(0, .12, -2.0); g.beam([0, 0, -2.04], [0, 1.2, -2.04], .07); g.box([0, .02, -2.0], [.5, .04, .4]); [g.stretch(p, lambda i, k=k: g.grip(k, i), .024) for k in 'LR']
ex('Band Pullover', 'la co.4 tr.4', [dict(u=(.0, 1, .02), el=(1, .2, -.4)), dict(u=(.06, -.85, .50), el=(1, .2, -.3))], 3.6, REP, {**lying(0), **on_floor(), 'eb': 12, 'tw': 90}, rig='grip', gear=pull_band, **LIE())
# elbows
def skull(name, tw, prop, a=0, held=None, u=(.0, .20, 1), eb=104, **kw): ex(name, 'tr', [dict(eb=8), dict(eb=eb)], 3.4, PRESS, {**lying(a), 'u': u, 'el': (.10, -1, .1), 'tw': tw}, prop=prop, held=held, gear=lambda g: g.bench(False), **{**LIE(a), **kw})
skull('Barbell Skullcrusher', 172, 'bar-light'); skull('EZ Bar Skullcrusher', 158, 'ez'); skull('Dumbbell Skullcrusher', 90, 'dumbbell', held='LR', eb=112); skull('Dumbbell Decline Skullcrusher', 90, 'dumbbell', -18, held='LR', eb=112)
def tate_arm(f, k, sd, sh, p, A):
    """h: how far the fist is from the midline (in metres, whatever the width of the shoulders), then up and forward from the shoulder.
    The dumbbells are 24 cm long and stay side by side: their heads may touch and no more, so neither hand can go past the middle."""
    out, up, fwd = p['h' + k]; th = p['th' + k]; low = chest_front(f.b, up * f.S) + .122      # the chest stops the dumbbells, which is sooner on a chest that is deep for its height
    at = sh + A @ V(0, up * f.S, max(fwd * f.S, low)); at[0] = sd * out
    return at, around(k, unit(A @ V(sd * th[0], th[1], th[2])), f.b), unit(A @ (V(*p['el' + k]) * V(sd, 1, 1)))
ex('Tate Press', 'tr ch.4', [dict(h=(.126, -.02, .60), th=(-1, 0, 0), el=(1, -.3, 0)), dict(h=(.152, -.09, .325), th=(-.82, 0, -.57), el=(1, -.25, -.15))], 3.4, PRESS, lying(0), prop='dumbbell', held='LR', arm='own', own_arm=tate_arm, asis=True, touch=True, gear=lambda g: g.bench(False), **LIE())
