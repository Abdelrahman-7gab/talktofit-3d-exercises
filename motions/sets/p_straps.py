"""Suspension trainer. The straps keep their length: the slope of the body follows from where the hands are."""
from lib import *
import numpy as np
from sets.a_squat import UP_, SIDES_
from sets.g_push import plank
from sets.m_core import elbows_on, fore, L_, FL, FEET, UPARM, PALMS as BESIDE
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
YEL = 0xE0B23C; AY = 2.55; BODYL = 1.38; OV, UN = (-1, 0, 0), (1, 0, 0)
def frame(g, z, y=AY, wide=.95):
    y = y * g.S; [(g.beam([s * wide, 0, z], [s * wide, y + .05, z], .07), g.box([s * wide, .025, z], [.08, .05, 1.0])) for s in (-1, 1)]; g.beam([-wide - .03, y + .03, z], [wide + .03, y + .03, z], .07); g.box([0, y - .02, z], [.06, .05, .06], DARK); return V(0, y - .04, z)
def straps(za, hands='LR', feet='', y=AY, wide=.95, ax=0.):
    """Two straps from an anchor at za to handles in the hands or loops around the feet."""
    def g_(g):
        A = frame(g, za * g.S if za is not None else np.mean([g.at('ankle' + k)[2] for k in feet]), y, wide) + V(ax, 0, 0)
        for k in hands: c = g.d_handle(k, A); g.move(1, .024, .006, YEL, lambda i: A, c)
        for k in feet:
            p = lambda i, k=k: g.sole(k, i, -.035, -.03); x = lambda i, k=k: g.M[i][g.J.index('foot' + k)][:, :3] @ X; c = lambda i, p=p: p(i) + unit(A - p(i)) * .16; g.move(1, .024, .006, YEL, lambda i: A, c); b = lambda s, p=p, x=x, k=k: (lambda i: g.sole(k, i, .006, -.03) + x(i) * s * .055)
            for s in (-1, 1):
                if (b(s)(0) - b(-s)(0))[1] > -.06: g.move(1, .024, .006, STRAP, c, b(s))      # a foot on its side hangs from its upper edge
            g.move(1, .03, .008, STRAP, b(-1), b(1))
    return g_
def slope(h, L, A, lo, hi, knees=False, foot=.08):
    """Lean at which the fist h (up, forward in the axes of the trunk) is L away from the anchor A (up, forward of the ankles)."""
    B = BODYL - .872 + .425 if knees else BODYL
    def far(t): t = np.radians(t); u, f = V(0, np.cos(t), np.sin(t)), V(0, -np.sin(t), np.cos(t)); p = V(0, foot, 0) + u * B + u * h[0] + f * h[1]; return np.linalg.norm(p - V(0, *A)) - L
    a, b = lo, hi; fa = far(a)
    if fa * far(b) > 0: return a if abs(fa) < abs(far(b)) else b
    for _ in range(50):
        m = (a + b) / 2
        if far(m) * fa > 0: a = m
        else: b = m
    return a
ST = {'hf': 0, 'kb': 4, 'ha': 3, 'pin': (0, .075, 0)}; SK = dict(root='pin', at='feet', leg='fk', arm='ik', af='c', rig='grip', camera=(1, .20, .6))
# --- facing the anchor, leaning back
AB, LB = (2.50, .84), 1.60
def back(name, m, h1, th, el, h0=(0, .10, .61), keys=None, sec=3.2, times=REP, base={}, k0={}, k1={}, L=LB, feet=None, **kw):
    t0, t1 = slope(h0[1:], L, AB, -62, -5), slope(h1[1:], L, AB, -62, 25); ap = lambda t: -t * .55 if t < 0 else 0
    ex(name, m, [dict(h=h0, lean=t0, ap=ap(t0), th=th[0], el=el[0], **k0), dict(h=h1, lean=t1, ap=ap(t1), th=th[1], el=el[1], **k1)], sec, times, {**ST, 'nod': 4, **base}, gear=straps(AB[1]), **{**SK, **kw}); return t0, t1
NEU = (0, 1, 0); RW = 'ub la.9 rd.6 bi.6 co.4'
back('Suspension Row', RW, (.05, -.22, .10), (NEU, NEU), ((.3, -.6, -1),) * 2); BC = 'bi fa.5 co.4'
back('Suspension Biceps Curl', BC, (-.10, .10, .22), (UN, UN), ((.1, -1, .6),) * 2, h0=(-.02, .06, .60)); back('Suspension Reverse Biceps Curl', 'fa bi.8 co.4', (-.10, .08, .22), (OV, OV), ((.3, -1, .4),) * 2, h0=(-.02, .06, .60))
back('Suspension Face Pull', 'rd ub.8 tp.7 co.4', (.08, .12, .14), ((0, 1, -.05), (.1, .35, -1)), ((.9, -.6, 0), (1, .02, -.35)), h0=(-.05, .10, .60)); FLY = 'rd ub.9 tp.8 co.5'
back('Suspension Y Raise', FLY, (.28, .52, .08), (OV, (-.3, -.1, -1)), ((1, -.4, 0), (1, -.2, -.3)), h0=(-.05, .06, .61)); back('Suspension T Fly', FLY, (.585, .02, .05), (NEU, (0, 1, -.1)), ((1, -.4, 0), (0, -.3, -1)), h0=(-.05, .06, .61))
back('Suspension I Raise', 'tp ub.8 rd.8 co.5 la.3', (.04, .60, .06), (OV, OV), ((1, -.4, 0), (1, 0, .3)), h0=(-.05, .06, .61)); back('Suspension W Fly', FLY, (.22, .16, .02), ((0, 1, -.05), (.2, .3, -1)), ((1, -.5, 0), (.6, -1, -.5)), h0=(-.05, .06, .60)); back('Suspension Shoulder Scarecrow', 'rd ub.8 tp.6 co.4', (.26, .24, .02), (OV, OV), ((1, -.3, 0), (1, .02, -.2)), h0=(.04, .04, .60))
ONE = {**ST, 'uR': (.45, -.85, .1), 'elR': (.8, 0, -.8), 'ebR': 80, 'twR': 90}
def back1(name, m, h1, th, el, h0=(-.10, .10, .60), k0={}, k1={}, za=.84, base={}, **kw):
    t0, t1 = slope(h0[1:], LB, AB, -62, -5), slope(h1[1:], LB, AB, -62, 25); ex(name, m, [dict(hL=h0, lean=t0, ap=-t0 * .55, thL=th[0], elL=el[0], **k0), dict(hL=h1, lean=t1, ap=max(0, -t1 * .55), thL=th[1], elL=el[1], **k1)], 3.2, REP, {**ONE, **base}, gear=straps(za, 'L'), **{**SK, 'arm': 'fk', 'armL': 'ik', 'camera': (-1, .20, .6), **kw})
back1('Suspension Single Arm Row', RW + ' ob.4', (.04, -.22, .10), (NEU, NEU), ((.3, -.6, -1),) * 2, k0=dict(twist=8), k1=dict(twist=-6)); back1('Suspension Single Arm Biceps Curl', BC, (-.10, .10, .22), (UN, UN), ((.1, -1, .6),) * 2, h0=(-.08, .06, .60))
back1('Suspension Power Pull', 'ub fd.7 ob.8 la.7 rd.6 bi.5 co.6', (.05, -.20, .10), (NEU, NEU), ((.3, -.6, -1),) * 2, k0=dict(twist=14, uR=(.3, -.95, .25), ebR=30), k1=dict(twist=-22, uR=(.02, .55, 1), elR=(1, -.3, 0), ebR=8))
# feet out, body level: hanging under the anchor
def inverted(name, m, h1, th, el, h0=(.0, .0, .60), y=.42, **kw):
    a0 = np.degrees(np.arcsin((y - .30) / BODYL)); H = y + .58; ex(name, m, [dict(lean=-90 + a0, h=h0, th=th, el=el), dict(lean=-90 + a0 + np.degrees(np.arcsin(.42 / BODYL)), h=h1, th=th, el=el)], 3.2, REP, {'pin': (0, .075, 1.30), 'hf': 0, 'kb': 4, 'ha': 3, 'ap': 0, 'nod': 6}, gear=straps(.06), **{**SK, 'camera': (1, .20, .5), **kw})
inverted('Suspension Inverted Row', 'ub la.8 rd.7 bi.6 co.5', (.06, -.18, .16), (0, 1, 0), (.4, -.6, -1)); inverted('Suspension Inverted Biceps Curl', 'bi fa.5 ub.4 co.5', (-.10, .08, .22), UN, (.1, -1, .5), h0=(-.02, .0, .60))
# squats and lunges with the hands in the straps
AS = dict(arm='ik', hand='w', soft=True, rig='grip', gear=straps(.95), camera=(1, .20, .7)); G = {'th': NEU, 'el': (.35, -1, -.2), 'h': (.12, 1.08, .58)}
def assist(name, m, keys, sec=3.4, times=LOWER, base={}, **kw): ex(name, m, keys, sec, times, {'fw': .08, 'fo': 12, 'kn': (.3, 0, 1), **G, **base}, **{**AS, 'root': 'high', **kw})
UPS = dict(drop=.004, hip=(0, 0, .16), lean=2, h=(.12, 1.10, .46)); QG = 'q g.9 h.4'
assist('Suspension Squat', QG, [UPS, dict(drop=.27, hip=(0, 0, -.16), lean=22, h=(.12, 1.06, .52))]); assist('Suspension Squat Row', QG + ' ub.8 la.7 bi.5', [{**UPS, 'h': (.24, 1.16, .32), 'hip': (0, 0, .13)}, dict(drop=.27, hip=(0, 0, -.18), lean=22, h=(.12, 1.10, .54))]); assist('Suspension Assisted Hip Hinge', 'h g.9 lb.5', [{**UPS, 'h': (.12, 1.06, .52)}, dict(drop=.045, hip=(0, 0, -.18), lean=62, h=(.12, 1.10, .78), nod=-8)])
ex('Suspension Assisted Jump Squat', QG + ' ca.7', [dict(drop=.24, hip=(0, 0, -.12), lean=22), dict(drop=-.012, fp=26, hip=(0, 0, .05), lean=6), dict(drop=-.165, fy=.21, fp=34, hip=(0, 0, .07), lean=3), dict(drop=.05, hip=(0, 0, .02), lean=10, fp=10)], 1.9, [0, .28, .45, .62], {'fw': .08, 'fo': 12, 'kn': (.3, 0, 1), **G}, flow=True, root='high', fast=True, **AS)
assist('Suspension Assisted Lateral Lunge', 'ad q.9 g.9 ab.5', [{**UPS, 'fw': .05}, dict(fwL=.30, foL=16, fwR=.05, drop=.20, hip=(-.36, 0, -.06), lean=24, h=(.12, 1.06, .56), hL=(.34, 1.06, .52), hR=(-.12, 1.06, .52), knL=(.35, 0, 1))], stepping=True)
assist('Suspension Assisted Reverse Lunge', QG, [{**UPS, 'fw': .055}, dict(fw=.055, fzL=-.66, fpL=58, foL=0, knL=(.05, -.6, 1), drop=.235, hip=(0, 0, -.18), lean=6, h=(.12, 1.06, .48))], stepping=True)
SLG = dict(legL='fk', lf='w', stand='R'); OF = dict(fwR=.018, foR=4, knR=(.08, 0, 1))
assist('Suspension Assisted Single Leg Squat', QG + ' ab.5', [{**UPS, 'hf': 28, 'kb': 20}, dict(drop=.25, hip=(0, 0, -.12), lean=24, hf=84, kb=8, h=(.12, 1.06, .56))], base=OF, **SLG); assist('Suspension Assisted Single Leg Hinge', 'h g.9 ab.5 lb.4', [{**UPS, 'hf': 2, 'kb': 84, 'h': (.12, 1.06, .56)}, dict(drop=.04, hip=(0, 0, -.12), lean=70, hf=-74, kb=8, ap=16, h=(.12, 1.06, .92), nod=-8)], base=OF, **SLG)
assist('Suspension Crossing Balance Lunge', 'g ab.8 q.9 h.4', [{**UPS, 'hf': 24, 'kb': 92, 'ha': 2}, dict(drop=.20, hip=(0, 0, -.06), lean=26, hf=-26, kb=84, ha=-20, h=(.12, 1.06, .56))], base=OF, **SLG)
def rot_(): return [dict(hL=(-.08, 1.36, .56), hR=(.0, 1.36, .56), lean=-16, twist=0)]
ex('Suspension Resisted Rotation', 'ob co.9 fd.4 ub.4', [dict(twist=30, hL=(-.36, 1.30, .40), hR=(.44, 1.38, .40), hip=(.0, 0, -.10), lean=-6, drop=.02), dict(twist=-30, hL=(.44, 1.38, .40), hR=(-.36, 1.30, .40), hip=(.0, 0, -.10), lean=-6, drop=.02)], 3.6, REP, {'fw': .13, 'fo': 14, 'kn': (.2, 0, 1), 'th': NEU, 'el': (.7, -1, -.1)}, **{**AS, 'root': 'high', 'gear': straps(1.05), 'camera': (.75, .22, 1)})
# --- facing away, leaning forward
AF, LF = (2.50, .90), 1.66
def front(name, m, h1, th, el, h0=(-.02, .02, .60), sec=3.2, times=REP, base={}, k0={}, k1={}, knees=False, L=LF, A=AF, **kw):
    t0, t1 = slope(h0[1:], L, A, 5, 70, knees), slope(h1[1:], L, A, 5, 76, knees); ap = lambda t: -min(t, 24) * 1. if not knees else 50; pi = {'pin': (0, .056, 0), 'kb': 86} if knees else {}
    f = lambda t: dict(lean=t, ap=-min(t, 28) if not knees else 50); hold = dict(hf=0) 
    ex(name, m, [dict(h=h0, th=th[0], el=el[0], **f(t0), **k0), dict(h=h1, th=th[1], el=el[1], **f(t1), **k1)], sec, times, {**ST, 'pin': (0, .020, .16), **pi, 'nod': -6, **base}, gear=straps(A[1]), **{**SK, 'at': 'knees' if knees else 'balls', **kw}); return t0, t1
PR = 'ch tr.8 fd.7 co.6'; IN2 = (OV, OV); EO = ((.9, -.4, -.4),) * 2
front('Suspension Chest Press', PR, (.14, -.08, .12), IN2, EO); front('Suspension Chest Fly', 'ch fd.6 co.7', (.50, -.02, .20), (NEU, NEU), ((1, -.5, 0), (.2, -.3, -1)), h0=(-.04, .0, .60)); front('Suspension Split Fly', 'ch fd.6 co.7', (.50, -.02, .20), (NEU, NEU), ((1, -.5, 0), (.2, -.3, -1)), h0=(-.04, .0, .60), base=dict(fwL=.07, fzL=.62, foL=4, knL=(.1, .3, 1), hfR=-4), at='ballR', legL='plant')
front('Suspension Single Leg Chest Press', PR + ' g.3', (.14, -.08, .12), IN2, EO, base=dict(hfL=-16, kbL=22, apL=14), at='ballR'); front('Suspension Clock Press', PR, (.14, -.08, .12), IN2, EO, k1=dict(hL=(.46, .16, .24), elL=(.4, -.8, -.6)))
front('Suspension Standing Triceps Extension', 'tr co.6 ch.3', (-.08, .20, .20), IN2, ((.15, -.2, 1), (.15, .1, 1)), h0=(-.04, .14, .59)); front('Suspension Kneeling Triceps Extension', 'tr co.6 ch.3', (-.08, .20, .20), IN2, ((.15, -.2, 1), (.15, .1, 1)), h0=(-.04, .14, .59), knees=True, A=(2.5, .70), L=1.86); front('Suspension Kneeling Rollout', 'co la.6 tr.4 fd.4', (-.02, .56, .20), IN2, ((1, -.4, 0),) * 2, h0=(-.02, -.22, .55), knees=True, A=(2.5, .55), L=1.86, sec=3.8)
front('Suspension Single Arm Chest Press', PR + ' ob.5', (.14, -.08, .12), IN2, EO); e = ALL[-1]; e['gear'] = straps(AF[1], 'L'); e['spec']['modes'].update(arm='fk', armL='ik'); e['spec']['base'].update(uR=(.45, -.85, .1), elR=(.8, 0, -.8), ebR=80, twR=90); e['camera'] = (-1, .2, .6)
STN = {'fw': .055, 'fo': 4, 'fzR': .30, 'fzL': -.38, 'fpL': 38, 'kn': (.08, -.1, 1), 'drop': .055, 'af': 0}; STN.pop('af')
ex('Suspension Chest Stretch', 'ch fd.7 bi.3', [dict(hip=(0, 0, .02), lean=6), dict(hip=(0, 0, .10), lean=13)], 5.0, HOLD, {**STN, 'u': (1, .10, -.16), 'el': (0, -.5, -1), 'eb': 22, 'tw': 60}, root='high', rig='grip', af='c', gear=straps(-.45), camera=(.8, .2, 1))
# --- feet in the straps
FY = .34
def fplank(h0=.512): a, bk, L = plank(0, FY - .12, h0); return a, V(0, 0, 0)
def hands_floor(name, m, keys, sec=3.2, times=REP, base={}, feet='LR', **kw): ex(name, m, keys, sec, times, {'h': (.20, 0, .02), 'el': (.6, .1, -.8), 'nod': -10, 'ha': 2, 'kb': 4, **base}, **{'root': 'pin', 'at': 'shoulders', 'leg': 'fk', 'arm': 'flat', 'gear': straps(None, '', feet), 'camera': (1, .20, .45), **kw})
SY = .505; al = np.degrees(np.arcsin((SY - FY - .02) / BODYL)); P0 = dict(lean=90 - al, pin=(0, SY, 0), hf=0, kb=4, ap=34)
hands_floor('Suspension High Plank', 'co fd.5 tr.3 g.3', [P0, dict(P0, bend=2)], 4.0, HOLD); lowS = .235; al2 = np.degrees(np.arcsin((lowS - FY - .02) / BODYL)); PUSH = dict(lean=90 - al2, pin=(0, lowS, .10), hf=0, kb=4, ap=34)
hands_floor('Suspension Feet Elevated Push-Up', 'ch fd.9 tr.7 co.7', [P0, PUSH], 3.0, (.05, .46, .52, .93), dict(h=(.27, 0, .06)))
TUCK = dict(lean=96, pin=(0, SY, .02), hf=112, kb=138, ap=30, bend=8); PIKE = dict(lean=137, pin=(0, SY - .02, .02), hf=84, kb=4, ap=30, nod=-20)
hands_floor('Suspension Knee Tuck', 'co hf.7 fd.4', [P0, TUCK]); hands_floor('Suspension Pike', 'co hf.6 fd.6', [P0, PIKE], 3.6); ex_ = hands_floor('Suspension Atomic Push-Up', 'co ch.9 tr.7 fd.7 hf.6', [P0, PUSH, P0, TUCK], 4.6, None, dict(h=(.27, 0, .06)), flow=True)
u1, w1 = dict(hfL=122, kbL=136, apL=30), dict(hfR=122, kbR=136, apR=30); half = dict(hf=66, kb=78); UP = {**P0, 'lean': P0.get('lean', 82) + 10, 'hfL': P0.get('hf', 0) + 14, 'hfR': P0.get('hf', 0) + 14}; hands_floor('Suspension Mountain Climber', 'co hf.9 fd.5', [{**UP, **u1}, {k: v for k, v in {**UP, **half}.items() if k not in ('hfL', 'hfR')}, {**UP, **w1}, {k: v for k, v in {**UP, **half}.items() if k not in ('hfL', 'hfR')}], 1.6, None, flow=True)
def bs(th, up=.235): s = .056 + up * np.cos(np.radians(th)); a = np.degrees(np.arcsin((s - FY - .02) / L_)); return dict(lean=90 - a, ap=34, **fore(th))
ex('Suspension Body Saw', 'co fd.6 la.4 g.3', [bs(-8), bs(30)], 3.4, REP, {'kb': 4, 'ha': 2, 'nod': -8, 'tw': 180, 'pin': (0, .056, 0)}, root='pin', at='elbows', leg='fk', gear=straps(None, '', 'LR'), camera=(1, .20, .45))
def shoulder_press(): return [dict(lean=140, pin=(0, .50, .0), hf=87, nod=-20), dict(lean=138, pin=(0, .29, .05), hf=66, nod=-30)]
hands_floor('Suspension Inverted Shoulder Press', 'fd sd.7 tr.8 co.5 tp.4', shoulder_press(), 3.2, (.05, .46, .52, .93), dict(h=(.25, 0, .05), ap=30))
# on the back, heels in the loops
SUP = dict(rig='palm-flat', root='pin', at='back', axes=(0, 1, 1), leg='fk', lf='w', camera=(1, .2, .5), gear=lambda g: (straps(None, '', 'LR')(g), g.mat(-1.5, -.2))); LY = {**PALMS, 'pin': (0, .042, -1.03), 'ha': 2}
ex('Suspension Hamstring Curl', 'h g.7 ca.4 co.4', [{**down_(11), 'hf': 86, 'kb': 4, 'ap': -6, 'nod': 14, 'bend': 0}, {**down_(34), 'hf': 150, 'kb': 106, 'ap': -6, 'nod': 38, 'bend': 6}], 3.2, REP, LY, **SUP); ex('Suspension Hip Press', 'g h.9 co.4', [{**down_(-4.8), 'hf': 136, 'kb': 86, 'ap': -6}, {**down_(32), 'hf': 140, 'kb': 84, 'ap': -6, 'nod': 36, 'bend': 5}], 3.0, REP, LY, **SUP)
ex('Suspension Hamstring Stretch', 'h ca.5', [dict(hfL=140, kbL=6), dict(hfL=156, kbL=4)], 5.0, HOLD, {**BESIDE, 'hip': (0, 0, -.6), 'lean': -88.5, 'nod': 4, 'hfR': 91, 'kbR': 5, 'haL': 2, 'ap': -4}, rig='palm-flat', root='rest', on=('pelvis', 'chest'), af='c', leg='fk', lf='w', gear=lambda g: (straps(None, '', 'L')(g), g.mat(-1.5, .4)), camera=(1, .2, .5))
# one foot in the loop behind
RL = dict(legL='fk', lf='w', stand='R', root='high', rig='palm', camera=(1, .2, .6), gear=straps(None, '', 'L')); RB = {**OF, 'fzR': .22, 'uL': (.2, -1, .1), 'uR': (.2, -1, .1), 'el': (.3, 0, -1), 'eb': 20}
RUNA = dict(uR=(.15, -.9, -.35), ebR=70, uL=(.12, -.7, .75), ebL=80)
ex('Suspension Lunge', 'q g.9 h.4 ab.4', [dict(drop=.012, lean=2, hfL=-22, kbL=66, apL=30, **{'hip': (0, 0, .16)}), dict(drop=.215, lean=12, hfL=-46, kbL=62, apL=34, hip=(0, 0, .08), **RUNA)], 3.4, LOWER, RB, **RL)
ex('Suspension Sprinter Start', 'q g.9 hf.5 ca.4', [dict(drop=.19, lean=46, hfL=-58, kbL=62, apL=30, hip=(0, 0, .08), **RUNA), dict(drop=-.002, lean=8, hfL=50, kbL=96, apL=10, hip=(0, 0, .22), fpR=10, uL=(.15, -.9, -.35), ebL=70, uR=(.12, -.7, .75), ebR=80)], 2.6, REP, RB, **{**RL, 'gear': straps(None, '', 'L')})
ex('Suspension Half Kneeling Hip Flexor Stretch', 'hf q.7', [dict(hip=(0, .50, .02), lean=2), dict(hip=(0, .47, .13), lean=-4)], 5.0, HOLD, {'fwR': .075, 'fzR': .50, 'knR': (.15, .3, 1), 'legx': 0, 'hfL': -4, 'kbL': 120, 'apL': 30, **{k: v for k, v in HIPS.items()}}, root='fix', leg='plant', legL='fk', lf='w', rig='palm', gear=lambda g: (straps(None, '', 'L')(g), g.mat(-.5, .8)), camera=(1, .2, .6)); ALL[-1]['spec']['base'].pop('legx')
ex('Suspension Side Plank', 'ob co.9 ab.5 g.4', [dict(), dict(side=-1.5)], 4.0, HOLD, {'pside': 84, 'uL': (0, -1, 0), 'elL': (0, 0, -1), 'ebL': 90, 'twL': 180, 'ha': 0, 'kb': 3, 'ap': 20, 'pin': (.62, FY, 0), **UPARM}, root='pin', at='ankleL', leg='fk', gear=straps(None, '', 'LR', wide=1.35, ax=.74), camera=(.25, .22, 1), ground=[('fore1L', 'pside', None, 0)])
# burpee on one leg
from sets.n_power import PL, BU
o = lambda **m: m
ex('Suspension Burpee', 'q ch.7 co.8 g.8 fd.6 tr.5', [dict(hip=(0, .950, -.015), lean=2, h=(.06, -.56, .12), hfL=-34, kbL=78), dict(hip=(0, .46, -.27), lean=82, fl=1, hfL=-74, kbL=22, nod=-14), dict(hip=(0, .49, -.20), lean=85, fl=1, fzR=-.50, fyR=.10, fpR=50, hfL=-78, kbL=12, nod=-10), dict(hip=(0, .415, -.195), lean=78, fl=1, fzR=-1.0, fpR=62, knR=(.05, -.3, 1), hfL=-84, kbL=6, nod=-10), dict(hip=(0, .49, -.20), lean=85, fl=1, fzR=-.50, fyR=.10, fpR=50, hfL=-78, kbL=12, nod=-10), dict(hip=(0, .46, -.27), lean=82, fl=1, hfL=-74, kbL=22, nod=-14)], 4.4, [0, .20, .33, .46, .60, .74], {'hw': (.19, 0, .30), 'fwR': .03, 'foR': 5, 'knR': (.2, 0, 1), 'th': (0, .2, 1), 'el': (.6, -.2, -.9), 'ap': 24}, root='fix', arm='mix', palm=True, rig='palm-bend', legL='fk', lf='w', flow=True, fast=True, gear=lambda g: strap_far(g), camera=(1, .2, .55))
def strap_far(g):
    A = frame(g, -.55); k = 'L'; p = lambda i: g.sole(k, i, -.035, -.03); c = lambda i: p(i) + unit(A - p(i)) * .16; x = lambda i: g.M[i][g.J.index('footL')][:, :3] @ X; g.move(1, .024, .006, YEL, lambda i: A, c); b = lambda s: (lambda i: g.sole(k, i, .006, -.03) + x(i) * s * .055); [g.move(1, .024, .006, STRAP, c, b(s)) for s in (-1, 1)]; g.move(1, .03, .008, STRAP, b(-1), b(1))
