"""Turns a described pose (hips, trunk, feet, hands) into joint matrices.

Limbs are solved with two-bone inverse kinematics from the measured joint centres of the body.
"""
import math
import numpy as np
from rig import Rig

V = lambda *a: np.array(a, float)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

def length(v): return math.sqrt(v @ v)
def unit(v): return v / math.sqrt(v @ v)
def cross(a, b):
    """np.cross for two vectors, ten times as fast."""
    x, y, z = a.tolist(); u, v, w = b.tolist(); return np.array((y * w - z * v, z * u - x * w, x * v - y * u))

def rot(axis, deg):
    x, y, z = unit(np.asarray(axis, float)).tolist(); t = math.radians(deg); s, c = math.sin(t), math.cos(t); d = 1 - c
    return np.array(((c + x * x * d, x * y * d - z * s, x * z * d + y * s), (y * x * d + z * s, c + y * y * d, y * z * d - x * s), (z * x * d - y * s, z * y * d + x * s, c + z * z * d)))

pitch = lambda d: rot(X, d)    # positive leans forward
yaw = lambda d: rot(Y, d)
roll = lambda d: rot(Z, d)

def basis(axis, front):
    """Columns: axis, the part of front square to it, and the third."""
    a = unit(axis); f = unit(front - a * (front @ a))
    return np.array((a, f, cross(a, f))).T

def turn(a0, f0, a1, f1):
    return basis(a1, f1) @ basis(a0, f0).T

def two_bone(a, c, la, lb, pole):
    """Middle joint between a and c. Returns it, and how far c is out of reach."""
    d = c - a; n = length(d); reach = min(n, (la + lb) * .9995)
    d = d / n
    x = (la * la - lb * lb + reach * reach) / (2 * reach)
    r = math.sqrt(max(0, la * la - x * x))
    p = unit(pole - d * (pole @ d))
    return a + d * x + p * r, n - reach

# Joint centres that the player does not need, measured on the meshes.
CENTRES = {
    'male': dict(hip=(.092, .955, -.015), knee=(.126, .53, -.045), ankle=(.145, .085, -.066), waist=(0, 1.10, -.02), neck=(0, 1.525, -.055)),
    'female': dict(hip=(.082, .90, -.022), knee=(.089, .505, -.038), ankle=(.105, .08, -.048), waist=(0, 1.035, -.015), neck=(0, 1.425, -.068)),
}
# Share of body mass and centre along the segment (Winter, Biomechanics and Motor Control).
MASS = dict(trunk=.497, head=.081, upper=.028, fore=.022, thigh=.100, shin=.0465, foot=.0145)

class Body:
    def __init__(self, rig: Rig):
        self.rig, self.h, self.sex = rig, rig.h, rig.sex
        c = CENTRES[rig.sex]; self.p = p = dict(rig.at)
        for s, k in ((-1, 'L'), (1, 'R')):
            for n in ('hip', 'knee', 'ankle'):
                p[n + k] = V(s * c[n][0], c[n][1], c[n][2])
        p['waist'], p['neck'] = V(*c['waist']), V(*c['neck'])
        p['hips'] = (p['hipL'] + p['hipR']) / 2
        d = lambda a, b: np.linalg.norm(p[a] - p[b])
        self.thigh, self.shin = d('hipR', 'kneeR'), d('kneeR', 'ankleR')
        self.upper, self.fore = d('shoulderR', 'elbowR'), d('elbowR', 'wristR')
        self.grip = {k: p['grip' + k] - p['wrist' + k] for k in 'LR'}
        self.arm = self.upper + self.fore
        foot = rig.rest[rig.weight[:, rig.joints.index('footR')] > .5]
        self.toe, self.heel = foot[:, 2].max(), foot[:, 2].min()
        self.ball = V(0, .0, self.heel + .74 * (self.toe - self.heel))

    def solve(self, pose):
        """
        pose: hips (point between the hip joints), pelvis, chest, head: rotations from standing
              feet[k]: (ankle, rotation, direction of the knee)
              hands[k]: (grip, rotation from the resting hand, direction of the elbow) - grip is the middle of the fist
              shoulders[k]: shift of the shoulder in the axes of the chest
        """
        p, J, w = self.p, self.rig.joints, {}
        M = np.zeros((len(J), 3, 4)); slack = 0
        def put(name, R, rest, world):
            m = M[J.index(name)]; m[:, :3] = R; m[:, 3] = world - R @ rest
        P, C = pose['pelvis'], pose['chest']; H = pose.get('head', C)
        hips = pose['hips']
        put('pelvis', P, p['hips'], hips)
        w['waist'] = hips + P @ (p['waist'] - p['hips'])
        put('chest', C, p['waist'], w['waist'])
        w['neck'] = w['waist'] + C @ (p['neck'] - p['waist'])
        put('head', H, p['neck'], w['neck']); w['hips'] = hips
        for k in 'LR':
            hip = w['hip' + k] = hips + P @ (p['hip' + k] - p['hips'])
            ankle, F, pole = pose['feet'][k]
            knee, s = two_bone(hip, ankle, self.thigh, self.shin, pole); slack = max(slack, s)
            if s > 0: ankle = knee + unit(ankle - knee) * self.shin
            w['knee' + k], w['ankle' + k] = knee, ankle
            # The kneecap looks along the pole, also when the leg is straight.
            for n, a, b in (('thigh', 'hip', 'knee'), ('shin', 'knee', 'ankle')):
                bone = w[b + k] - w[a + k]
                R = turn(p[b + k] - p[a + k], Z, bone, cross(cross(ankle - hip, pole), bone))
                put(n + k, R, p[a + k], w[a + k])
            put('foot' + k, F, p['ankle' + k], ankle)
            sh = w['shoulder' + k] = w['waist'] + C @ (p['shoulder' + k] - p['waist'] + pose.get('shoulders', {}).get(k, 0))
            grip, Q, pole = pose['hands'][k]
            if pose.get('swing', {}).get(k): pole = rot(unit(grip - sh), pose['swing'][k]) @ unit(pole)
            if callable(Q):  # a hand that follows the forearm around a bar
                q = self.p['gripR' + k] @ self.p['gripR' + k].T
                axis = unit(grip - sh)
                for _ in range(12):
                    q = Q(axis); wrist = grip - q @ self.grip[k]
                    elbow, s = two_bone(sh, wrist, self.upper, self.fore, pole); axis = unit(wrist - elbow)
                Q = q
            wrist = grip - Q @ self.grip[k]
            elbow, s = two_bone(sh, wrist, self.upper, self.fore, pole); slack = max(slack, s)
            if s > 0: wrist = elbow + unit(wrist - elbow) * self.fore; grip = wrist + Q @ self.grip[k]
            w['elbow' + k], w['wrist' + k], w['grip' + k] = elbow, wrist, grip
            front = -pole
            ua, fa = p['elbow' + k] - p['shoulder' + k], p['wrist' + k] - p['elbow' + k]
            hinge = cross(wrist - sh, front); U = turn(ua, Z, elbow - sh, cross(hinge, elbow - sh))
            put('upper' + k, U, p['shoulder' + k], sh)
            F0 = turn(fa, Z, wrist - elbow, cross(hinge, wrist - elbow))
            # Turn of the hand about the forearm, spread along it.
            a = unit(fa); side = cross(a, Z); local = F0.T @ Q @ side
            local -= a * (local @ a); side = unit(side)
            twist = np.degrees(np.arctan2(cross(side, local) @ a, side @ local))
            if k == 'L': twist = -twist           # from palm up (0) over the thumb in front to palm down (180)
            twist = (twist + 60) % 360 - 60; w['twist' + k] = twist
            if k == 'L': twist = -twist
            for i, share in enumerate((.12, .5, .85)):
                put(f'fore{i}{k}', F0 @ rot(a, twist * share), p['elbow' + k], elbow)
            G = M[J.index('grip' + k)]; G[:, :3] = Q @ p['gripR' + k]; G[:, 3] = grip
            for i, n in enumerate(J):
                if n.startswith('gripFingers') and n.endswith(k): M[i] = G
        w['slack'] = slack
        return M, w

    def arm_at(self, k, sh, grip, Q, pole):
        """Elbow, bend of the wrist and turn of the forearm for one direction of the elbow, without the rest of the body."""
        q = Q; axis = unit(grip - sh); p = self.p
        for _ in range(8 if callable(Q) else 1):
            q = Q(axis) if callable(Q) else Q; wrist = grip - q @ self.grip[k]; elbow, _s = two_bone(sh, wrist, self.upper, self.fore, pole); axis = unit(wrist - elbow)
        fa = p['wrist' + k] - p['elbow' + k]; a = unit(fa); side = cross(a, Z); local = turn(fa, Z, wrist - elbow, cross(cross(wrist - sh, -pole), wrist - elbow)).T @ q @ side
        local = local - a * (local @ a); side = unit(side); twist = np.degrees(np.arctan2(cross(side, local) @ a, side @ local)); twist = -twist if k == 'L' else twist
        return elbow, float(np.degrees(np.arccos(np.clip(axis @ unit(q @ self.grip[k]), -1, 1)))), (twist + 60) % 360 - 60

    def com(self, w, load=(), mass=0.):
        """Centre of mass, with extra loads [(share of body mass, point)]."""
        pts = [(MASS['trunk'], .45 * w['hips'] + .55 * w['neck']), (MASS['head'], w['neck'] + unit(w['neck'] - w['waist']) * .12)]
        for k in 'LR':
            for m, a, b, t in (('upper', 'shoulder', 'elbow', .44), ('fore', 'elbow', 'grip', .6), ('thigh', 'hip', 'knee', .43), ('shin', 'knee', 'ankle', .43)):
                pts.append((MASS[m], w[a + k] * (1 - t) + w[b + k] * t))
            pts.append((MASS['foot'], w['ankle' + k] + V(0, -.05, .06)))
        pts += list(load)
        return sum(m * p for m, p in pts) / sum(m for m, _ in pts)

    def stand(self, k, R, toe, x):
        """Ankle for a turned foot that touches the floor, with the tip of the toes at depth `toe`."""
        rest = self.rig.rest; J = self.rig.joints
        if not hasattr(self, 'soles'): self.soles = {s: rest[rest[:, 1].argsort()][:0] for s in 'LR'}
        if not len(self.soles[k]):
            m = self.rig.weight[:, J.index('foot' + k)] > .45; self.soles[k] = rest[m] - self.p['ankle' + k]
        q = self.soles[k] @ R.T; tip = q[self.soles[k][:, 2] > self.soles[k][:, 2].max() - .012].mean(0)
        return V(x, -q[:, 1].min(), toe - tip[2])

    def lay(self, k, R, x, z):
        """Middle of an open hand that rests on the floor."""
        if not hasattr(self, 'palms'): self.palms = {}
        if k not in self.palms:
            m = self.rig.weight[:, self.rig.joints.index('grip' + k)] > .9; self.palms[k] = self.rig.rest[m] - self.p['grip' + k]
        q = self.palms[k] @ R.T; return V(x, -np.sort(q[:, 1])[int(len(q) * .02)], z)

    def balance(self, pose, z, load=lambda w: ()):
        """Moves the hips forwards or back until the centre of mass is above z."""
        for _ in range(25):
            M, w = self.solve(pose)
            e = self.com(w, load(w))[2] - z
            if abs(e) < 1e-4: break
            pose['hips'] = pose['hips'] - V(0, 0, 1.2 * e)
        return self.solve(pose)

def around(k, bar, body):
    """Hand on a bar. At rest the palms look forwards and the thumbs outwards. `bar` is where the thumb end of the bar points.
    The hand keeps the bar square across the palm and otherwise follows the forearm."""
    R0 = body.p['gripR' + k]; along0, thumb0 = R0[:, 1], X * (-1 if k == 'L' else 1)
    thumb0 = unit(thumb0 - along0 * (thumb0 @ along0)); bar = unit(np.asarray(bar, float))
    rest = np.array((along0, thumb0, cross(along0, thumb0)))
    def q(axis):
        a = unit(axis - bar * (axis @ bar))
        return np.array((a, bar, cross(a, bar))).T @ rest
    return q

def ease(t):
    t = np.clip(t, 0, 1); return t ** 3 * (10 - 15 * t + 6 * t * t)

def track(t, keys):
    """Smooth value through (time, value) keys, standing still at each of them."""
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= t <= b: return x + (np.asarray(y, float) - x) * ease((t - a) / (b - a)) if b > a else np.asarray(y, float)
    return np.asarray(keys[-1][1], float)
