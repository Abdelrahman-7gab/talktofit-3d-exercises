"""Exercises on machines from gym3d. The machine stands first, then the body is fitted to it."""
from lib import *
from gym import Piece, spread, cloud
from body import length
SIDE = lambda k: -1 if k == 'L' else 1
UP, I3 = V(0, 1, 0), np.eye(3)

# --- rower: the seat and the handle go with the body
def rowing(name, sec, split=(.17, .34, .47, .70)):
    P = Piece('rower'); seat = P.spot('^seat'); hs = P.spots('^handle'); q = np.radians(45); rest = P.point(seat['mid'], 1, stroke=0) - seat['mid']; top, n = P.pad(seat, UP); mid = (hs[0]['mid'] + hs[1]['mid']) / 2; out = V(0, .60, .93)
    z = lambda sw, p: -.26 - (.55 - 1.75 * (1 - p['S'])) * sw; heel = V(0, .175, 0); up = V(0, np.cos(q), -np.sin(q)); along = V(0, np.sin(q), np.cos(q))
    step = lambda k, sw, p: (heel + V(SIDE(k) * .13, 0, 0) + along * .150 + up * .012, up, along)
    hold = lambda k, sw, p: (V(SIDE(k) * .205, p['hw' + k][1] - .4 * (1 - p['S']), p['hw' + k][2] + (1 - p['S']) * (1.75 * sw - .5 * (1 - sw))), V(-SIDE(k), .08, 0))
    sit = [(('pelvis',), lambda sw, p: (top, UP)), ('hips', lambda sw, p: V(0, 0, z(sw, p)), (0, 0, 1))]
    K = [dict(sw=0, hw=(0, .735, .495), lean=32, bend=9), dict(sw=.72, hw=(0, .76, -.02), lean=20, bend=4), dict(sw=1, hw=(0, .82, -.655), lean=-20, bend=0, el=(.55, -.35, -1)), dict(sw=.98, hw=(0, .765, -.18), lean=4, bend=3), dict(sw=.50, hw=(0, .745, .18), lean=27, bend=7)]
    def g_(g):
        g.place(P, skip=(1, 2)); g.carry('gym-rower-1', lambda i: (I3, V(0, 0, g.at('hips', i)[2] - seat['mid'][2]))); r = unit(out - mid)
        def way(i): c = g.mid(i); d = unit(out - c); R = rot(X, np.degrees(np.arctan2(r[1], r[2]) - np.arctan2(d[1], d[2]))); return R, c - R @ mid
        g.carry('gym-rower-2', way); g.move(0, .012, .012, 0x8D969B, lambda i: out, lambda i: g.mid(i) + unit(out - g.mid(i)) * .03)
    fit(name, K, dict(hip=(0, .52, -.3), kn=(.10, 1, .3), el=(.55, -.7, -.7), nod=-4, fo=3), times=[0, *split], seconds=sec, root='sit', still=False, sit=sit, arm='on', hold=hold, leg='on', step=step, fast=True, gear=g_)
rowing('Steady-State Rowing Machine', 2.6); rowing('Rowing Intervals', 2.1); rowing('Rowing Sprint', 1.7, (.19, .38, .50, .72))

# --- helpers
def centred(name, x, turn=0, **kw): R = yaw(turn); return Piece(name, -(R @ V(x, 0, 0)), turn, **kw)
def bigger(p, sw, k): return float(np.clip(sw + (1 - p['S']) * k, -.25, 1))          # a smaller body starts further into the way of the machine
def lean_of(P, s, **drive):
    """Lean of a trunk that lies along the long side of a pad."""
    a = P.group(s['group'], **drive)[:, :3] @ s['axes'][0]; a = a if a[1] > 0 else -a; return float(np.degrees(np.arctan2(a[2], a[1])))
def pads(P, *who):
    """Constraints for root='sit': (names of the skin, spot, where its face looks, sweep or None)."""
    def one_(s, look, f):
        def at(sw, p): d = f(sw, p) if f else {}; M = P.group(s['group'], **d)[:, :3]; return (*P.face(s, look, **d), M @ s['axes'][0], M @ s['axes'][1], s['half'][0], s['half'][1])
        return at
    return [(names, one_(s, V(*look), f)) for names, s, look, f in who]
def shin_drive(P, g_, key, roller, off, sides='LR'):
    """Moves the arm of a leg machine so that its roller stays against the shins. off: from the line of the shin to the middle of the roller, + in front. sides: the legs it follows."""
    s = P.spot(roller); T = np.linspace(0, 1, 49); R = np.array([P.point(s['mid'], s['group'], **{key: t}) for t in T])
    def at(i):
        k = sum(g_.at('knee' + w, i) for w in sides) / len(sides); d = unit((sum(g_.at('ankle' + w, i) for w in sides) / len(sides) - k) * V(0, 1, 1)); front = V(0, d[2], -d[1]); q = (R - k) @ front; o = np.argsort(q); return float(np.interp(off, q[o], T[o]))
    return at

# --- 45 degree leg press: the back lies still, the plate comes down to the feet
GRIPS = dict(x=.265, y=.50, z=-.70)
def side_grips(g):
    for s in (-1, 1): a, z_ = V(s * GRIPS['x'], GRIPS['y'], GRIPS['z']), .065; g.tube(a - Z * z_, a + Z * z_, .016, 0x24282C); g.tube(a + Z * z_, V(s * .15, a[1] - .07, a[2] + z_), .012); g.tube(a - Z * z_, V(s * .15, a[1] - .07, a[2] - z_), .012)
def press45(name, single=False):
    P = Piece('leg-press-45', turn=180); plate, back, seat, hs = P.spot('^sled', 'grip'), P.spot('^back'), P.spot('^seat'), P.spots('^release')
    sled = lambda p, k=None: dict(sled=bigger(p, p['swR'], 3.0))
    def step(k, sw, p):
        s = SIDE(k)
        if single and k == 'L': return V(-.64 * p['S'], .012, -.10), UP, V(-.15, 0, 1)
        c, n = P.face(plate, (0, -1, -1), **sled(p)); along = V(0, .7071, -.7071); return c + V(s * (.13 if not single else .07) * p['S'], 0, 0) + along * .0 - n * .0, n, along
    hold = lambda k, sw, p: (V(SIDE(k) * GRIPS['x'], GRIPS['y'], GRIPS['z'] - .20 * (1 - p['S'])), V(0, .45, 1))
    fit(name, [dict(sw=-.18 if single else -.23), dict(sw=.74)], {**dict(hip=(0, .56, -.55), lean=lean_of(P, back), bend=4, kn=(.30, 1, -.35), el=(.7, -.8, -.4), nod=16, fo=8), **(dict(knL=(1.2, .7, .3), foL=0) if single else {})}, times=None, root='sit', sit=pads(P, (('chest', 'pelvis'), back, (0, 1, 1), None), (('pelvis', 'thigh'), seat, UP, None)), leg='on', step=step, arm='on', hold=hold,
        gear=lambda g: (g.place(P, sled=lambda i: sled(g.W[i]['p'])['sled']), side_grips(g)), camera=(1, .22, .35))
press45('Machine Leg Press'); press45('Machine 45 Degree Single Leg Press', True)

# --- calf press on the same machine: the legs stay long, the plate follows the balls of the feet
def calf_press():
    P = Piece('leg-press-45', turn=180); plate, back, seat, hs = P.spot('^sled', 'grip'), P.spot('^back'), P.spot('^seat'), P.spots('^release'); n = V(0, -.7071, -.7071); along = V(0, .7071, -.7071)
    def foot(p):
        """Up, along the toes, from the ball of the foot to the ankle."""
        a = np.radians(p['fpR']); toes = along * np.cos(a) - n * np.sin(a); up = n * np.cos(a) + along * np.sin(a); b = p['b']; lift = n * max(0., np.sin(a)) * (b.toe - b.ball[2]) * .75; return up, toes, up * b.p['ankleR'][1] - toes * (b.ball[2] - b.p['ankleR'][2]) + lift, lift
    def sled(p):
        a = foot(p)[2] @ n; r = foot({**p, 'fpR': 0})[2] @ n; return bigger(p, .14 - (a - r) / .5, 2.6)
    def step(k, sw, p):
        c, _ = P.face(plate, n, sled=sled(p)); up, toes, _, lift = foot(p); b = p['b']; ball = c + V(SIDE(k) * .155 * p['S'], 0, 0) - along * .30 + lift; return ball + toes * (.5 * (b.toe + b.heel) - b.ball[2]), up, toes
    fit('Calf Press', [dict(fpR=-16, fpL=0), dict(fpR=34, fpL=0)], dict(hip=(0, .56, -.55), lean=lean_of(P, back), bend=4, kn=(.10, 1, -.35), el=(.7, -.8, -.4), nod=16), root='sit', sit=pads(P, (('chest', 'pelvis'), back, (0, 1, 1), None), (('pelvis', 'thigh'), seat, UP, None)), leg='on', step=lambda k, sw, p: step(k, sw, p), arm='on',
        hold=lambda k, sw, p: (V(SIDE(k) * GRIPS['x'], GRIPS['y'], GRIPS['z'] - .20 * (1 - p['S'])), V(0, .45, 1)), gear=lambda g: (g.place(P, sled=lambda i: sled(g.W[i]['p'])), side_grips(g)), camera=(1, .22, .35))
calf_press()

# --- hack squat: the back goes down with the sled
def hack():
    P = Piece('hack-squat'); plate, back, sh, hs = P.spot('^footplate'), P.spot('^back'), P.spots('^shoulder', least=.02), P.spots('^sled .foam'); d = V(0, -.7071, .7071); f = lambda sw, p: dict(sled=bigger(p, sw, 2.7))
    step = lambda k, sw, p: (P.face(plate, UP)[0] + V(SIDE(k) * .15 * p['S'], 0, 0) + unit(V(0, .56, .83)) * .06, P.face(plate, UP)[1], V(0, .56, .83))
    hold = lambda k, sw, p: P.grab(hs[0 if k == 'L' else 1], (-SIDE(k), 0, 0), **f(sw, p))
    sit = pads(P, (('chest', 'pelvis'), back, (0, 1, 1), f)) + [('shoulders', lambda sw, p: P.point(sh[0]['mid'] + d * (sh[0]['half'][2] + .062 * p['S']), 1, **f(sw, p)), tuple(d))]
    fit('Machine Hack Squat', [dict(sw=.10), dict(sw=.80)], dict(hip=(0, .85, .3), lean=-45, bend=2, kn=(.35, .5, 1), el=(1, -.3, .5), nod=20, fo=10), root='sit', still=False, sit=sit, leg='on', step=step, arm='on', hold=hold, gear=lambda g: g.place(P, sled=lambda i: f(g.W[i]['p']['swR'], g.W[i]['p'])['sled']), camera=(1, .22, .5))
hack()

# --- pendulum squat: the arm swings from high behind the back
def pendulum():
    P = Piece('pendulum-squat', turn=180); back = P.spots('^pads', least=.1)[0]; sh = [s for s in P.spots('^pads', least=.02) if abs(s['mid'][0]) > .1]; hs = P.spots('^arm .foam'); f = lambda sw, p: dict(swing=bigger(p, sw, 2.2)); n = V(0, .891, -.454); along = V(0, .454, .891)
    step = lambda k, sw, p: (V(SIDE(k) * .14 * p['S'], .357, .455) + along * .05, n, along)
    hold = lambda k, sw, p: P.grab(hs[0 if k == 'L' else 1], (0, 0, 1), **f(sw, p))
    down = lambda sw, p: P.group(1, **f(sw, p))[:, :3] @ -unit(back['axes'][0] * np.sign(back['axes'][0][1]))
    sit = pads(P, (('chest', 'pelvis'), back, (0, 0, 1), f)) + [('shoulders', lambda sw, p: P.point(sh[0]['mid'], 1, **f(sw, p)) + down(sw, p) * (sh[0]['half'][2] + .078 * p['S']), (0, 1, 0))]
    K = [dict(sw=s, lean=lean_of(P, back, swing=s)) for s in (.10, .86)]
    fit('Pendulum Squat / V-Squat', K, dict(hip=(0, .95, .1), bend=2, kn=(.35, .3, 1), el=(1, -.6, .2), nod=28, fo=10), root='sit', still=False, sit=sit, leg='on', step=step, arm='on', hold=hold, gear=lambda g: g.place(P, swing=lambda i: f(g.W[i]['p']['swR'], g.W[i]['p'])['swing']), camera=(1, .22, .5))
pendulum()

# --- leg extension, seated and lying leg curl
def extension():
    P = centred('leg-extension', .255); seat, back, hs = P.spot('^seat'), P.spot('^back'), P.spots('^frame', 'grips')
    fit('Machine Leg Extension', [dict(kb=80, ap=-5), dict(kb=12, ap=-12)], dict(hip=(0, .72, -.05), lean=-34, bend=4, hf=99, ha=3, nod=14, el=(.6, -.3, -1)), root='sit', press=.022, own=lambda S: {'sh': (0, -.35 * (1 - S), 0), 'hf': 99 + 80 * (1 - S)}, sit=pads(P, (('chest', 'pelvis'), back, (0, 0, 1), None), (('pelvis', 'thigh'), seat, UP, None)), leg='fk', lf='w', arm='on', hold=lambda k, sw, p: P.grab(hs[0 if k == 'L' else 1], (0, 0, 1)),
        gear=lambda g: g.place(P, move=shin_drive(P, g, 'move', '^shin roller', .120)), camera=(1, .22, .8))
extension()
def extension_single():
    """One leg works, the other stays in the start pose; the roller follows the working shin."""
    P = centred('leg-extension', .255); seat, back, hs = P.spot('^seat'), P.spot('^back'), P.spots('^frame', 'grips')
    fit('Machine Single Leg Extension', [dict(kbR=80, apR=-5), dict(kbR=12, apR=-12)], dict(hip=(0, .72, -.05), lean=-34, bend=4, hf=99, ha=3, kbL=80, apL=-5, nod=14, el=(.6, -.3, -1)), root='sit', press=.022, own=lambda S: {'sh': (0, -.35 * (1 - S), 0), 'hf': 99 + 80 * (1 - S)}, sit=pads(P, (('chest', 'pelvis'), back, (0, 0, 1), None), (('pelvis', 'thigh'), seat, UP, None)), leg='fk', lf='w', arm='on', hold=lambda k, sw, p: P.grab(hs[0 if k == 'L' else 1], (0, 0, 1)),
        gear=lambda g: g.place(P, move=shin_drive(P, g, 'move', '^shin roller', .120, 'R')), camera=(1, .22, .8))
extension_single()
def seated_curl():
    P = centred('seated-leg-curl', .265); seat, back, hs = P.spot('^seat'), P.spot('^back'), P.spots('^thigh pad', 'grips', .004)
    fit('Seated Leg Curl', [dict(kb=10, ap=-10), dict(kb=104, ap=-6)], dict(hip=(0, .66, -.2), lean=-34, bend=4, hf=99, ha=3, nod=14, el=(.8, -.8, -.3)), root='sit', press=.022, sit=pads(P, (('chest', 'pelvis'), back, (0, 0, 1), None), (('pelvis', 'thigh'), seat, UP, None)), leg='fk', lf='w', arm='on', hold=lambda k, sw, p: P.grab(hs[0 if k == 'L' else -1], (0, 1, 0)),
        gear=lambda g: g.place(P, move=shin_drive(P, g, 'move', '^ankle roller', -.135)), camera=(1, .22, .8))
seated_curl()
def seated_single_curl():
    P = centred('seated-leg-curl', .265); seat, back, hs = P.spot('^seat'), P.spot('^back'), P.spots('^thigh pad', 'grips', .004)
    fit('Seated Single Leg Curl', [dict(kbR=10, apR=-10), dict(kbR=104, apR=-6)], dict(hip=(0, .66, -.2), lean=-34, bend=4, hf=99, ha=3, nod=14, el=(.8, -.8, -.3), kbL=10, apL=-10), root='sit', press=.022, sit=pads(P, (('chest', 'pelvis'), back, (0, 0, 1), None), (('pelvis', 'thigh'), seat, UP, None)), leg='fk', lf='w', arm='on', hold=lambda k, sw, p: P.grab(hs[0 if k == 'L' else -1], (0, 1, 0)),
        gear=lambda g: g.place(P, move=shin_drive(P, g, 'move', '^ankle roller', -.135, 'R')), camera=(1, .22, .8))
seated_single_curl()
def lying_curl():
    P = centred('lying-leg-curl', .222, 180); hip = max(P.spots('^bench', least=.1), key=lambda s: s['mid'][2]); chest = min(P.spots('^bench', least=.1), key=lambda s: s['mid'][2]); hs = P.spots('^frame', 'grips')
    fit('Lying Leg Curl', [dict(kb=6), dict(kb=104)], dict(hip=(0, .72, -.1), lean=80, bend=21, hf=13, ha=4, nod=-30, el=(1, .3, .3)), root='sit', press=.022, sit=pads(P, (('pelvis',), hip, UP, None)) + [('kneeR', lambda sw, p: V(0, 0, -.403 - .03), (0, 0, 1))], leg='fk', arm='on', hold=lambda k, sw, p: P.grab(hs[0 if k == 'L' else 1], (0, 0, 1)),
        gear=lambda g: g.place(P, move=shin_drive(P, g, 'move', '^ankle roller', -.150)), camera=(1, .3, .35))
lying_curl()

# --- everything on the Smith machine: the bar belongs to the machine and runs on its sloping rails
from sets.a_squat import RAIL
for e in ALL:
    if 'Smith Machine' in e['name']: e['spec']['modes'].update(rail=RAIL, **({'ghost': True} if e['prop'] else {}))

# --- presses, rows and pulldowns: the hands follow the handles of the machine
def iso(P): return lambda k, sw: {'left' if k == 'L' else 'right': sw}
def one(P): return lambda k, sw: {'move': sw}
def seat_on(name, P, keys, base, sit, hs, drive, thumb, sides='LR', slide=0., gear=None, own=0., **kw):
    """hs: the handles, left one first. own: how much further into the way a smaller body starts. thumb: (inwards, up, forward) side of the thumb."""
    thumb = V(*thumb)
    hold = lambda k, sw, p: P.grab(hs[0 if k == 'L' else -1], thumb * V(-SIDE(k), 1, 1), slide, **drive(k, way(sw, p)))
    way = lambda sw, p: float(np.clip(sw + (1 - p['S']) / .06 * own, 0, 1))
    def g_(g):
        go = lambda k: lambda i: way(g.W[i]['p']['sw' + k], g.W[i]['p'])
        key = next(iter(drive('L', 0)))
        if key not in ('left', 'right'): g.place(P, **{key: go('R')})
        else: g.place(P, left=go('L'), right=go('R') if 'R' in sides else lambda i: 0.)
        if gear: gear(g)
    arms = dict(arm='on') if sides == 'LR' else dict(arm='fk', armL='on')
    fit(name, keys, base, root='sit', sit=sit, hold=hold, gear=g_, **arms, **kw)
FOLD = dict(uR=(.22, -1, .42), elR=(.5, 0, -1), ebR=34, twR=100)

def chest(name, piece, lo, hi, base, sides='LR', e0=(.8, -1, -.6), e1=(.6, -1, -.3), **kw):
    """e0, e1: where the elbows point at the start and at the end. Low enough that the forearms push along the way of the handles."""
    P = Piece(piece); back, seat = P.spot('^back'), P.spot('^seat'); lean = lean_of(P, back)
    K = [dict(sw=lo, el=e0), dict(sw=hi, el=e1)] if sides == 'LR' else [dict(swL=lo, elL=e0), dict(swL=hi, elL=e1)]
    seat_on(name, P, K, {**dict(hip=(0, .7, .05), lean=lean, bend=2, nod=-lean * .55, fw=.13, fo=14, fz=.50, kn=(.35, .4, 1)), **({} if sides == 'LR' else FOLD), **base}, pads(P, (('chest', 'pelvis'), back, (0, 0, 1), None), (('pelvis', 'thigh'), seat, UP, None)), P.spots('arm .foam'), iso(P), (1, 0, 0), sides, af='c', camera=(1, .24, .8), **kw)
chest('Machine Chest Press', 'iso-bench-press', .32, .92, {}, own=-.15, e0=(.6, -1, -.6), e1=(.3, -1, -.3), slide=-.045, stiff=True); chest('Incline Machine Chest Press', 'iso-incline-press', .0, .52, {}, own=-.13); chest('Lever Incline Single Arm Chest Press', 'iso-incline-press', .0, .52, {}, 'L', own=-.13)
chest('Decline Machine Chest Press', 'iso-decline-press', .34, 1., dict(fz=.60, fy=.10), own=-.10, e0=(1, -1, -.6), e1=(1, -1, -.3), gear=lambda g: g.box([0, .05, .60 * g.S], [.56, .098, .36], 0x3A4048)); chest('Machine Plate Loaded Front Military Press', 'iso-shoulder-press', .06, .59, dict(fz=.665, fw=.115), own=-.06, e0=(.3, -1, .4), e1=(.3, -1, .4), slide=-.05, rig='overhead')
def shoulder():
    P = centred('shoulder-press', .17); back, seat = P.spot('^back'), P.spot('^seat'); hs = P.spots('^press arm', 'grips'); lean = lean_of(P, back)
    seat_on('Selectorized Overhead Press Machine', P, [dict(sw=.16, el=(1, -.9, .1)), dict(sw=.75, el=(1, -.5, .2))], dict(hip=(0, .55, .45), lean=lean, bend=2, nod=-lean * .55, fw=.13, fo=14, fz=.86, kn=(.35, .4, 1)), pads(P, (('chest', 'pelvis'), back, (0, 0, 1), None), (('pelvis', 'thigh'), seat, UP, None)), hs, one(P), (1, 0, .3), own=-.13, af='c', rig='overhead', camera=(1, .24, .8))
shoulder()

def rows(name, sides='LR', under=False):
    """Chest on the pad, feet on the rests. under: the outer grip with the palms up."""
    P = Piece('iso-row'); pad, seat = P.spot('^chest'), P.spot('^seat'); lean = lean_of(P, pad); foam = P.spots('arm .foam'); hs = [foam[1], foam[2]]
    if under: hs = [dict(q, mid=V(s * .205, 1.247, .470), axes=np.stack([unit(V(s * .964, -.155, .217)), Y, Z])) for s, q in zip((-1, 1), (foam[0], foam[3]))]      # the short piece of the bar that runs across
    n, along = unit(V(0, .857, .515)), unit(V(0, -.515, .857)); step = lambda k, sw, p: (V(SIDE(k) * .12, .364, .035), n, along)
    lo, hi = (.42, .97) if not under else (.57, 1.); e0, e1 = ((.8, -1, -.4), (.5, -.35, -1)) if not under else ((.4, -1, -.4), (.15, -.5, -1))
    K = [dict(sw=lo, el=e0), dict(sw=hi, el=e1)] if sides == 'LR' else [dict(swL=lo, elL=e0), dict(swL=hi, elL=e1)]
    seat_on(name, P, K, {**dict(hip=(0, .9, -.6), lean=lean, bend=-2, nod=-6, kn=(.5, .6, 1)), **({} if sides == 'LR' else dict(uR=(.22, -1, .30), elR=(.5, 0, -1), ebR=20, twR=100))}, pads(P, (('chest',), pad, (0, 0, -1), None), (('pelvis', 'thigh'), seat, UP, None)), hs, iso(P), (0, 1, 0) if not under else (-1, 0, 0), sides, own=.09, leg='on', step=step, af='c', camera=(1 if sides == 'LR' else -1, .24, .55))
rows('Hammer Strength Iso-Lateral Row'); rows('Hammer Strength Single Arm Iso Lateral Row', 'L'); rows('Machine Neutral Row'); rows('Machine Underhand Row', under=True)
def high_row(name, sides='LR'):
    P = Piece('iso-high-row'); pad, seat = P.spot('^chest'), P.spot('^seat'); foam = P.spots('arm .foam'); e0, e1 = (.7, -1, .1), (.5, -1, -.2)
    K = [dict(sw=.50, el=e0), dict(sw=.93, el=e1)] if sides == 'LR' else [dict(swL=.50, elL=e0), dict(swL=.93, elL=e1)]
    seat_on(name, P, K, {**dict(hip=(0, .6, .1), lean=4, bend=-2, nod=-8, fw=.14, fo=16, fz=.52, kn=(.5, .4, 1)), **({} if sides == 'LR' else dict(uR=(.24, -1, .30), elR=(.5, 0, -1), ebR=24, twR=100))}, pads(P, (('chest',), pad, (0, 0, -1), None), (('pelvis', 'thigh'), seat, UP, None)), [foam[0], foam[-1]], iso(P), (.1, 1, -.5), sides, own=.07, af='c', camera=(1 if sides == 'LR' else -1, .24, .55))
high_row('Hammer Strength High Row'); high_row('Hammer Strength Single Arm High Row', 'L')
def front_pull(name, slide, e1):
    P = Piece('iso-front-pulldown'); pad, seat = P.spot('^torso'), P.spot('^seat'); hs = [s for s in P.spots('arm .tip', least=.005) if s['mid'][1] > 1.8]
    seat_on(name, P, [dict(sw=.44, el=(.8, -1, .1)), dict(sw=.90, el=e1)], dict(hip=(0, .7, .1), lean=0, bend=-2, nod=-8, fw=.14, fo=10, fz=.55, kn=(.5, .4, 1)), pads(P, (('chest', 'pelvis'), pad, (0, 0, -1), None), (('pelvis', 'thigh'), seat, UP, None)), hs, iso(P), (-.5, 0, -1), slide=slide, own=.10, af='c', camera=(1, .22, .7))
front_pull('Machine Pulldown', 0., (.6, -1, -.5)); front_pull('Lever Lateral Wide Pulldown', -.05, (1, -1, -.4))

# --- curls and extensions on the arm pad, and the crunch machine
def arm_pad(name, piece, x, lean, thumb, sweep, own=0., short=.5, base={}):
    """The elbows stay at the axle of the machine, the upper arms lie on the pad."""
    P = centred(piece, x); seat = P.spot('^seat'); hs = [s for s in P.spots('^handle', 'grips') if s['half'][0] > .05]; axle = P.pivot(2, 'move'); at = lambda sw, p: axle + V(0, -.5, .86) * (1 - p['S']) * short
    seat_on(name, P, [dict(sw=sweep[0]), dict(sw=sweep[1])], {**dict(hip=(0, .65, -.2), lean=lean, bend=14, nod=-6, sh=(0, -.004, .045), fw=.17, fo=14, fz=.13, kn=(.4, .4, 1), el=(.1, -1, .25)), **base}, pads(P, (('pelvis', 'thigh'), seat, UP, None)) + [('elbows', at, (0, .5, -.86))], hs, one(P), thumb, own=own, camera=(1, .24, .6))
arm_pad('Machine Preacher Curl', 'biceps-curl', .064, 26, (-1, 0, 0), (.13, .92), own=.08); arm_pad('Machine Tricep Extension', 'triceps-extension', .101, 26, (0, -.2, -1), (.26, .92), own=.12, base={'hip': (0, .66, -.165)})
def crunch():
    """On the back with the shins behind the rollers. The curl of the trunk lifts the pads and the weight."""
    P = centred('ab-crunch', .225); bench = P.spot('^bench'); hs = P.spots('^pad carriage', 'grips'); up, toes = unit(V(0, .95, .30)), unit(V(0, -.30, .95))
    step = lambda k, sw, p: (V(SIDE(k) * .128, .42, .645) - up * .085 * p['S'] + toes * .055, up, toes)
    seat_on('Machine Crunch', P, [dict(sw=0, bend=2, nod=6), dict(sw=.80, bend=46, nod=16)], dict(hip=(0, .57, .03), lean=-66, el=(.45, 1, .3), kn=(.25, 1, 0)), pads(P, (('pelvis',), bench, UP, None)) + [('hips', lambda sw, p: V(0, 0, .03), (0, 0, 1))], hs, one(P), (0, -1, .5), leg='on', step=step, camera=(1, .24, .25))
crunch()

# --- benches: the body lies and sits on the pads of a finished bench
BED = {'olympic-flat-bench': .32, 'bench-0': .17, 'bench-30': .24, 'bench-45': .22, 'bench-75': .20, 'olympic-incline-bench': .32, 'olympic-decline-bench': -.05, 'ab-bench': .03, 'military-bench': .0}
def on_bench(e, piece, sit=False, z=None):
    """sit: on the end of a flat bench."""
    b, m = e['spec']['base'], e['spec']['modes']; hz = -.40 if z is None else z; here = .42 if sit else BED[piece]; P = Piece(piece, (0, 0, hz - here)); back, seat = P.spot('back|^pad', 'uphol'), P.spots('seat', 'uphol'); seat = max(seat, key=lambda s: s['area']) if seat else back
    slope = np.degrees(np.arctan2(*(lambda a: (a[1], -a[2]))(back['axes'][0] if back['axes'][0][2] < 0 else -back['axes'][0]))); hips = [('hips', lambda sw, p: V(0, 0, hz), (0, 0, 1))]
    if sit: m['sit'] = pads(P, (('pelvis', 'thigh'), seat, UP, None)) + hips
    elif slope > 8: m['sit'] = pads(P, (('chest', 'pelvis'), back, (0, .1, 1), None), (('pelvis', 'thigh'), seat, UP, None)); b['lean'] = -90 + slope
    else: m['sit'] = pads(P, (('chest', 'pelvis') if slope > -2 else ('chest',), back, UP, None)) + hips; b['lean'] = -90 + slope
    ends = np.concatenate([cloud(g['mesh'])[0] @ P.group(j)[:, :3].T + P.group(j)[:, 3] for j, g in enumerate(P.d['groups'])]); ends = ends[(ends[:, 1] < .10) & (abs(ends[:, 0]) > .15) & (ends[:, 2] > hz)]      # the foot of the bench between the feet
    if len(ends) and m.get('leg', 'plant') == 'plant' and m.get('stepping') is None and not any('fz' in k for k in e['spec']['keys']):
        front, back_ = ends[:, 2].max(), ends[:, 2].min(); ankle = -.0655 + b.get('fz', 0)
        if back_ - .19 < ankle < front + .075: m['own'] = lambda S: {'fz': (front + .075) / S + .0655}      # the heels stand in front of it
    m.update(root='sit', piece=P); b['hip'] = (0, b['hip'][1] + .06, hz); return P
def hooked(e, P, x, sole, up, toes):
    """The feet stay under the rollers of a decline bench."""
    for n in ('hf', 'kb', 'ha', 'ap'): e['spec']['base'].pop(n, None)
    e['spec']['base'].setdefault('kn', (.15, 1, .3)); up, toes = unit(V(*up)), unit(V(*toes)); e['spec']['modes'].update(leg='on', step=lambda k, sw, p: (P.world(V(SIDE(k) * x, *sole)), up, toes)); [e['spec']['modes'].pop(n, None) for n in ('lf', 'legL', 'legR')]
for e in ALL:
    n, s = e['name'], e['spec']; src = '' if not e['gear'] else e['gear'].__code__.co_names; lean = s['base'].get('lean', 0) if isinstance(s['base'], dict) else 0
    if s['modes'].get('root') != 'fix': continue
    if 'bench_seat' in src or e['gear'] and e['gear'].__name__ == 'bench_seat': on_bench(e, 'bench-0', sit=True, z=s['base']['hip'][2]); continue
    if n in ('Dumbbell Seated Overhead Press', 'Kettlebell Seated Overhead Press', 'Dumbbell Seated Overhead Tricep Extension', 'Smith Machine Seated Overhead Press'): on_bench(e, 'bench-75', z=s['base']['hip'][2]); continue
    if n == 'Seated Barbell Military Press': on_bench(e, 'military-bench', z=s['base']['hip'][2]); continue
    if 'bench' not in src or n == 'Lever Lying Chest Press Plate Loaded': continue
    rack = e['prop'] and e['prop'].startswith('bar') and 'Smith' not in n and 'Pullover' not in n and 'Skull' not in n
    if lean < -95:
        if rack: P = on_bench(e, 'olympic-decline-bench'); hooked(e, P, .135, (.632, .535), (0, .95, -.30), (0, .30, .95))
        else: P = on_bench(e, 'ab-bench'); hooked(e, P, .15, (.547, .652), (0, .80, .60), (0, -.60, .80))
        if n in ('Decline Crunch', 'Decline Sit-Up', 'Dumbbell Decline Crunch Behind Head'):      # the chest lifts, so the hips carry the body
            pads_ = P.spots('back|seat|^pad', 'uphol'); near = min(pads_, key=lambda q: abs(q['mid'][2] - s['base']['hip'][2])); s['modes']['sit'] = pads(P, (('pelvis',), near, UP, None)) + [('hips', lambda sw, p, z=s['base']['hip'][2]: V(0, 0, z), (0, 0, 1))]
    elif lean < -80: on_bench(e, 'olympic-flat-bench' if rack else 'bench-0')
    elif lean < -55: on_bench(e, 'olympic-incline-bench' if rack else 'bench-30')
    else: on_bench(e, 'bench-45')

# --- the lat pulldown station
def pulldowns():
    P = Piece('lat-pulldown', turn=180); seat = P.spot('^seat pad', 'uphol'); ends = P.spots('^lat bar', 'grips'); pull = lambda k, sw: {'pull': sw}
    sit = pads(P, (('pelvis', 'thigh'), seat, UP, None)) + [('hips', lambda sw, p: V(0, 0, -.52), (0, 0, 1))]; base = dict(hip=(0, .62, -.52), fw=.13, fo=12, fz=-.10, kn=(.25, .4, 1), nod=-4)
    K = lambda lo, hi, e0, e1, a=-4, b=-17: [dict(sw=lo, lean=a, sh=(0, .012, 0), el=e0), dict(sw=hi, lean=b, sh=(0, -.022, -.008), el=e1)]
    inner = [dict(q, mid=V(-s * .16, 1.822, .472), axes=np.stack([X, Y, Z])) for s, q in zip((-1, 1), ends)]; kw = dict(own=.10, camera=(1, .20, .8))
    seat_on('Lat Pulldown', P, K(.09, .80, (1, -.7, -.1), (.8, -1, -.3)), base, sit, ends, pull, (1, 0, 0), **kw)
    seat_on('Wide-Grip Lat Pulldown', P, K(.13, .78, (1, -.55, -.1), (1, -.8, -.4)), base, sit, ends, pull, (1, 0, 0), slide=-.09, **kw)
    seat_on('Narrow Pulldown', P, K(.14, .86, (.2, -1, .5), (.35, -1, -.2)), base, sit, inner, pull, (-1, 0, 0), **kw)
    c = P.d['cables'][0]
    def own(handle):
        """The station with another handle. handle(g, end) draws it and returns the place where the cable ends."""
        def g_(g):
            end = handle(g, P.cable(0, pull=0)[1]); t = lambda i: float(np.clip((P.cable(0, pull=0)[0][1] - end(i)[1]) / (P.cable(0, pull=0)[0][1] - P.cable(0, pull=1)[0][1]), 0, 1))
            way = g.place(P, skip=(2,), cables=False, pull=t); L = g.over(lambda i: np.concatenate([[end(i)], P.cable(0, pull=t(i))[1:]])); g.line(L, c['sweeps'], way)
        return g_
    def vee(g, p): t = lambda i: g.mid(i) + unit(p - g.mid(i)) * .12; [(g.rod(t, lambda i, k=k: g.grip(k, i), .009), g.handle(k, .06)) for k in 'LR']; return t
    for n, h in (('Neutral-Grip Lat Pulldown', vee), ('Single-Arm Lat Pulldown', lambda g, p: g.d_handle('L', p))):
        e = next(e for e in ALL if e['name'] == n); e['gear'] = own(h); e['spec']['base'] = {**e['spec']['base'], **base, **{}}; e['spec']['modes'].update(root='sit', sit=sit)
pulldowns()

# --- preacher bench: the upper arms lie on the slope of the pad
for e in ALL:
    if e['gear'] and e['gear'].__name__ == 'preacher':
        P = Piece('preacher-curl-bench'); n_ = unit(V(0, .77, .64)); pad, seat = P.spot('^arm-pad', 'uphol'), P.spot('^seat', 'uphol'); q = P.face(pad, n_)[0]; edge = q + unit(V(0, .64, -.77)) * (pad['half'][1] + .004); s = e['spec']
        s['base'] = {**s['base'], 'hip': (0, .69, -.36), 'lean': 22, 'sh': (0, .004, .030), 'fz': .185, 'fy': .085, 'fw': .105, 'fo': 6}; slope = lambda S: np.radians(44 if S > .97 else 36)
        s['modes'].update(root='sit', piece=P, own=lambda S, slope=slope: {'u': V(0, -np.sin(slope(S)), np.cos(slope(S)))}, sit=pads(P, (('pelvis', 'thigh'), seat, UP, None)) + [(('chest',), lambda sw, p, a=edge: (a + V(0, -.05, .020), V(0, 0, -1)))]); e['gear'] = lambda g: g.place(g.piece)

# --- bike with arms, stairs and treadmill
turn_ = lambda p: float(np.arctan2(p['c'][0], p['c'][1]) / 2 / np.pi % 1); cs = lambda t: (float(np.sin(2 * np.pi * t)), float(np.cos(2 * np.pi * t)))
def air_bike(N=16):
    P = Piece('air-bike'); saddle = P.spot('^saddle'); grips = P.spots('^arm (left|right) .grip'); at = {'L': (V(-.214, .458, -.301), 2), 'R': (V(.214, .122, -.247), 3)}
    def step(k, sw, p): t = turn_(p); m, g_ = at[k]; q = P.point(m, g_, crank=t); a = np.radians(14 + 10 * np.sin(2 * np.pi * (t + (0 if k == 'L' else .5)))); toes = V(0, -np.sin(a), np.cos(a)); up = V(0, np.cos(a), np.sin(a)); return q + up * .016 - toes * .045, up, toes
    hold = lambda k, sw, p: P.grab(grips[0 if k == 'L' else 1], V(-SIDE(k), 0, 0), crank=turn_(p)); K = [dict(c=cs(j / N), twist=6 * np.sin(2 * np.pi * (j / N + .1)), pside=1.5 * np.sin(2 * np.pi * j / N)) for j in range(N)]
    fit('Assault Bike', K, dict(hip=(0, 1.03, -.47), lean=25, bend=8, nod=-22, sh=(0, 0, .02), kn=(.08, .2, 1), el=(.7, -1, -.2), fo=3), flow=True, times=[j / N for j in range(N)], root='sit', still=False, own=lambda S: {'lean': 25 + (1 - S) * 60}, sit=pads(P, (('pelvis', 'thigh'), saddle, UP, None)) + [('hips', lambda sw, p: V(0, 0, -.47 + .9 * (1 - p['S'])), (0, 0, 1))], arm='on', hold=hold, leg='on', step=step, fast=95,
        gear=lambda g: g.place(P, crank=lambda i: turn_(g.W[i]['p'])), camera=(1, .14, .45))
air_bike()
def stairs(cycles=3, N=16):
    """The body stays in its place, the stairs come down. One foot stands on every other step."""
    P = Piece('stair-climber', turn=180); rise, run, s0, duty = .203, .243, 1.55, .60; tread = lambda s: V(0, .985 - rise * s, .419 - run * s); M = cycles * N; grip = V(0, 1.60, .02); along = unit(V(0, .5, .86))
    def foot(q):
        q %= 1
        if q < duty: a = tread(s0 + 2 * q); return a[1], a[2], (-4 if q < .1 else 0) if q < duty * .7 else 26 * ((q / duty - .7) / .3) ** 2
        t = (q - duty) / (1 - duty); a, b = tread(s0 + 2 * duty), tread(s0); u = t * t * (3 - 2 * t); return a[1] + (b[1] - a[1]) * min(1, u * 1.35) + .06 * np.sin(np.pi * t), a[2] + (b[2] - a[2]) * u - .10 * np.sin(np.pi * t) * (1 - t), 26 + (4 - 26) * u + 16 * np.sin(np.pi * t)
    K = [dict(sL=foot(j / N), sR=foot(j / N + .5), hip=(.010 * np.sin(2 * np.pi * (j / N - .05)), 1.40 + .012 * np.cos(4 * np.pi * (j / N - .1)), -.22), pside=2.5 * np.sin(2 * np.pi * j / N), twist=4 * np.cos(2 * np.pi * j / N)) for j in range(M)]
    def step(k, sw, p): y, z, a = p['s' + k]; a = np.radians(a); toes, up = V(0, -np.sin(a), np.cos(a)), V(0, np.cos(a), np.sin(a)); ball = V(SIDE(k) * .10, y + .004, z + .022); return ball - toes * .05, up, toes
    hold = lambda k, sw, p: (V(SIDE(k) * .345, *grip[1:]), along)
    def g_(g):
        g.place(P, skip=(3, 4, 5, 6, 7)); n = g.n
        for j in range(2 * cycles):
            s = lambda i, j=j: (j + s0 + 2 * cycles * i / n) % (2 * cycles) - 1.0; o = lambda i, s=s: max(.01, float(np.clip((s(i) + .30) / .15, 0, 1) * np.clip((3.75 - s(i)) / .15, 0, 1)))
            for w, d, c, dy, dz in ((.034, .250, 0x24282C, -.017, 0), (.170, .016, 0x4A5259, .100, .118)): f = lambda i, e, s=s, o=o, dy=dy, dz=dz: tread(s(i)) + V(e * .279 * o(i), dy, dz) if o(i) > .02 else V(e * .003, .45, .30); g.move(1, w, d, c, lambda i, f=f: f(i, -1), lambda i, f=f: f(i, 1))
    fit('Stair Climber', K, dict(hip=(0, 1.4, -.22), lean=8, nod=-4, kn=(.1, .3, 1), el=(.5, -.6, -1), fo=5), flow=True, seconds=1.5 * cycles, times=[j / M for j in range(M)], root='fix', arm='on', hold=hold, leg='on', step=step, fast=95, gear=g_, camera=(-1, .2, -.75))
stairs()
def treadmills():
    for name, inc in (('Treadmill Run', 0.), ('Incline Treadmill Walk', 1.)):
        e = next(e for e in ALL if e['name'] == name); P = Piece('treadmill', at=(0, 0, .30)); t = .15 * inc; e['gear'] = lambda g, P=P, inc=inc: g.place(P, skip=(2,), **({'incline': lambda i: inc} if inc else {})); e['spec']['modes']['raised'] = lambda S, t=t, inc=inc: (.203 + .1435 * inc) - t * (.55 * S + .30)
treadmills()
