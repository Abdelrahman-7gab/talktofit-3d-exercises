"""Walking, running, machines for the heart, ropes, sleds, boxing and swimming."""
from lib import *
import numpy as np
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
from shapes import lathe
pi2 = 2 * np.pi; sin = lambda x: float(np.sin(pi2 * x)); cos = lambda x: float(np.cos(pi2 * x)); mix = lambda a, b, t: a + (b - a) * t; soft = lambda t: t * t * (3 - 2 * t)
def cycle(name, m, f, sec, N=16, base={}, **kw):
    """f(phase) gives the pose; one loop is one full cycle of both sides."""
    ex(name, m, [f(j / N) for j in range(N)], sec, None, base, **{'flow': True, 'root': 'high', 'fast': 95, 'camera': (1, .16, .7), **kw})
def track(p, pts):
    """Smooth value through (phase, value) points round the cycle."""
    p = p % 1; n = len(pts); T = [t for t, _ in pts]; j = max([q for q in range(n) if T[q] <= p + 1e-9] or [-1]); a = pts[j]; b = pts[(j + 1) % n]; ta = a[0] - (1 if j == -1 else 0); tb = b[0] + (1 if j == n - 1 else 0); return mix(a[1], b[1], soft((p - ta) / (tb - ta)))
def foot(p, L, B, duty, lift, kick, heel, toe, slope=0, z0=0):
    """One foot over the cycle. On the ground (0..duty) it moves back at a steady speed."""
    p = p % 1; mid = (L - B) / 2
    if p < duty: s = p / duty; z = mix(L, -B, s); y = 0; f = track(p, [(0, toe), (duty * .22, 0), (duty * .55, 0), (duty, heel)])
    else: s = (p - duty) / (1 - duty); z = mix(-B, L, soft(s)) - kick * np.sin(np.pi * s) * (1 - s) ; y = lift * np.sin(np.pi * s ** .86) ** 1.5; f = mix(heel, toe, soft(s)) + 20 * np.sin(np.pi * s) ** 2
    t = np.tan(np.radians(slope)); return dict(fz=z + z0, fy=y + t * (z + z0) + abs(t) * .55, fp=f - slope)
def both(l, r): return {**{k + 'L': v for k, v in l.items()}, **{k + 'R': v for k, v in r.items()}}
def gait(L=.24, B=.34, duty=.36, lift=.30, kick=.10, heel=48, toe=-6, lean=8, bounce=.018, low=.022, arms=34, eb=95, slope=0, twist=7, knee=(.10, .15, 1), hipz=0, amid=6):
    t = abs(np.tan(np.radians(slope))) * .55 / 1.82
    def f(p):
        a = lambda q: dict(u=(.20, -1, float(np.tan(np.radians(amid + arms * cos(q))))), eb=eb + (14 * cos(q) if eb > 60 else 6 * cos(q)))
        lo = low + bounce * cos(2 * (p - duty / 2)); return {**both({**foot(p, L, B, duty, lift, kick, heel, toe, slope), **a(p + .5)}, {**foot(p + .5, L, B, duty, lift, kick, heel, toe, slope), **a(p)}), 'drop': lo - t, 'lean': lean, 'twist': twist * cos(p), 'pturn': -.6 * twist * cos(p), 'pside': 1.6 * sin(p + .1), 'hip': (0, 0, hipz)}
    return f
GB = dict(fw=.030, fo=5, kn=(.10, .15, 1), el=(.35, 0, -1), tw=78); WB = {**GB, 'fw': .038}
RUNM = 'q h.9 g.8 ca.9 hf.5'; WALKM = 'q.8 g.8 h.7 ca.9'
WALK = dict(L=.30, B=.32, duty=.62, lift=.085, kick=.02, heel=42, toe=-16, lean=3, bounce=.008, low=.016, arms=22, eb=22, twist=5, amid=2)
def run(name, sec, m=RUNM, gear=None, base={}, **k): cycle(name, m, gait(**k), sec, base={**GB, **base}, rig='palm', gear=gear)
def treadmill(slope=0):
    def g_(g):
        t = np.tan(np.radians(slope)); y = lambda z: abs(t) * .55 + t * z
        for z0, z1, w, h, c in ((-.85, .85, .50, .02, 0x24282C), (-.90, .98, .74, .10, FRAME)): a, b = V(0, y(z0) - h / 2 - (.012 if w > .6 else 0), z0), V(0, y(z1) - h / 2 - (.012 if w > .6 else 0), z1); g.beam(a, b, w, h, c)
        g.box([0, y(.88) + .02, .93], [.74, .12, .26], DARK, .03)
        for s in (-1, 1): g.beam([s * .40, y(.90), .92], [s * .40, y(.90) + 1.12, .78], .055); g.tube([s * .40, y(.90) + .92, .80], [s * .40, y(.90) + .90, .28], .018, RUBBER)
        g.box([0, y(.90) + 1.16, .77], [.74, .26, .07], DARK, .025); g.box([0, y(.90) + 1.17, .732], [.40, .16, .012], 0x6FA8C9, .004)
        if y(-.9) > .1: pass
        for s in (-1, 1): g.beam([s * .34, 0, .80], [s * .34, y(.80) - .10, .80], .05) if y(.8) > .2 else 0
    return g_
def lifted(k, h=.125): return k
TM = dict(fy=0)
def on_deck(name, sec, slope, m, **k):
    f = gait(slope=slope, **k)
    def g_(g): t = treadmill(slope); old = None; from shapes import Mesh, placed; mesh = g.mesh; g.mesh = q = Mesh(); t(g); g.mesh = mesh; placed(mesh, np.eye(3), V(0, .125, 0), lambda w: [setattr(w, a, v) for a, v in vars(q).items()]); [g.beam([s * .30, .0, z], [s * .30, .02 + abs(np.tan(np.radians(slope))) * .55 + np.tan(np.radians(slope)) * z, z], .07, .10, DARK) for s in (-1, 1) for z in (-.76, .84)]
    cycle(name, m, f, sec, base=WB if k.get('duty', 0) > .5 else GB, rig='palm', gear=g_)
on_deck('Treadmill Run', .72, 0, RUNM); on_deck('Incline Treadmill Walk', 1.10, 8.53, WALKM, **{**WALK, 'lean': 9, 'L': .31, 'B': .27})
run('Walking', 1.12, 'g q h.5 ca.5', base=WB, **WALK)        # level ground, on the spot: no machine and no floor piece, which the feet would slide over
run('Long Run', .74, L=.21, B=.31, lift=.24, bounce=.015, arms=28); run('Tempo Run', .68, L=.25, B=.38, lift=.32, heel=52, lean=9, arms=38); run('Running Intervals', .60, L=.28, B=.44, duty=.31, lift=.40, heel=56, lean=11, arms=46, bounce=.022, low=.026); run('Running Cooldown', .82, L=.17, B=.25, duty=.42, lift=.17, heel=42, lean=5, arms=20, bounce=.012)
def hill(slope):
    def g_(g): t = np.tan(np.radians(slope)); y = lambda z: abs(t) * .55 * g.S + t * z; g.beam([0, y(-.9) - .015, -.9], [0, y(1.0) - .015, 1.0], .95, .03, 0x8E9A7B)
    return g_
run('Hill Climb Repeats', .68, 'q g h.8 ca', slope=11, L=.27, B=.27, lift=.34, lean=15, arms=42, gear=hill(11))
def trail(g): g.box([0, .004, 0], [1.1, .008, 2.4], 0xA58F6E, .003); r = np.random.RandomState(4); [g.box([s * r.uniform(.38, .54), .02, z], [r.uniform(.06, .13), r.uniform(.04, .09), r.uniform(.06, .13)], 0x7E8488, .02) for s in (-1, 1) for z in np.linspace(-1.1, 1.1, 7)]
run('Trail Run', .72, RUNM + ' ab.5', L=.23, B=.32, lift=.36, lean=9, arms=32, eb=88, gear=trail, base=dict(fw=.040, u=(.3, -1, .1)))
run('High Knees Running', .62, 'hf q.9 ca.8 g.5 co.5', L=.10, B=.05, duty=.38, lift=.52, kick=-.38, heel=34, toe=24, lean=0, arms=44, bounce=.016, low=.012)
run('Bounds', 1.05, 'g h.8 q.8 ca.9', L=.42, B=.46, duty=.26, lift=.34, kick=-.10, heel=54, toe=-2, lean=10, arms=56, eb=80, bounce=.040, low=.018, twist=9)
def poles(g):
    for k, q in (('L', .5), ('R', 0.)):
        def tip(i, k=k, q=q): p = (i / g.n + q) % 1; z = mix(.16, -.62, p / .55) if p < .55 else mix(-.62, .16, soft((p - .55) / .45)); y = 0 if p < .55 else .10 * np.sin(np.pi * (p - .55) / .45); return V(g.grip(k, i)[0] * 1.55, y + .01, z * g.S)
        up = lambda i, k=k, t=tip: g.grip(k, i) + unit(g.grip(k, i) - t(i)) * .07; g.rod(tip, up, .009, 0xC2553F); g.rod(lambda i, k=k: g.grip(k, i), up, .016, RUBBER)
def pack(g):
    c = lambda f, d: (lambda i: g.bone('chest', g.b.p['waist'] + V(0, f, d - .012), i)); g.move(1, .30, .17, 0x46617F, c(-.02, -.20), c(.42, -.20)); g.move(1, .24, .10, 0x3A516B, c(.02, -.30), c(.24, -.30)); g.move(0, .13, .13, 0xC2553F, lambda i: c(.46, -.19)(i) + g.M[i][1][:, :3] @ X * -.15, lambda i: c(.46, -.19)(i) + g.M[i][1][:, :3] @ X * .15); poles(g)
def hike(p):
    q = gait(**{**WALK, 'lean': 8, 'arms': 20, 'eb': 72, 'amid': 14})(p); q.update(tw=88); return q
cycle('Hiking', WALKM + ' tr.3', hike, 1.24, base=WB, rig='grip', gear=pack)
# one-legged and jumping
def slb(p):
    a = dict(fz=.0, fy=0, fp=0); up = max(0., np.sin(np.pi * (p - .36) / .64)) if p > .36 else 0.; z = mix(.20, -.30, p / .36) if p < .36 else mix(-.30, .20, soft((p - .36) / .64)) + .10 * np.sin(np.pi * (p - .36) / .64)
    return dict(fzR=z, fyR=.30 * up, fpR=track(p, [(0, -4), (.12, 0), (.24, 6), (.36, 48), (.62, 40), (.9, -4)]), drop=.03 + .034 * cos(p - .18), hfL=30 + 30 * cos(p - .42), kbL=100 + 8 * cos(p - .42), apL=12, lean=10, uL=(.2, -1, -.5 * cos(p - .42)), uR=(.2, -1, .5 * cos(p - .42)), eb=86, twist=0)
cycle('Single Leg Bound', 'g ca.9 q.9 h.8 ab.5', slb, 1.0, base={**GB, 'fwR': .022, 'knR': (.06, .1, 1)}, legL='fk', lf='w', stand='R', rig='palm')
def sprint(p):
    s = p * 2 % 1; k = 1 if p < .5 else -1; e = soft(min(1, max(0, (s - .34) / .46))); u = np.sin(np.pi * min(1, max(0, (s - .30) / .54))); zf = mix(.34, -.42, e); zb = mix(-.42, .34, e); A, B_ = ('R', 'L') if k == 1 else ('L', 'R')
    return {f'fz{A}': zf, f'fz{B_}': zb, f'fp{A}': mix(0, 54, e) if e < 1 else 54, f'fp{B_}': mix(54, 0, e), 'fyL': .20 * u, 'fyR': .20 * u, 'drop': .165 - .20 * u, 'lean': 10 - 6 * u, f'u{A}': (.2, -1, mix(-.7, .8, e)), f'u{B_}': (.2, -1, mix(.8, -.7, e)), 'eb': 92}
cycle('Lunge Sprint', 'q g.9 ca.7 h.6 hf.5', sprint, 1.7, N=24, base={**GB, 'fw': .045, 'kn': (.08, -.05, 1)}, rig='palm')
# --- bikes. BB: the axle of the cranks
CR = .165
def bike(name, sec, lean, bars, hip, m='q g.8 h.7 ca.7 hf.5', stand=0., air=False, sway=0., bend=8):
    BB = V(0, .335, .13)
    def f(p):
        def ft(q): return dict(fz=float(BB[2] - .105 + CR * sin(q)), fy=float(BB[1] + CR * cos(q) + .014), fp=12 + 12 * sin(q - .12) * -1)
        out = both(ft(p), ft(p + .5)); out.update(hip=(sway * sin(p), hip[0] + .008 * cos(2 * p), hip[1]), pside=-60 * sway * sin(p), lean=lean, side=40 * sway * sin(p))
        if air: out.update(hL=(bars[0], bars[1], bars[2] + .15 * sin(p + .5)), hR=(bars[0], bars[1], bars[2] + .15 * sin(p)), twist=-7 * sin(p))
        return out
    def g_(g):
        S = g.S; bb = V(0, BB[1] * S, BB[2] * S); saddle = V(0, (hip[0] - .128 - stand) * S, (-.26) * S); fly = V(0, .33, .66 * S + .06)
        g.box([0, .03, .72], [.52, .06, .08]); g.box([0, .03, -.42], [.52, .06, .08]); g.beam([0, .06, -.42], [0, .06, .72], .07); g.beam([0, .06, bb[2]], bb, .07); g.beam([0, .10, -.30], saddle - V(0, .05, -.02), .055); g.beam(bb, [0, .34, -.23 * S], .055)
        g.box(saddle + V(0, 0, .0), [.15, .06, .13], DARK, .028); g.box(saddle + V(0, .002, .10), [.045, .05, .20], DARK, .02)
        if air: g.fix(0, .62, .62, 0x2F353A, [-.07, .38, fly[2] + .05], [.07, .38, fly[2] + .05]); g.fix(0, .66, .66, STEEL, [-.085, .38, fly[2] + .05], [-.075, .38, fly[2] + .05]); g.fix(0, .66, .66, STEEL, [.075, .38, fly[2] + .05], [.085, .38, fly[2] + .05]); g.fix(0, .20, .20, FRAME, [-.095, .38, fly[2] + .05], [.095, .38, fly[2] + .05])
        else: g.fix(0, .46, .46, DARK, fly - V(.022, 0, 0), fly + V(.022, 0, 0)); g.fix(0, .40, .40, STEEL, fly - V(.027, 0, 0), fly + V(.027, 0, 0)); [g.beam([s * .055, .06, .72], [s * .055, .33, fly[2]], .03) for s in (-1, 1)]
        bar = V(0, bars[1] * S, bars[2] * S); head = V(0, bar[1] - .06, bar[2] - .02); g.beam([0, .40, .40 * S], head, .06); g.beam([0, .30, bb[2]], [0, .42, .40 * S], .06)
        if air:
            for s, k in ((-1, 'L'), (1, 'R')): piv = V(s * .13, .40, .36 * S); g.rod(lambda i, p=piv: p, lambda i, k=k: g.grip(k, i), .016, FRAME); g.handle(k)
            g.box(bar + V(0, .06, .10), [.22, .15, .05], DARK, .02)
        else:
            g.tube([-.20, bar[1] - .028, bar[2] - .06], [.20, bar[1] - .028, bar[2] - .06], .016, RUBBER); g.beam(head, [0, bar[1] - .028, bar[2] - .06], .04); [g.tube([s * bars[0] * S, bar[1] - .028, bar[2] - .08], [s * bars[0] * S, bar[1] + .004, bar[2] + .05], .016, RUBBER) for s in (-1, 1)]; g.box(bar + V(0, .05, .06), [.13, .09, .025], DARK, .01)
        g.fix(0, .24, .24, FRAME, bb - V(.03, 0, 0), bb + V(.03, 0, 0))
        for s, k, q in ((-1, 'L', 0.), (1, 'R', .5)):
            pd = lambda i, q=q, s=s: bb + V(s * .045, CR * S * cos(i / g.n + q), CR * S * sin(i / g.n + q)); g.move(1, .030, .018, STEEL, lambda i, s=s: bb + V(s * .045, 0, 0), pd); g.rod(pd, lambda i, p=pd, k=k: V(g.at('ankle' + k, i)[0] + s * .045 * 0, 0, 0) * 1 + p(i) * V(0, 1, 1), .009, STEEL); foot_ = lambda i, z, k=k: g.sole(k, i, .020, .045 + z); g.move(1, .10, .020, DARK, lambda i, w=foot_: w(i, -.04), lambda i, w=foot_: w(i, .045))
    cycle(name, m, f, sec, base=dict(fw=.068, fo=3, kn=(.08, .2, 1), th=(-.35, .5, 1) if not air else (0, 1, .1), el=(.55, -1, -.3), h=bars, bend=bend, nod=-14), root='fix', arm='ik', hand='w', soft=True, rig='grip', gear=g_, camera=(1, .14, .45))
SAD, RD = (1.045, -.20), (.205, 1.06, .50); CYC = 'q g.8 h.7 ca.7 hf.5'
bike('Indoor Cycling (Spin Bike)', .72, 44, RD, SAD); bike('Steady State Ride', .78, 40, RD, SAD); bike('Upright Stationary Bike', .95, 14, (.205, 1.27, .30), SAD, bend=3); bike('Cycling Warmup', .95, 32, (.205, 1.12, .44), SAD, bend=5); bike('Cycling Cooldown', 1.05, 28, (.205, 1.14, .40), SAD, bend=4); bike('Cycling Intervals', .58, 48, RD, SAD); bike('Cycling Sprint', .50, 50, (.205, 1.06, .56), (1.105, -.05), stand=.06, sway=.025)
bike('Assault Bike', .85, 14, (.215, 1.18, .30), SAD, 'q g.7 h.6 ch.6 ub.6 tr.5 bi.4 ca.5', air=True, bend=5)
# --- gliders
def glide(name, sec, zf, yf, pf, m, arc=False, hz=.02):
    def f(p):
        ft = lambda q: dict(fz=zf(q), fy=yf(q), fp=pf(q)); out = both(ft(p), ft(p + .5)); out.update(hip=(0, 0, hz), drop=float(.030 + .008 * cos(2 * p)) - (yf(p) + yf(p + .5)) / 2 / 1.82 - .0, hL=(.225, 1.30, .40 + .15 * sin(p + .5)), hR=(.225, 1.30, .40 + .15 * sin(p)), twist=-6 * sin(p)); return out
    def g_(g):
        S = g.S; g.box([0, .04, .92], [.62, .08, .10]); g.box([0, .04, -.55], [.62, .08, .10]); g.beam([0, .05, -.55], [0, .05, .92], .09); g.beam([0, .06, .80], [0, 1.45 * S, .60], .07); g.box([0, 1.48 * S, .58], [.34, .22, .06], DARK, .025); g.box([0, 1.485 * S, .545], [.22, .13, .012], 0x6FA8C9, .004); hub = V(0, .34, .84 if not arc else -.42); g.fix(0, .50, .50, 0x3B4248, hub - V(.05, 0, 0), hub + V(.05, 0, 0)); g.fix(0, .30, .30, FRAME, hub - V(.058, 0, 0), hub + V(.058, 0, 0))
        for s, k in ((-1, 'L'), (1, 'R')):
            piv = V(s * .235 * S, .74 * S, .62); sole = lambda i, z, k=k: g.sole(k, i, .018, .02 + z); g.move(1, .15, .030, DARK, lambda i, w=sole: w(i, -.17), lambda i, w=sole: w(i, .17)); low = lambda i, k=k, p=piv: p - unit(g.grip(k, i) - p) * .42; g.rod(low, lambda i, k=k: g.grip(k, i) + V(0, .06, 0), .018, FRAME); g.handle(k); g.move(1, .04, .04, FRAME, lambda i, w=sole: w(i, .15) - V(0, .03, 0), low); g.tube([0, piv[1], piv[2]], piv, .02, STEEL)
            back = V(s * .10, .30, -.42) if arc else V(s * .10, .10, -.50); g.move(1, .045, .045, FRAME, lambda i, w=sole: w(i, -.15) - V(0, .03, 0), lambda i, b=back: b)
    cycle(name, m, f, sec, base=dict(fw=.062, fo=3, kn=(.08, .2, 1), th=(0, 1, .1), el=(.5, -1, -.4), lean=5), arm='ik', hand='w', soft=True, rig='grip', gear=g_, camera=(1, .14, .5))
glide('Elliptical', 1.15, lambda q: .21 * sin(q), lambda q: .19 + .075 * cos(q), lambda q: 10 - 14 * sin(q), 'q g.8 h.7 ca.6 ub.5 ch.4'); glide('Arc Trainer', 1.10, lambda q: .23 * sin(q) + .02, lambda q: .13 + .11 * (1 + sin(q)) ** 1.0 + .03 * cos(q), lambda q: 16 - 15 * sin(q), 'g q.9 h.8 ca.6 ub.4', arc=True)
# --- stairs: steps come down, the feet go up
RISE, RUN = .20, .24
def stairs(p):
    def ft(q):
        q = q % 1; D = .60
        if q < D: s = q / D; return dict(fz=mix(.30, .30 - RUN * 2 * D, s), fy=mix(.62, .62 - RISE * 2 * D, s), fp=track(q, [(0, 0), (D * .6, 0), (D, 30)]))
        s = (q - D) / (1 - D); return dict(fz=mix(.30 - RUN * 2 * D, .30, soft(s)) - .05 * np.sin(np.pi * s), fy=mix(.62 - RISE * 2 * D, .62, soft(min(1, s * 1.15))) + .07 * np.sin(np.pi * s), fp=mix(30, 0, soft(s)) + 10 * np.sin(np.pi * s))
    return {**both(ft(p), ft(p + .5)), 'drop': .028 + .010 * cos(2 * p) - .43 / 1.82, 'hip': (0, 0, .08), 'lean': 10, 'pside': 2 * sin(p), 'twist': 4 * cos(p)}
def climber(g):
    S = g.S; n = g.n
    for j in range(-1, 6):
        def edge(i, j=j): t = j - 2 * i / n; return V(0, (.62 + RISE * (t - 1)) * S, (.30 + RUN * (t - 1)) * S)
        def show(i, j=j): y = edge(i, j)[1]; return float(np.clip((y - .06) / .06, 0, 1) * np.clip((1.12 * S - y) / .06, 0, 1))
        w = lambda i, s, e=edge, o=show: (e(i) if o(i) > 0 else V(0, .30, .70)) + V(s * (.27 * o(i) + .002), -.02 * S, .035); g.move(1, .20 * S, .035, 0x454C52, lambda i, w=w: w(i, -1), lambda i, w=w: w(i, 1))
    for s in (-1, 1): g.beam([s * .33, .10, -.40], [s * .33, 1.05, .78], .16, .10); g.box([s * .33, .06, .20], [.08, .12, 1.25]); g.beam([s * .33, .10, .80], [s * .33, 1.95 * S, .72], .06); g.tube([s * .33, 1.52 * S, .72], [s * .33, 1.42 * S, .06], .02, RUBBER); g.beam([s * .33, 1.42 * S, .08], [s * .33, .60, .10], .045)
    g.box([0, 1.90 * S, .70], [.66, .28, .07], DARK, .025); g.box([0, 1.90 * S, .66], [.38, .17, .012], 0x6FA8C9, .004); g.box([0, .55, .86], [.62, 1.0, .10], 0x3B4248, .02)
cycle('Stair Climber', 'g q.9 h.7 ca.8', stairs, 1.5, base=dict(fw=.052, fo=5, kn=(.1, .3, 1), h=(.33, 1.47, .36), th=(0, .1, 1), el=(.4, -.2, -1)), arm='ik', hand='w', soft=True, rig='grip', gear=climber, camera=(-1, .16, -.5))
def versa(p):
    ft = lambda q: dict(fz=.20, fy=.34 + .15 * sin(q), fp=12); hd = lambda q: (.17, 1.78 + .17 * sin(q), .50)
    return {**both({**ft(p), 'h': hd(p + .5)}, {**ft(p + .5), 'h': hd(p)}), 'hip': (0, 1.03, -.05), 'lean': 11, 'pside': 3 * sin(p), 'side': -5 * sin(p)}
def column(g):
    S = g.S; a, b = V(0, .05, .40 * S), V(0, 2.35, .62 * S); g.beam(a, b, .11, .09); g.box([0, .03, .25], [.60, .06, 1.10]); g.beam([0, .06, .78], [0, 1.2, .52 * S], .05); r = lambda y: a[2] + (b[2] - a[2]) * (y - a[1]) / (b[1] - a[1])
    for s, k in ((-1, 'L'), (1, 'R')):
        g.handle(k, .07); g.rod(lambda i, k=k: g.grip(k, i), lambda i, k=k, s=s: V(s * .05, g.grip(k, i)[1], r(g.grip(k, i)[1]) - .02), .014, STEEL); so = lambda i, z, k=k: g.sole(k, i, .014, .04 + z); g.move(1, .11, .024, DARK, lambda i, w=so: w(i, -.07), lambda i, w=so: w(i, .06)); g.rod(lambda i, w=so: w(i, 0) - V(0, .02, 0), lambda i, w=so, s=s: V(s * .05, w(i, 0)[1] - .02, r(w(i, 0)[1]) - .02), .014, STEEL)
cycle('VersaClimber', 'q g.8 la.8 fd.6 ca.6 co.5', versa, 1.15, base=dict(fw=.075, fo=6, kn=(.25, .2, 1), th=(-1, 0, .1), el=(.7, -1, -.2)), root='fix', arm='ik', hand='w', soft=True, rig='grip', gear=column, camera=(1, .14, -.35))
# --- rower
def rower(name, sec, split=(.30, .43, .60)):
    a, b, c = split; HY = .385; CATCH = dict(hip=(0, HY, .42), lean=26, h=(.17, .80, 1.12)); LEGS = dict(hip=(0, HY, .01), lean=12, h=(.17, .80, .72)); FIN = dict(hip=(0, HY, -.035), lean=-20, h=(.17, .82, .13), el=(.55, -.35, -1)); AWAY = dict(hip=(0, HY, -.03), lean=8, h=(.17, .78, .62))
    def g_(g):
        S = g.S; g.beam([0, .30 * S - .03, -.55], [0, .30 * S - .10, .98], .09, .06, STEEL); g.box([0, .03, -.52], [.50, .06, .08]); g.beam([0, .04, -.52], [0, .28 * S, -.52], .06); g.box([0, .03, 1.18], [.60, .06, .10]); g.beam([0, .05, 1.18], [0, .24, 1.0], .07); hub = V(0, .42, 1.42); g.fix(0, .56, .56, 0x2F353A, hub - V(.07, 0, 0), hub + V(.07, 0, 0)); g.fix(0, .20, .20, FRAME, hub - V(.08, 0, 0), hub + V(.08, 0, 0)); g.beam([0, .26, .98], hub, .08); g.beam([0, .55, 1.32], [0, 1.02, 1.12], .035); g.box([0, 1.06, 1.10], [.17, .14, .035], DARK, .012)
        seat = lambda i, x: g.at('hips', i) + V(x, -.105 * S, -.01); g.move(1, .24, .05, DARK, lambda i: seat(i, -.14), lambda i: seat(i, .14)); g.move(1, .10, .06, FRAME, lambda i: seat(i, -.05) - V(0, .05, 0), lambda i: seat(i, .05) - V(0, .05, 0))
        for k in 'LR': so = lambda z, k=k: g.sole(k, 0, .014, .02 + z); g.beam(so(-.15), so(.17), .11, .02, DARK); g.beam(so(.0) - V(0, .02, 0), [0, .24, .92], .04)
        g.bar(.05, .014, RUBBER); g.cable(V(0, .66, 1.22), lambda i: g.mid(i)); g.box([0, .64, 1.26], [.05, .10, .10], DARK, .012)
    ex(name, 'q ub.9 la.8 h.7 g.7 bi.5 lb.5 co.4', [CATCH, LEGS, FIN, AWAY], sec, [0, a, b, c], dict(fw=.060, fo=4, fz=.72, fy=.18, fp=-42, kn=(.12, .9, .4), th=(-1, .1, 0), el=(.6, -.6, -.7), nod=-4), flow=True, root='fix', arm='ik', hand='w', soft=True, rig='grip', gear=g_, fast=True, camera=(1, .16, .3))
rower('Steady-State Rowing Machine', 2.6); rower('Rowing Intervals', 2.1); rower('Rowing Sprint', 1.7, (.32, .46, .62))
# --- pulls and pushes standing
def ski(g):
    S = g.S; g.box([0, .03, .62], [.60, .06, .70]); g.beam([0, .05, .80], [0, 2.18 * S, .72], .13, .08); g.box([0, 2.20 * S, .68], [.34, .14, .16], DARK, .03); g.fix(0, .46, .46, 0x2F353A, [0, .95, .80], [0, .95, .93]); g.box([0, 1.34 * S, .66], [.18, .14, .03], DARK, .012)
    for s, k in ((-1, 'L'), (1, 'R')): g.cable(V(s * .12, 2.14 * S, .60), lambda i, k=k: g.grip(k, i)); g.handle(k)
ex('Ski Erg', 'la tr.9 co.8 h.4 g.4 lb.4', [dict(h=(-.03, .39, .26), th=(-.6, .5, -.5), lean=2, drop=-.004, fp=6), dict(h=(-.02, .12, .42), th=(-.6, .7, .1), lean=22, bend=8, drop=.02), dict(h=(.02, -.42, .28), th=(-.4, .5, .8), el=(.7, -.1, -.8), lean=44, bend=14, drop=.055), dict(h=(.06, -.46, -.03), th=(-.3, .1, 1), el=(.5, .3, -1), lean=46, bend=14, drop=.06), dict(h=(.02, -.28, .38), th=(-.5, .7, .6), lean=26, bend=6, drop=.03)], 1.7, [0, .16, .32, .46, .74], dict(fw=.075, fo=8, kn=(.15, 0, 1), th=(-.3, .8, .4), el=(.7, -.4, -.5)), flow=True, root='bal', arm='ik', rig='grip', fast=True, gear=ski, camera=(1, .14, .45))
def ropes(g):
    N, Z, K = 20, 3.0, 2.0; g.box([0, .06, Z * 1.0], [.30, .12, .12], FRAME)
    for s, k, q in ((-1, 'L', .5), (1, 'R', 0.)):
        def pt(i, j, s=s, k=k, q=q): u = j / N; h = g.grip(k, i); e = V(s * .07, .05, Z - .06); b = h + (e - h) * u; y = mix(h[1], .05, 1 - (1 - u) ** 2.2); A = .20 * np.sin(np.pi * min(1, u * 1.02 + .02)) ** .8 * (1 - .55 * u); return V(b[0], max(.025, y + A * cos(i / g.n + q - u * K)), b[2]) if j else h
        for j in range(N): g.move(0, .036, .036, 0x2B2F36, lambda i, j=j, p=pt: p(i, j), lambda i, j=j, p=pt: p(i, j + 1)); 
        for j in range(1, N): g.move(2, .036, .036, 0x2B2F36, lambda i, j=j, p=pt: p(i, j) - V(0, .018, 0), lambda i, j=j, p=pt: p(i, j) + V(0, .018, 0))
def waves(p): hd = lambda q: (.02, -.34 + .20 * cos(q), .42 + .05 * cos(q)); return {**both(dict(h=hd(p + .5)), dict(h=hd(p))), 'drop': .085 + .006 * cos(2 * p), 'lean': 26, 'twist': 5 * cos(p)}
cycle('Battle Ropes', 'fd sd.7 tr.6 fa.8 co.7 ub.5 q.4', waves, .62, N=12, base=dict(fw=.13, fo=16, kn=(.3, 0, 1), th=(-.5, .2, 1), el=(.6, -1, -.3), nod=-8), root='bal', arm='ik', rig='grip', gear=ropes, camera=(1, .2, .55))
def sled(z, high=True, strap=False):
    def g_(g):
        S = g.S; z0 = z * S
        for s in (-1, 1): g.box([s * .27, .04, z0 + .30], [.06, .06, 1.10], FRAME, .02); g.beam([s * .27, .06, z0], [s * .27, 1.06 * S, z0], .045); g.tube([s * .27, .40, z0], [s * .27, 1.08 * S, z0], .017, STEEL)
        g.box([0, .08, z0 + .32], [.56, .03, .60], FRAME); g.tube([0, .09, z0 + .34], [0, .50, z0 + .34], .024, STEEL); [g.fix(0, .45, .45, c, [0, .10 + .06 * j, z0 + .34], [0, .15 + .06 * j, z0 + .34]) for j, c in enumerate((RUBBER, 0x35414D, RUBBER))]
        if strap: [(g.handle(k), g.move(1, .03, .006, STRAP, lambda i, k=k: g.grip(k, i), lambda i, s=s: V(s * .20, .10, z0 + .02))) for s, k in ((-1, 'L'), (1, 'R'))]
    return g_
def push(p, L=.02, B=.62): f = lambda q: foot(q, L, B, .60, .13, .02, 52, 18); return {**both(f(p), f(p + .5)), 'hip': (0, 0, -.06), 'drop': .115 + .006 * cos(2 * p), 'lean': 56, 'pside': 2 * sin(p), 'nod': -20}
PB = dict(fw=.055, fo=5, kn=(.12, .2, 1), h=(.265, .92, .80), th=(0, 1, 0), el=(.5, -1, -.2)); cycle('Sled Push/Pull', 'q g.9 ca.8 h.6 co.5 tr.4', push, 1.3, base=PB, arm='ik', hand='w', soft=True, rig='grip', gear=sled(.80), camera=(1, .18, .5))
def pull(p):
    f = lambda q: foot(1 - q % 1, .30, .26, .60, .09, .0, 22, -8); return {**both(f(p), f(p + .5)), 'hip': (0, 0, -.16), 'drop': .13 + .006 * cos(2 * p), 'lean': -8, 'pside': 2 * sin(p)}
cycle('Sled Pull', 'q g.8 ub.7 ca.6 bi.4 fa.5', pull, 1.35, base=dict(fw=.07, fo=8, kn=(.2, .2, 1), h=(.16, .98, .40), th=(0, 1, .2), el=(.4, -1, -.3)), arm='ik', hand='w', soft=True, rig='grip', gear=sled(1.25, strap=True), camera=(1, .18, .5))
GU = dict(h=(-.055, .11, .17), th=(-.35, .1, -1), el=(.12, -1, .1)); JAB = dict(h=(-.13, .06, .63), th=(-1, .1, 0), el=(.8, -.7, 0))
def side(k, s): return {n + s: v for n, v in k.items()}
FIGHT = dict(fzR=.17, fzL=-.17, fw=.085, foR=-4, foL=34, fpL=16, kn=(.2, 0, 1), drop=.035, **GU)
g0 = dict(turn=-14, twist=-10); jab = {**side(JAB, 'R'), 'twist': -26, 'pturn': -8, 'hip': (0, 0, .03)}; cross = {**side(JAB, 'L'), 'twist': 24, 'pturn': 16, 'hip': (0, 0, .05), 'fpL': 34, 'foL': 12, 'side': 0}
ex('Shadow Boxing', 'fd sd.7 tr.7 co.8 ca.4 ob.7', [{}, jab, {}, cross, {'drop': .04}, jab, {}], 3.4, [0, .11, .23, .36, .52, .70, .82], {**FIGHT, 'twist': -8, 'lean': 5}, flow=True, root='high', arm='ik', af='c', rig='grip', fast=True, camera=(.8, .14, 1)); ALL[-1]['spec']['modes']['af'] = 'c'
# --- in the water: two lines of floats show the surface
YW = .74
def lanes(ball=None):
    def g_(g):
        g.water = YW - .03
        for s in (-1, 1):
            for j in range(21): z = -1.6 + .16 * j; g.fix(2, .075, .075, 0x3E86C4 if j % 4 < 2 else 0xF2F4F6, [s * .80, YW - .02 - .0375, z], [s * .80, YW - .02 + .0375, z])
            g.tube([s * .80, YW - .02, -1.68], [s * .80, YW - .02, 1.68], .006, STEEL)
        if ball == 'board': g.move(1, .28, .035, 0xE0813C, lambda i: g.mid(i) + V(0, -.022, -.10), lambda i: g.mid(i) + V(0, -.022, .30))
        if ball == 'buoy': m = lambda i, s: (g.at('hipL', i) + g.at('hipR', i)) / 2 * .52 + (g.at('kneeL', i) + g.at('kneeR', i)) / 2 * .48 + V(s, 0, 0); [g.move(0, .088, .088, 0xE0813C, lambda i, s=s: m(i, 0) + V(0, s * .055, -.06), lambda i, s=s: m(i, 0) + V(0, s * .055, .06)) for s in (-1, 1)]
    return g_
def kick(p, n=3, a=11, base=0): w = lambda q: dict(hf=base + a * sin(q), kb=12 + 12 * sin(q - .22), ap=34); return both(w(n * p), w(n * p + .5))
SWB = dict(ha=2, nod=-12, hip=(0, YW - .04, 0), elL=(1, .1, 0), elR=(1, .1, 0)); SWK = dict(root='fix', leg='fk', arm='fk', af='c', rig='palm', camera=(1, .32, .45), gear=lanes())
FREE_ = [(0, (.06, 1, .06), 8, 160), (.18, (.10, .92, .42), 14, 160), (.32, (.18, .25, 1), 56, 165), (.46, (.16, -.72, .66), 52, 160), (.58, (.14, -1, .02), 12, 130), (.70, (.62, -.62, -.62), 62, 120), (.82, (1, .30, -.50), 84, 120), (.92, (.55, 1, -.16), 50, 150)]
def arm(p, table):
    p = p % 1; T = [t for t, *_ in table] + [1.]; j = max(q for q in range(len(table)) if T[q] <= p + 1e-9); a, b = table[j], table[(j + 1) % len(table)]; s = (p - T[j]) / (T[j + 1] - T[j]); return dict(u=tuple(unit(V(*a[1]) * (1 - s) + V(*b[1]) * s)), eb=mix(a[2], b[2], s), tw=mix(a[3], b[3], s))
def crawl(p, legs=True, amp=11): r = 24 * cos(p + .06); return {**both(arm(p, FREE_), arm(p + .5, FREE_)), **(kick(p, a=amp) if legs else dict(hf=1, kb=5, ap=34, ha=8)), 'lean': 88, 'pturn': .55 * r, 'twist': .7 * r, 'look': -.8 * r + 34 * max(0, cos(p + .62)) ** 3}
SM = 'la fd.8 tr.6 ub.7 co.6 q.4 g.4'
def swim(name, f, sec, m=SM, base={}, N=24, **kw): cycle(name, m, f, sec, N=N, base={**SWB, **base}, **{**SWK, **kw})
swim('Freestyle Swim', crawl, 1.9); swim('Swim Sprint Intervals', lambda p: crawl(p, amp=14), 1.35); swim('Swim Pull Drill', lambda p: crawl(p, False), 2.1, 'la tr.7 fd.7 ub.8 co.5', gear=lanes('buoy'))
swim('Swim Kick Drill', lambda p: {**kick(p, 2, 14), 'lean': 86}, 1.1, 'q g.8 h.7 hf.6 ca.5 co.5', dict(u=(-.10, 1, .12), eb=8, tw=175, nod=-34), N=16, gear=lanes('board'))
BACK_ = [(0, (.06, 1, .02), 6, 90), (.14, (.40, .90, -.20), 14, 90), (.28, (1, .30, -.22), 52, 92), (.42, (.72, -.70, -.12), 46, 98), (.55, (.16, -1, -.02), 10, 100), (.68, (.10, -.55, .80), 5, 94), (.79, (.08, .25, 1), 5, 90), (.90, (.06, .85, .60), 5, 90)]
swim('Backstroke Swim', lambda p: {**both(arm(p, BACK_), arm(p + .5, BACK_)), **kick(p, 3, 11, 4), 'lean': -86, 'pturn': -10 * cos(p + .06), 'twist': -13 * cos(p + .06), 'look': 20 * cos(p + .06)}, 2.0, 'la rd.8 ub.7 fd.6 co.5 q.5', dict(nod=8, elL=(1, -.1, 0), elR=(1, -.1, 0)))
BR = [(0, (.05, 1, .06), 5, 170), (.22, (.70, .75, .40), 14, 170), (.36, (.80, .10, .85), 62, 160), (.48, (.52, -.05, 1), 104, 120), (.62, (.30, .62, .75), 54, 150), (.78, (.05, 1, .10), 8, 170)]
swim('Breaststroke Swim', lambda p: {**arm(p, BR), 'lean': 86 - 24 * track(p, [(.20, 0), (.46, 1), (.70, 0)]), 'hip': (0, YW - .04 + .10 * track(p, [(.20, 0), (.46, 1), (.70, 0)]), 0), 'nod': -14 - 14 * track(p, [(.20, 0), (.46, 1), (.70, 0)]), 'hf': track(p, [(.34, 2), (.58, 62), (.74, 30), (.86, 2)]), 'kb': track(p, [(.34, 4), (.60, 118), (.74, 60), (.86, 4)]), 'ha': track(p, [(.40, 2), (.60, 24), (.73, 34), (.88, 2)]), 'hr': track(p, [(.40, 0), (.62, -18), (.86, 0)]), 'ap': track(p, [(.40, 34), (.60, -8), (.76, 6), (.90, 34)])}, 2.3, 'ch la.8 ad.8 q.7 g.6 tr.5 co.4', apart=True)
FLY_ = [(0, (.12, 1, .06), 8, 170), (.16, (.26, .92, .36), 14, 170), (.30, (.30, .20, 1), 62, 165), (.42, (.14, -.75, .60), 50, 160), (.53, (.22, -1, .0), 10, 130), (.66, (1, -.35, -.34), 12, 100), (.80, (1, .45, -.24), 14, 110), (.91, (.45, 1, -.04), 12, 150)]
swim('Butterfly Swim', lambda p: {**arm(p, FLY_), 'lean': 88 - 12 * cos(p - .52), 'bend': -10 * cos(p - .56), 'nod': -10 - 16 * cos(p - .52), 'hf': 6 + 13 * cos(2 * p - .10), 'kb': 20 + 18 * cos(2 * p - .34), 'ap': 34, 'hip': (0, YW - .04 + .035 * cos(2 * p + .30), 0)}, 1.9, 'la fd.8 ch.7 tr.6 co.7 lb.5 g.5 q.5')
