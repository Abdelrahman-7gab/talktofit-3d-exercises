"""Stretches, mobility, posture and simple tests."""
from lib import *
import numpy as np
from sets.a_squat import UP_, SIDES_
from sets.i_raise import SEATB, bench_seat, PRONEI, PIK
from sets.m_core import matf
from sets.k_rows import KN, KNEEL
from gear import FRAME, STEEL, PAD, DARK, RUBBER, WOOD, BAND, STRAP, BLUE
SLOW = [(0, 0), (.06, 0), (.36, 1), (.66, 1), (.94, 0), (1, 0)]; CAM = (1, .22, .6); BY = dict(u=(.16, -1, .04), el=(.3, 0, -1), eb=12, tw=86)
def hold(name, m, a, b, base, sec=6.0, **kw): ex(name, m, [a, b], sec, SLOW, base, **{'root': 'fix', 'rig': 'palm', 'camera': CAM, **kw})
# --- on the floor, sitting
SITF = dict(hip=(0, .110, 0), lean=-25, h=(.27, 0, -.46), el=(.7, 0, -1), hy=-150, bend=6); FLO = dict(root='fix', leg='follow', arm='flat', rig='palm-bend', gear=matf(-.75, 1.0))
A90 = dict(ftR=(-.09, -.012, .46), knR=(1, .12, .30), ftL=(.60, -.022, -.02), knL=(.35, .12, 1), ap=18, pturn=-8, pside=3, twist=5); M90 = dict(ft=(.20, -.035, .47), kn=(.35, 1, .3), ap=20, pturn=0)
ex('90/90 Hip Switches', 'g ab.7 ad.7 hf.5', [A90, M90, mirror(A90), M90], 6.0, [0, .25, .5, .75], {**SITF, 'fw': .1}, flow=True, **FLO, camera=(.6, .3, 1))
ARC = lambda s: dict(uR=(.10, 1, .02), elR=(1, 0, .2), ebR=14, twR=90) if s == 'R' else dict(uL=(.10, 1, .02), elL=(1, 0, .2), ebL=14, twL=90)
ex('Pilates Mermaid', 'ob la.7 co.6', [dict(side=0, uR=(1, .02, .05), ebR=8), dict(side=24, pside=5, uR=(-.18, 1, .04), ebR=20, elR=(1, .1, .2), hL=(.34, 0, .02))], 5.4, SLOW, {**SITF, **A90, 'pturn': -6, 'lean': -2, 'elR': (0, -.2, -1), 'twR': 60, 'hL': (.25, 0, -.03), 'elL': (.15, 0, -1), 'hyL': -80, 'bend': 0}, root='fix', leg='follow', arm='fk', armL='flat', rig='palm', af='w', gear=matf(-.75, 1.0), camera=(.4, .22, 1))
LYB = dict(lean=-90, hf=91, kb=4, ap=14, ha=4, nod=4, u=(.30, -1, -.02), el=(1, 0, -.2), eb=10, tw=175); LYW = dict(root='rest', on=('pelvis', 'chest'), leg='fk', lf='w', af='c', rig='palm', gear=matf(-1.0, 1.15), camera=(1, .25, .5))
ex('Knee Flexion Extension Range of Motion', 'q h.8', [dict(hfR=92, kbR=5, apR=8), dict(hfR=146, kbR=112, apR=2)], 4.6, REP, {**LYB, 'hip': (0, 0, 0)}, **LYW)
CROOK = dict(hf=140, kb=100, ap=-4, ha=5)
ex('Supine Overhead Shoulder Flexion Test', 'la fd.8 tp.5', [dict(u=(.16, -1, .06), eb=8, tw=92, el=(1, 0, -.2)), dict(u=(.12, .25, 1), eb=8, tw=92, el=(1, 0, 0)), dict(u=(.10, 1, .02), eb=8, tw=92, el=(1, -.1, .2)), dict(u=(.12, .25, 1), eb=8, tw=92, el=(1, 0, 0))], 5.6, [0, .25, .5, .75], {**LYB, **CROOK, 'hip': (0, 0, 0)}, flow=True, **LYW)
ex('Abdominals Stretch Variation Four', 'co hf.6 la.5', [dict(bend=0), dict(bend=-7, sh=(0, .03, 0), ap=30)], 6.0, SLOW, {**LYB, 'u': (.10, 1, .10), 'el': (1, -.1, .2), 'tw': 92, 'eb': 8}, **LYW)
def table(y, z0, z1, wide=.62): return lambda g: (g.box([0, y - .04, (z0 + z1) / 2], [wide, .08, z1 - z0], PAD, .03), [g.beam([s * (wide / 2 - .06), 0, z], [s * (wide / 2 - .06), y - .08, z], .05) for s in (-1, 1) for z in (z0 + .1, z1 - .1)], [g.beam([-(wide / 2 - .06), .30, z], [wide / 2 - .06, .30, z], .035) for z in (z0 + .1, z1 - .1)])
hold('Thomas Test Hip Extension', 'hf q.8', dict(hfR=92, kbR=60), dict(hfR=76, kbR=68), {'hip': (0, .715, 0), 'lean': -90, 'nod': 8, 'hfL': 222, 'kbL': 132, 'haL': 0, 'haR': 3, 'apR': 24, 'hL': (.10, 1.10, -.17), 'hR': (-.10, 1.12, -.19), 'th': (0, .2, 1), 'el': (.8, 0, -.4)}, leg='fk', lf='w', arm='ik', hand='w', soft=True, rig='grip', gear=table(.594, -.98, .06), ground=[('pelvis', 'hip', 1, .580)], camera=(1, .15, .4))
ROLL = .15
def roller(g): c = V(0, ROLL / 2, 0); y = g.at('waist') + (g.at('neck') - g.at('waist')) * .68; g.fix(0, ROLL, ROLL, 0x3F5870, [-.23, ROLL / 2, y[2]], [.23, ROLL / 2, y[2]]); g.mat(-1.0, .9)
hold('Thoracic Extension over Foam Roller', 'lb ub.7 ch.4', dict(bend=12, nod=10), dict(bend=-18, nod=-2, lean=-54), {'hip': (0, .150, 0), 'lean': -60, **CROOK, 'hf': 142, 'kb': 104, **HEAD}, leg='fk', lf='w', af='c', gear=roller, ground=[('pelvis', 'hip', 1, .006)], camera=(1, .2, .5))
# --- on the side, on all fours, prone
ex('Open Book Rotation', 'ob ub.6 ch.5', [dict(twist=0, uR=(0, -.02, 1), look=0), dict(twist=20, pturn=2, uR=(0, 1, .35), look=12), dict(twist=48, pturn=8, uR=(-.1, .22, -1), look=30), dict(twist=48, pturn=8, uR=(-.1, .22, -1), look=30), dict(twist=20, pturn=2, uR=(0, 1, .35), look=12)], 6.4, [0, .20, .40, .60, .80], {'pside': 90, 'hf': 84, 'kb': 88, 'ha': 0, 'haR': 1, 'uL': (0, .0, 1), 'shL': (-.045, 0, 0), 'elL': (1, 0, 0), 'ebL': 8, 'twL': 90, 'elR': (1, .1, 0), 'ebR': 8, 'twR': 90, 'floor': .018}, root='rest', ground=[('gripL', 'uL', 1, .016)], on=('pelvis', 'upperL', 'chest'), leg='fk', arm='fk', af='w', flow=True, rig='palm', gear=lambda g: (g.box([.10, .006, .10], [2.0, .012, 1.0], BLUE, .005), 0), camera=(.35, .5, 1))
QW = dict(**{**FOURS, 'at': 'knees'}, lf='w', rig='palm-bend', gear=matf(-.75, .85)); QB = {**QUAD, 'hf': 0, 'h': (.185, 0, .49)}
ex('Cat Camel', 'co lb.8 ub.6', [dict(lean=72, bend=36, nod=26), dict(lean=105, bend=-20, nod=-30)], 5.0, [0, .5], QB, flow=True, **QW)
ex('Quadruped Thoracic Rotation', 'ob ub.8 rd.4', [dict(twist=-26, look=-10, lean=94), dict(twist=40, look=20, lean=90)], 5.0, SLOW, {**QB, **{k + 'R': v for k, v in HEAD.items()}, 'hL': (.14, 0, .47), 'hyL': 34}, **{**QW, 'arm': 'fk', 'armL': 'flat', 'af': 'c', 'camera': (.8, .25, .9)}); ALL[-1]['spec']['modes']['af'] = 'c'
ex('Frog Rock Backs', 'ad g.7 hf.5', [dict(hf=4, lean=88, kb=104), dict(hf=50, lean=81, kb=150)], 4.6, SLOW, {**QB, 'ha': 46, 'hr': 0, 'kb': 94, 'h': (.16, 0, .56), 'nod': -14}, **{**QW, 'camera': (.8, .35, .8)})
PRO = dict(hf=0, kb=2, ap=62, ha=3, nod=0, el=(.5, .2, -1)); PRW = dict(root='rest', on=('pelvis', 'thigh'), leg='fk', arm='flat', rig='palm-bend', gear=matf(-1.15, .75), camera=(1, .2, .5))
UPP = dict(lean=76, bend=-34, hf=-14, nod=-8)
ex('Prone Press Up Spinal Extension', 'lb tr.6 co.5', [dict(lean=89, bend=-6, hf=0, nod=-8), UPP], 4.6, (.05, .42, .56, .94), {**PRO, 'h': (.24, 0, .40)}, **PRW); ex('Abdominals Stretch Variation One', 'co hf.6', [{**UPP, 'bend': -26}, UPP], 6.0, SLOW, {**PRO, 'h': (.22, 0, .43)}, **PRW)
ex('Abdominals Stretch Variation Three', 'co hf.5', [dict(bend=-19), dict(bend=-25, nod=-14)], 6.0, SLOW, {**PRO, 'lean': 84, 'hf': -6, 'nod': -6, 'u': (.12, -1, .12), 'el': (.05, 0, -1), 'eb': 92, 'tw': 180}, **{**PRW, 'arm': 'fk', 'af': 'w', 'rig': 'palm'})
ex('Abdominals Stretch Variation Two', 'co hf.6 fd.4', [dict(bend=-2, lean=0, h=(.16, -.50, .02)), dict(bend=-24, lean=-15, nod=-22, h=(-.03, -.40, -.07))], 6.0, SLOW, {**KN, 'kb': 92, 'ap': 60, 'th': (0, .1, 1), 'el': (.4, 0, -1)}, root='pin', at='knees', leg='fk', lf='w', arm='ik', rig='palm', gear=matf(-.75, .45), camera=(1, .2, .5))
# --- half kneeling
HK = dict(hip=(0, .515, -.02), lean=0, fzR=.44, fzL=-.47, fpL=74, foL=0, foR=3, fwL=.062, fwR=.075, knL=(.05, -.6, 1), knR=(.12, .3, 1)); HKM = matf(-.75, .8)
ex('Half Kneeling Hip Flexor Rock', 'hf q.7 g.4', [dict(), dict(hip=(0, .475, .135), lean=-4)], 3.6, REP, {**HK, **HIPS}, root='fix', rig='palm', gear=HKM, camera=CAM)
def ankle_band(g): A = V(.14, .10, -.95); g.box([.14, .06, -.98], [.12, .12, .10], FRAME); [g.stretch(A, lambda i, s=s: g.at('ankleR', i) + V(s * .045, .015, .02), .03) for s in (-1, 1)]; g.move(1, .10, .035, BAND, lambda i: g.at('ankleR', i) + V(0, .015, .035), lambda i: g.at('ankleR', i) + V(0, .016, .062)); HKM(g)
ex('Banded Ankle Dorsiflexion Mobilization', 'ca ti.6', [dict(), dict(hip=(0, .475, .15), lean=8)], 3.2, REP, {**HK, 'fzR': .40, 'hR': (-.02, -.50, .44), 'hL': (-.20, -.50, .44), 'th': (-1, .2, 0), 'el': (.6, -.2, -.8), 'lean': 6}, root='fix', arm='ik', rig='palm', gear=ankle_band, camera=CAM); ALL[-1]['spec']['base'].update(HIPS); ALL[-1]['spec']['modes'].pop('arm')
def wall(z, h=1.5): return lambda g: (g.box([0, h / 2, z * g.S + .03], [1.5, h, .06], 0xDDE2E6, .01), g.mat(-.75, z * g.S - .02))
ex('Knee to Wall Ankle Dorsiflexion Test', 'ca ti.5', [dict(hip=(0, .515, .0)), dict(hip=(0, .475, .185), lean=6)], 3.6, REP, {**HK, 'fzR': .40, 'lean': 3, 'fzL': -.44, **BY}, root='fix', rig='palm', gear=wall(.695), camera=(1, .2, .35))
# --- standing
ex('Adductor Groin Stretch', 'ad h.5', [dict(hip=(-.02, 0, 0), drop=.09), dict(hip=(-.25, 0, -.03), drop=.155, lean=20)], 6.0, SLOW, {'fw': .285, 'fo': 14, 'kn': (.3, 0, 1), 'lean': 12, **HIPS}, root='high', rig='palm', camera=(.3, .2, 1))
GL = dict(legL='fk', lf='w', stand='R'); OB = dict(fwR=.022, foR=4, knR=(.06, 0, 1))
def rail(g): [g.beam([.62, 0, z], [.62, 1.04 * g.S, z], .045) for z in (-.45, .55)]; g.tube([.62, 1.04 * g.S, -.52], [.62, 1.04 * g.S, .62], .02, STEEL); [g.box([.62, .02, z], [.40, .04, .07]) for z in (-.45, .55)]
ex('Leg Swings (Front to Back)', 'hf h.8 g.6', [dict(hfL=-28, kbL=26, lean=5), dict(hfL=16, kbL=46, apL=-10), dict(hfL=64, kbL=10, lean=-3), dict(hfL=12, kbL=46, apL=-10)], 1.9, None, {**OB, 'apL': 10, 'hR': (.62, 1.06, .10), 'th': (0, 0, 1), 'el': (.6, 0, -1), 'uL': (.35, -1, .05), 'elL': (.4, 0, -1), 'ebL': 16, 'twL': 86, 'drop': .003}, flow=True, root='high', arm='fk', armR='ik', hand='w', soft=True, rig='grip', gear=rail, camera=(-1, .18, .6), **GL)
OUT = dict(u=(1, -.35, .15), el=(0, -.4, -1), eb=12, tw=100)
ex('Single Leg Balance', 'g ca.8 ab.7 co.4', [dict(pside=-1.0, hip=(.006, 0, 0)), dict(pside=1.2, hip=(-.006, 0, .004), uL=(1, -.24, .15), uR=(1, -.46, .15))], 4.0, [0, .5], {**OB, **OUT, 'hfL': 62, 'kbL': 84, 'apL': 14, 'drop': .004}, flow=True, root='bal', rig='palm', camera=(.6, .18, 1), **GL)
ex('Single Leg Balance Reach', 'g q.9 ab.8 h.5', [dict(drop=.006, hfL=16, kbL=98), dict(drop=.085, hfL=64, kbL=6, apL=2, lean=14), dict(drop=.006, hfL=34, kbL=106), dict(drop=.085, hfL=8, haL=50, kbL=6, lean=16, side=-3), dict(drop=.012, hfL=16, kbL=98), dict(drop=.095, hfL=-56, kbL=14, apL=24, lean=34)], 7.2, None, {**OB, **HIPS, 'apL': 8}, flow=True, root='bal', rig='palm', camera=(.8, .2, 1), **GL)
hug = dict(hfL=122, kbL=128, haL=2, apL=10, hL=(.10, 1.13, .39), hR=(-.09, 1.17, .40), drop=-.004, fpR=6, lean=-1); down = dict(hL=(.25, .84, .10), hR=(.25, .84, .10), hfL=0, kbL=4, hfR=0, kbR=4, drop=.004)
ex('Walking Knee Hugs', 'g h.6 ca.5', [dict(hf=0, h=(.25, .84, .10), fw=.05), dict(hip=(.055, 0, 0), fwL=.06, fzL=.30, fyL=.72, fpL=6, fwR=.02, knL=(.1, .8, 1), fpR=8, drop=-.008, hL=(.085, 1.10, .43), hR=(-.05, 1.14, .43), lean=-2)], 5.4, None, {'fw': .05, 'fo': 5, 'th': (-1, .1, 0), 'el': (.7, -.6, -.4)}, root='high', arm='ik', hand='w', soft=True, rig='grip', camera=(1, .16, .7))
e = ALL[-1]; k0, k1 = e['spec']['keys']; e['spec']['keys'] = alt(k0, k1); e['spec']['times'] = ALT
def wall_side(g): x = -(.70 * g.S); g.box([x - .03, 1.05, .10], [.06, 2.1, 1.6], 0xDDE2E6, .01)
ex('Standing Wall Shoulder Opening Stretch', 'ch fd.8 bi.5', [dict(turn=4, twist=2, uL=(1, .02, .02)), dict(turn=24, twist=16, uL=(1, .02, -.30))], 6.0, SLOW, {'fw': .055, 'fzR': .10, 'fzL': -.08, 'elL': (0, -1, -.1), 'ebL': 8, 'twL': 40, **{k + 'R': v for k, v in BY.items()}}, root='high', rig='palm', af='c', gear=wall_side, camera=(.5, .2, 1))
# --- long lunges from the plank
SL = dict(root='fix', arm='mix', palm=True, rig='palm-bend', fast=True, camera=(1, .22, .55)); SB = dict(fw=.075, fo=6, kn=(.1, -.2, 1), th=(0, .2, 1), el=(.6, .1, -.8), hw=(.19, 0, .30), fl=1, fzL=-1.075, fzR=-1.075, fpL=62, fpR=62, nod=-12)
PLK = dict(hip=(0, .405, -.195), lean=78); SPI = dict(hip=(0, .335, -.215), lean=80, fzL=.24, fwL=.165, fpL=0, foL=14, knL=(.5, .4, 1), knR=(.05, -.5, 1)); MIDS = dict(hip=(0, .43, -.20), lean=80, fzL=-.42, fyL=.10, fwL=.12, fpL=44, knL=(.4, 0, 1))
MO = 'hf ad.8 g.7 co.5'; ex('Spiderman Stretch', MO, [PLK, MIDS, SPI, {**SPI, 'hip': (0, .315, -.215)}, MIDS, PLK, mirror(MIDS), mirror(SPI), mirror({**SPI, 'hip': (0, .315, -.215)}), mirror(MIDS)], 8.4, [0, .08, .16, .34, .42, .50, .58, .66, .84, .92], SB, flow=True, **SL)
OPEN = dict(SPI, twist=-46, look=-20, flL=1, h=(.10, .62, .02), hwL=(.19, 0, .30)); 
def tosky(k, s): return {**k, f'fl{s}': 0, f'h{s}': (.14, .61, .0), f'th{s}': (0, 0, 1), f'el{s}': (0, -1, -.2)}
WM = {**SPI, 'flL': .0, 'hL': (.50, .23, .12), 'thL': (0, .1, 1), 'elL': (.5, .5, -.8), 'twist': -20, 'look': -10}; W1 = tosky({**SPI, 'twist': -48, 'look': -22, 'lean': 78, 'hip': (0, .345, -.20)}, 'L'); NEAR = {**SPI, 'hwL': (.21, .07, .30)}; ex('World’s Greatest Stretch', MO + ' ob.8 ub.5', [PLK, MIDS, SPI, NEAR, WM, W1, W1, WM, NEAR, SPI, MIDS], 8.0, [0, .09, .19, .235, .30, .42, .56, .67, .745, .80, .90], SB, flow=True, **SL)
# --- sitting on a bench
SW_ = dict(root='fix', rig='palm', gear=bench_seat, camera=(1, .16, .7)); TH = dict(u=(.16, -1, .30), el=(.5, -.1, -1), eb=48, tw=170)
def seated(name, m, keys, sec=4.6, times=SLOW, base={}, **kw): ex(name, m, keys, sec, times, {**SEATB, 'lean': 1, **TH, **base}, **{**SW_, **kw})
seated('Seated Ankle Circles', 'ti ca.9', [dict(apR=-20), dict(arR=17), dict(apR=32), dict(arR=-17)], 2.6, None, {'hfR': 78, 'kbR': 16, 'haR': 4, 'legz': 0}, flow=True, legR='fk', lf='w'); ALL[-1]['spec']['base'].pop('legz')
seated('Seated Chin Tuck Neck Retraction', 'ne ub.4', [dict(lean=3, bend=8, nod=-15), dict(lean=-1, bend=-3, nod=12)], 4.0); seated('Seated Lateral Neck Flexion Hold', 'ne tp.8', [dict(tilt=0), dict(tilt=30, side=2)], 5.6, SLOW, camera=(.3, .12, 1))
seated('Seated Pelvic Tilt Anterior Posterior', 'lb co.8 hf.4', [dict(lean=15, bend=-20, nod=2), dict(lean=-20, bend=28, nod=2)], 4.4, [0, .5], flow=True)
seated('Seated Shoulder Rolls Scapular Retraction', 'tp ub.9', [dict(sh=(0, .004, .030)), dict(sh=(0, .058, .012)), dict(sh=(0, .034, -.040)), dict(sh=(0, -.018, -.022))], 2.8, None, {**{k: v for k, v in BY.items()}, 'u': (.20, -1, .06)}, flow=True, af='c', camera=(.8, .15, 1))
seated('Seated Thoracic Extension Chest Opener', 'ub ch.7 lb.5', [dict(bend=20, el=(.45, -.35, 1), nod=8), dict(bend=-20, el=(1, -.05, .28), nod=-6)], 5.0, SLOW, {**HEAD}, af='c')
wx = lambda w: dict(wrL=w); FW = dict(uL=(-.05, -.18, 1), elL=(.4, -1, 0), ebL=5, elR=(.7, -1, -.2), thR=(0, 1, 0))
seated('Seated Wrist Extensor Stretch', 'fa', [dict(wrL=12, hR=(-.13, .93, .36)), dict(wrL=62, hR=(-.13, .88, .345))], 5.4, SLOW, {**FW, 'twL': 180}, arm='fk', armR='ik', hand='w', soft=True, camera=(.9, .15, .8)); seated('Seated Wrist Flexor Stretch', 'fa', [dict(wrL=12, hR=(-.13, .93, .36)), dict(wrL=66, hR=(-.13, .88, .345))], 5.4, SLOW, {**FW, 'twL': 4}, arm='fk', armR='ik', hand='w', soft=True, camera=(.9, .15, .8))
def high_seat(g): c = g.at('hips'); y = c[1] - .098; g.box([0, y - .04, c[2] - .10], [.80, .08, .56], PAD, .03); [g.beam([s * .34, 0, c[2] - .10 + z], [s * .34, y - .08, c[2] - .10 + z], .05) for s in (-1, 1) for z in (-.22, .14)]
ex('Seated Hip Rotation Range Test', 'g ab.8 ad.6', [dict(hrR=-34), dict(hrR=36)], 4.6, [0, .5], {'hip': (0, .74, -.20), 'hf': 90, 'kb': 90, 'ha': 5, 'lean': 0, **TH}, flow=True, root='fix', leg='fk', lf='w', rig='palm', gear=high_seat, camera=(.35, .14, 1))
# --- neck
from sets.f_bench import *
ex('Neck Curl', 'ne', [dict(nod=-20), dict(nod=34)], 3.0, REP, {**lying(0), 'nod': 0, 'u': (.55, -1, .02), 'el': (1, 0, -.4), 'eb': 60, 'tw': 170}, gear=lambda g: g.flat_bench(1.22, .27), rig='palm', **LIE(0)); ex('Neck Extension', 'ne tp.6 ub.3', [dict(nod=38), dict(nod=-22)], 3.0, REP, {**PRONEI, **BY, 'u': (.30, -1, .9), 'eb': 20}, rig='palm', **PIK)
# --- walking on the toes, then on the heels
def tw_(fp, L=.17):
    a = {'fzR': L, 'fzL': -L, 'drop': .012, 'fp': fp, 'twist': -3}; b = {'fzR': .0, 'fzL': .0, 'fyL': .07, 'fp': fp, 'drop': .004}; h = [a, b]; return h + [mirror(k) for k in h]
T_, H_ = [{**k, 'drop': k['drop'] - .032} for k in tw_(30)], [{**k, 'drop': k['drop'] - .004, 'lean': 3} for k in tw_(-20)]
ex('Heel and Toe Walks', 'ca ti.9', T_ + T_ + H_ + H_, 6.4, None, {'fw': .045, 'fo': 6, 'kn': (.08, 0, 1), **OUT, 'u': (.45, -1, .05)}, flow=True, root='high', rig='palm', camera=(1, .14, .6))
