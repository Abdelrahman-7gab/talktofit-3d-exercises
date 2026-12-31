"""Pull-ups, hangs and pulldowns."""
from lib import *
import numpy as np
from sets.a_squat import UP_, SIDES_
from sets.h_press import SPLIT, REST, sit_machine
from sets.k_rows import OV, UN, NE, straight, vhandle, dhandle, ropeh, dtwo, ptower, ST, STA, KN, KNEEL, SR
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
PM = 'la ub.8 bi.7 rd.4 fa.5 tp.3'; H = 2.30
def rack(g, posts=True, w=.78):
    """A bar through the hands, on two posts."""
    y, z = g.bars[0][1:]; g.tube([-w, y, z], [w, y, z], .0155)
    for s in (-1, 1): g.beam([s * w, 0, z - .0], [s * w, y + .06, z], .07); g.box([s * w, .025, z], [.08, .05, 1.0])
def neutral_rack(g):
    y = g.grip('L', 0)[1]; z = g.grip('L', 0)[2]
    for s, k in SIDES_: x = g.grip(k, 0)[0]; g.tube([x, y, z - .10], [x, y, z + .16], .0165)
    g.tube([-.78, y, z + .16], [.78, y, z + .16], .018, FRAME)      # one bar in front, the handles point back from it
    for s in (-1, 1): g.beam([s * .78, 0, z + .16], [s * .78, y + .05, z + .16], .07); g.box([s * .78, .025, z + .05], [.08, .05, 1.0])
LEGSP = dict(hf=-4, kb=34, ha=2, ap=30)
LOW, UPP = dict(bar=(.75, .0), lean=-2, sh=(0, .012, 0)), dict(bar=(.045, .190), lean=-15, sh=(0, -.030, -.010), nod=-14)
def pullup(name, m=PM, gw=.165, th=OV, el=(1, -.7, -.1), gear=rack, base={}, keys=None, sec=3.4, times=(.05, .44, .50, .93), top={}, low={}, **kw):
    ex(name, m, keys or [{**LOW, **low}, {**UPP, **top}], sec, times, {**LEGSP, 'pin': (0, H, 0), 'gw': gw, 'th': th, 'el': el, **base}, **{'arm': 'bar', 'barf': 'sh', 'root': 'pin', 'at': 'hands', 'leg': 'fk', 'rig': 'grip', 'gear': gear, 'camera': (.8, .10, 1), **kw})
CHIN = dict(gw=.105, th=UN, el=(.12, -1, .7)); NEUT = dict(gw=.115, th=(0, 0, -1), el=(.30, -1, .15), gear=neutral_rack)
pullup('Pull Ups'); pullup('Wide-Grip Pull-Up', 'la ub.9 bi.5 rd.5 fa.5 tp.3', gw=.235, el=(1, -.5, -.25), top=dict(bar=(.075, .185))); pullup('Chin Ups', 'la bi.9 ub.7 fa.5 ch.2', **CHIN); pullup('Neutral-Grip Pull-Up', 'la bi.8 ub.8 fa.6', **NEUT)
def weight(g):
    b = lambda i: g.at('hips', i) + g.M[i][0][:, :3] @ V(0, .02, .13); r = lambda s: (lambda i: g.at('hips', i) + g.M[i][0][:, :3] @ V(s * .125, .03, .135)); d = lambda i: b(i) + V(0, -.42, .11)
    for s in (-1, 1): g.move(0, .014, .014, STEEL, r(s), d)
    g.move(0, .34, .34, RUBBER, lambda i: d(i) + V(0, -.12, -.02), lambda i: d(i) + V(0, -.12, .025)); rack(g)
pullup('Weighted Pull Ups', gear=weight)
def assist_band(g): rack(g); y, z = g.bars[0][1:]; f = lambda i: g.sole('L', i, .0, .02); [g.wrap(V(s * .02, y, z), lambda i, s=s: f(i) + V(s * .05, .10, 0), V(0, 0, 1), .03) for s in (-1, 1)]; g.stretch(lambda i: f(i) + V(-.05, .10, 0), f, .04); g.stretch(lambda i: f(i) + V(.05, .10, 0), f, .04)
pullup('Band Assisted Pull-Up', gear=assist_band, base=dict(hfL=6, kbL=8, apL=0, haL=-3, hfR=2, kbR=60))
def foot_box(g): rack(g); q = g.sole('L', 0); r = g.sole('R', 0); c = (q + r) / 2; h = c[1] - .005; g.box([0, h / 2, c[2] + .04], [.55, h, .42], WOOD, .015)
ex('Foot Assisted Pull-Up', PM + ' q.3', [{**LOW, 'bar': (.70, .06), 'lean': 2}, {**UPP, 'lean': -8}], 3.6, (.05, .44, .50, .93), {'pin': (0, 1.72, 0), 'gw': .165, 'th': OV, 'el': (1, -.7, -.1), 'fw': .06, 'fo': 6, 'fy': .30, 'fz': .06, 'kn': (.15, .2, 1)}, arm='bar', barf='sh', root='pin', at='hands', rig='grip', gear=foot_box, camera=(.8, .10, 1))
def assisted(g):
    rack(g); k = lambda i: (g.at('kneeL', i) + g.at('kneeR', i)) / 2 + V(0, -.075, -.10); g.move(1, .40, .30, PAD, lambda i: k(i) + V(0, -.07, 0), k); g.move(1, .06, .06, FRAME, lambda i: k(i) + V(0, -.10, 0), lambda i: V(0, k(i)[1] - .10, -.62)); g.beam([0, 0, -.64], [0, 2.2, -.64], .08); g.box([0, .03, -.4], [.62, .06, .9]); g.tower(-.72, .5, height=2.1)
pullup('Machine Assisted Pull Up', gear=assisted, base=dict(hf=0, kb=88, ha=1, ap=50))
pullup('L-Sit Pull-Up', PM + ' co.7 hf.6', gear=neutral_rack, **{k: v for k, v in NEUT.items() if k != 'gear'}, base=dict(hf=88, kb=5, ha=1, ap=26), low=dict(bar=(.73, .17), lean=2), top=dict(lean=-10))
HOLDK = [dict(bar=(.75, .0), sh=(0, .014, 0), lean=-1), dict(bar=(.75, .0), sh=(0, .014, 0), lean=1)]
pullup('Dead Hang', 'fa la.4 ub.3', keys=HOLDK, sec=4.0, times=HOLD, base=dict(hf=0, kb=8)); pullup('Scapular Pull-Up', 'tp.8 ub la.7', keys=[dict(bar=(.75, .0), sh=(0, .020, 0), lean=0), dict(bar=(.75, .02), sh=(0, -.052, -.018), lean=-8, nod=-6)], sec=2.8, times=REP, base=dict(hf=0, kb=10))
def towels(g):
    y, z = g.grip('L', 0)[1] + .20, g.grip('L', 0)[2]; g.tube([-.78, y, z], [.78, y, z], .0155); [(g.beam([s * .78, 0, z], [s * .78, y + .06, z], .07), g.box([s * .78, .025, z], [.08, .05, 1.0])) for s in (-1, 1)]
    for k in 'LR': x = g.grip(k, 0)[0]; g.fix(1, .055, .028, 0xC9CED1, V(x, y + .018, z), V(x, y - .34, z))
pullup('Towel Hang', 'fa la.5 ub.4', keys=HOLDK, sec=4.0, times=HOLD, base=dict(hf=0, kb=20, pin=(0, 2.24, 0)), gw=.11, th=(0, .5, -1), el=(.3, -1, .2), gear=towels)
ex('Muscle Up', 'la tr.8 ch.7 ub.7 bi.5 co.4', [dict(bar=(.75, .0), lean=2, hf=-6, kb=20), dict(bar=(.70, .16), lean=-16, hf=14, kb=14), dict(bar=(.06, .26), lean=-24, hf=26, kb=20), dict(bar=(-.17, .20), lean=30, hf=30, kb=34, el=(.4, .7, -1)), dict(bar=(-.60, .135), lean=9, hf=0, kb=12, el=(.35, .3, -1)), dict(bar=(-.20, .20), lean=30, hf=20, kb=30, el=(.4, .7, -1)), dict(bar=(.06, .26), lean=-20, hf=10, kb=20)], 4.8, [0, .12, .30, .43, .57, .74, .85], {'pin': (0, H, 0), 'gw': .165, 'th': OV, 'el': (.7, -1, -.2), 'ha': 2, 'ap': 30, 'nod': -6}, arm='bar', barf='sh', root='pin', at='hands', leg='fk', rig='grip', flow=True, gear=rack, camera=(1, .06, .6))
# --- pulldowns, sitting under a pulley
PD = dict(hip=(0, .53, -.30), fw=.12, fo=14, fz=.10, kn=(.3, .4, 1), nod=-4)
def pd_seat(at=straight, y=2.25, dz=.12):
    def g_(g):
        c = g.pad(('pelvis', 'thigh'), UP_, (.36, .40, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .04)); k = g.roller(.62, .118, 'LR', .052, 'thigh', .08)(0); zt = g.at('kneeL')[2] + .40; g.beam([0, .03, c[2]], [0, c[1] - .07, c[2]], .07); g.beam([0, .05, c[2] - .1], [0, .05, zt], .06); g.box([0, .03, c[2]], [.5, .06, .07]); g.beam([0, .03, k[2] + .10], [0, k[1], k[2] + .02], .05)
        zp = g.at('shoulderL')[2] + dz; p = V(0, y, zp); q = g.tower(zt, y, back=1, height=2.35); g.beam([0, y + .05, zt], [0, y + .05, zp], .05); g.pulley = p; from_ = V(0, y, zp); g.cable(q, p) ; at(g, from_)
    return g_
LAT = 'la ub.7 bi.6 rd.4 fa.4 tp.3'
def pd(name, m=LAT, gw=.235, th=OV, el=(1, -.7, -.15), a=(.62, .12), b=(-.02, .175), gear=None, more=.12, base={}, **kw):
    ex(name, m, [dict(bar=a, lean=-6, sh=(0, .012, 0)), dict(bar=b, lean=-17, sh=(0, -.022, -.008))], 3.4, REP, {**PD, 'gw': gw, 'th': th, 'el': el, **base}, **{'arm': 'bar', 'barf': 'sh', 'root': 'fix', 'rig': 'grip', 'gear': gear or pd_seat(lambda g, p: straight(g, p, more)), 'camera': (1, .20, .8), **kw})
pd('Lat Pulldown', gw=.205); pd('Wide-Grip Lat Pulldown', 'la ub.9 rd.5 bi.5 tp.3', gw=.242, el=(1, -.55, -.3), more=.19); pd('Narrow Pulldown', 'la bi.8 ub.7 fa.4', gw=.09, th=UN, el=(.12, -1, .5), b=(-.06, .17))
def vtop(g, p): t = lambda i: g.mid(i) + unit(p - g.mid(i)) * .12; g.cable(p, t); [(g.rod(t, lambda i, k=k: g.grip(k, i), .009), g.handle(k, .06)) for k in 'LR']
pd('Neutral-Grip Lat Pulldown', 'la bi.7 ub.8 fa.4', gw=.045, th=(0, .3, -1), el=(.6, -1, .15), b=(-.06, .19), gear=pd_seat(vtop))
ex('Single-Arm Lat Pulldown', 'la ub.7 bi.6 co.3', [dict(hL=(-.04, .60, .12), lean=-4, side=4), dict(hL=(.05, -.03, .13), lean=-10, side=-4)], 3.2, REP, {**PD, 'thL': (-.3, .1, -1), 'elL': (.6, -1, .0), 'uR': (.46, -1, -.02), 'elR': (.4, 0, -1), 'ebR': 22, 'twR': 96}, armL='ik', root='fix', rig='grip', gear=pd_seat(lambda g, p: g.cable(p, g.d_handle('L', p)), dz=.10), camera=(-1, .20, .8))
def bands_down(y, dz):
    def g_(g):
        z = g.at('shoulderL')[2] + dz; p = V(0, y * g.S, z); g.tube(p - X * .7, p + X * .7, .018, FRAME); [(g.beam([s * .7, 0, z], [s * .7, p[1] + .05, z], .06), g.box([s * .7, .025, z], [.07, .05, .7])) for s in (-1, 1)]; [(g.stretch(p + X * s * .16, lambda i, k=k: g.grip(k, i), .022), g.handle(k, .045, BAND)) for s, k in SIDES_]
        if g.at('kneeL')[1] < .2: g.mat(-.75, .3)
        else: c = g.pad(('pelvis', 'thigh'), UP_, (.36, .40, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .04)); g.post(c)
    return g_
BDK = [dict(h=(.06, .60, .10), th=(-1, .1, -.3), sh=(0, .012, 0)), dict(h=(.10, .0, .13), th=(-.6, .1, -1), sh=(0, -.02, -.006))]
ex('Band Seated Pulldown', LAT, BDK, 3.2, REP, {**PD, 'lean': -4, 'el': (.8, -1, -.1)}, arm='ik', root='fix', rig='grip', gear=bands_down(2.12, .10), camera=(1, .20, .8)); ex('Band Kneeling Pulldown', LAT, BDK, 3.2, REP, {**KN, 'lean': 4, 'el': (.8, -1, -.1)}, arm='ik', rig='grip', gear=bands_down(2.0, .20), camera=(1, .20, .8), **KNEEL)
# machine levers from above
def pd_machine(axle, x=.40, plates=False):
    def g_(g):
        c = g.pad(('pelvis', 'thigh'), UP_, (.36, .40, .08), centre=g.at('hips') * V(0, 1, 1) + V(0, 0, .04)); k = g.roller(.62, .118, 'LR', .052, 'thigh', .08)(0); m = (g.at('shoulderL') + g.at('shoulderR')) / 2; ax = V(0, *(m[1:] + np.array(axle) * g.S)); zt = max(ax[2], g.at('kneeL')[2] + .24)
        g.beam([0, .03, c[2]], [0, c[1] - .07, c[2]], .07); g.beam([0, .05, c[2] - .1], [0, .05, zt], .07); g.box([0, .03, c[2]], [.5, .06, .07]); g.beam([0, .03, k[2] + .10], [0, k[1], k[2] + .02], .05); g.beam([0, .03, zt], [0, ax[1], zt], .08); g.beam([0, ax[1], zt], [0, ax[1], ax[2]], .07); g.beam([-x, ax[1], ax[2]], [x, ax[1], ax[2]], .06); g.box([0, .03, zt], [.8, .06, .08])
        for s, q in SIDES_:
            g.handle(q); f = lambda i, q=q, s=s: V(s * x, *g.grip(q, i)[1:]); g.move(1, .045, .045, FRAME, lambda i, s=s: V(s * x, *ax[1:]), f); g.rod(f, lambda i, q=q: g.grip(q, i), .013)
            if plates: r = lambda i, f=f, s=s: V(s * x, *ax[1:]) * .45 + f(i) * .55; g.move(0, .38, .38, RUBBER, lambda i, r=r, s=s: r(i) + V(s * .05, 0, 0), lambda i, r=r, s=s: r(i) + V(s * .10, 0, 0)); g.rod(lambda i, r=r: r(i), lambda i, r=r, s=s: r(i) + V(s * .16, 0, 0), .022)
        if not plates: g.tower(zt + .10, .5, back=1, height=2.0)
    return g_
def mpd(name, m, a, b, th, el, **mk): ex(name, m, [dict(h=a, lean=-4, sh=(0, .012, 0)), dict(h=b, lean=-9, sh=(0, -.02, -.006))], 3.3, REP, {**PD, 'th': th, 'el': el}, arm='ik', root='fix', rig='grip', gear=pd_machine(**mk), camera=(1, .20, .8))
mpd('Machine Pulldown', LAT, (.02, .58, .12), (.06, -.04, .15), (-.4, .1, -1), (.7, -1, .1), axle=(.42, .70)); mpd('Lever Lateral Wide Pulldown', 'la ub.9 rd.5 bi.5', (.16, .56, .10), (.24, .0, .12), OV, (1, -.6, -.2), axle=(.42, .70), x=.50, plates=True)
def pullover(g):
    n = unit(g.M[0][1][:, :3] @ Z * V(0, 1, 1)); h = g.at('hips'); c = g.pad(('pelvis', 'thigh'), UP_, (.36, .38, .08), centre=h * V(0, 1, 1) + V(0, 0, .09)); b = g.pad(('chest',), n, (.30, .70, .08), centre=g.at('waist') + g.M[0][1][:, :3] @ Y * .18); g.beam([0, .03, c[2]], [0, c[1] - .07, c[2]], .07); g.beam([0, .03, b[2] - .14], [0, b[1] + .25, b[2] - .07], .07); g.box([0, .03, (c[2] + b[2]) / 2], [.07, .06, 1.0]); g.box([0, .03, b[2] - .14], [.95, .06, .07])
    for s, k in SIDES_:
        ax = V(s * .40, *g.at('shoulder' + k)[1:]); g.beam([s * .40, 0, b[2] - .14], [s * .40, ax[1], ax[2] - .02], .05); e = lambda i, k=k: g.at('elbow' + k, i); g.tube(ax - X * .03, ax + X * .03, .04, DARK); d = lambda i, e=e, k=k: np.cross(X, unit((e(i) - g.at('shoulder' + k, i)) * V(0, 1, 1))) * -.062; g.move(1, .045, .045, FRAME, lambda i, ax=ax: ax, lambda i, e=e, s=s, d=d: V(s * .40, *(e(i) + d(i))[1:])); g.move(1, .05, .12, PAD, lambda i, e=e, d=d, s=s: e(i) + d(i) - V(s * .07, 0, 0), lambda i, e=e, d=d, s=s: e(i) + d(i) + V(s * .08, 0, 0)); g.move(1, .04, .04, FRAME, lambda i, e=e, d=d, s=s: V(s * .40, *(e(i) + d(i))[1:]), lambda i, k=k, s=s: V(s * .40, *g.grip(k, i)[1:])); g.rod(lambda i, k=k, s=s: V(s * .40, *g.grip(k, i)[1:]), lambda i, k=k: g.grip(k, i), .013)
    g.bar(.03); g.tower(b[2] - .30, .5, height=1.9)
ex('Machine Lat Pullover', 'la ch.4 tr.3 ub.4', [dict(u=(.06, 1, .20), el=(.1, -.2, 1)), dict(u=(.06, .1, 1), el=(.1, -1, .1)), dict(u=(.08, -1, .14), el=(.1, -.1, -1)), dict(u=(.06, .1, 1), el=(.1, -1, .1))], 3.8, [0, .24, .5, .76], {**SITTING, 'hip': (0, .55, -.30), 'lean': -8, 'eb': 88, 'tw': 95}, root='fix', rig='grip', flow=True, gear=pullover, camera=(1, .22, .8))
# straight arms
ARC = [dict(u=(.02, .38, 1), el=(1, -.4, 0), sh=(0, .012, 0)), dict(u=(.07, -1, .24), el=(.5, 0, -1), sh=(0, -.02, 0))]
def sweep(name, at, y=2.0, tw=92, base={}, **kw): ex(name, 'la tr.4 ch.3 rd.3 co.3', ARC, 3.2, REP, {**ST, 'lean': 22, 'drop': .05, 'eb': 12, 'tw': tw, **base}, rig='grip', gear=ptower(y, at, 1.05), camera=(1, .22, .6), **kw)
sweep('Straight-Arm Lat Pulldown', lambda g, p: straight(g, p, .10)); sweep('Cable Rope Pullover', ropeh, base=dict(lean=28))
