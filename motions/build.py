"""Builds the clips: python3 motions/build.py [id or set:name ...]"""
import os
for q in ('VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(q, '1')
import hashlib, importlib, json, struct, sys, traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from rig import Rig, ROOT
from body import Body, unit
from flow import Flow, probe
from gear import Gear, BAND, DARK, PAD
from gym import surface, matrix, part, spread
import lib, mistakes, muscles
from inside import SHARES, excess, inside

FPS, DATA = 30, ROOT / 'data'
SETS = sorted(p.stem for p in (ROOT / 'motions/sets').glob('*.py'))
for name in SETS:
    n = len(lib.ALL); importlib.import_module(f'sets.{name}')
    for e in lib.ALL[n:]: e.setdefault('set', name)
BODIES = {}
WRONG = not os.environ.get('GOOD')      # GOOD=1 builds only the good forms

def write(path, header, arrays):
    layout, out = {}, b''
    for key, a in arrays.items():
        layout[key] = [len(out), a.nbytes]; out += a.tobytes(); out += b'\0' * (-len(out) % 4)
    text = json.dumps({**header, 'layout': layout}, separators=(',', ':')).encode()
    start = -(-(8 + len(text)) // 16) * 16
    path.write_bytes(b'TTF1' + struct.pack('<I', start) + text.ljust(start - 8) + out)

def body(rig, sex):
    if (rig, sex) not in BODIES: r = Rig(f'body-{rig}-{sex}'); BODIES[rig, sex] = Body(r), hashlib.sha256(r.raw).hexdigest(), muscles.areas(Rig(f'body-palm-flat-{sex}') if rig in ('palm-bend', 'palm-wrap', 'palm-cup') else r)      # same skin, and the muscles are found by the weights
    return BODIES[rig, sex]

def build(job):
    index, sex = job; ex = lib.ALL[index]
    try: return _build(ex, sex)
    except Exception: return f"FAIL {ex['id']} {sex}\n{traceback.format_exc(limit=-3)}"

def solve(b, ex, spec, keys):
    """All poses of one form. The last one is the first again."""
    flow = b.flow = Flow(b, spec, keys); S = b.h / 1.82; pts = touch(ex['prop']) + (0 if ex['held'] else np.array(ex['bar']) * S) if ex['prop'] else None
    Ms, Ws, bars = flow.clear_run(pts, ex['held'] or (), bool(ex['prop']) or flow.arm['L'] == flow.arm['R'] in ('bar', 'hang'), hung(b, ex, flow) if ex['gear'] else None)
    Ms = np.concatenate([Ms, Ms[:1]]); Ws = Ws + Ws[:1]; bars = np.concatenate([bars, bars[:1]]) + np.array(ex['bar']) * S
    up = spec['modes'].get('raised')      # metres(S): the whole body stands on something of that height
    if up: up = up(S); Ms[:, :, 1, 3] += up; bars[:, 1] += up; Ws = [{k: v + np.array([0, up, 0]) if isinstance(v, np.ndarray) and v.shape == (3,) else v for k, v in w.items()} for w in Ws]
    return Ms, Ws, bars

def rough(b, ex, spec, keys):
    """The poses without the arms cleared of the body and the equipment, which is most of the work: enough to see the legs and trunk."""
    return np.asarray(Flow(b, spec, keys).run()[0])

def hung(b, ex, flow):
    """What the equipment has near the hands: handles, levers and plates that go with them, and for a hanging body the bar."""
    def near(Ms, Ws, bars, keys):
        g = Gear(b, np.concatenate([Ms, Ms[:1]]), Ws + Ws[:1], np.concatenate([bars, bars[:1]])); g.good = {}; g.piece = ex['spec']['modes'].get('piece'); ex['gear'](g); still = []
        if 'hang' in flow.arm.values() and g.mesh.v: v, _, t, _, _ = g.mesh.merged(); still = [spread(v, t.reshape(-1, 3), .03)]
        parts = [(p, e) for p, e in zip(g.moving, g.ends) if p[3] not in (DARK, BAND) and p[1] > .012 and p[3] != PAD]; out = {}
        for i in keys:
            q = np.concatenate([part(*p[:3], e[i][:3], e[i][3:], .025) for p, e in parts] + still or [np.zeros((0, 3))]); out[i] = [q[np.linalg.norm(q - Ws[i]['grip' + k], axis=1) < (.24 if still else .42)] for k in 'LR']
        return out
    return near

def equip(b, ex, good, live=None, known=None):
    """The equipment of a form. known: what the good form has fixed, when a mistake is built."""
    gear = Gear(b, *good, live=live); gear.good = {} if known is None else known; gear.piece = ex['spec']['modes'].get('piece')
    if ex['gear']: ex['gear'](gear); gear.finish()
    return gear

# What the page marks: (points near a joint, how far from it, how far the colour goes)
SPOTS = dict(knees=(('knee',), .075, .10), elbows=(('elbow',), .06, .09), wrists=(('wrist',), .055, .10), shoulders=(('shoulder',), .085, .10), hips=(('hip',), .11, .12), feet=(('ankle',), .10, .10), arms=(('elbow', 'wrist'), .055, .09),
             back=(('waist', 'spine_'), .15, .12), torso=(('waist', 'spine_'), .15, .14), chest=(('spine_',), .15, .12), neck=(('neck',), .085, .09))
def spots(rig, b):
    """Skin of every region, on the seamless body."""
    if not hasattr(rig, 'spots'):
        q, out = rig.rest, {}; at = {**b.p, 'spine_': (b.p['waist'] + b.p['neck']) / 2 + np.array([0, .04, 0])}
        for name, (points, r, _) in SPOTS.items():
            for sd, k in ((-1, 'L'), (1, 'R')):
                m = np.zeros(len(q), bool)
                for p in points: c = at.get(p + k, at.get(p)); m |= np.linalg.norm(q - c, axis=1) < r
                m &= q[:, 0] * sd >= -.002
                if name == 'back': m &= q[:, 2] < b.p['waist'][2] - .02
                if name == 'chest': m &= q[:, 2] > b.p['waist'][2] + .02
                out[name + k] = np.nonzero(m)[0]
        rig.spots = out
    return rig.spots

def guide(b, ex, m, good, wrong, camera, room):
    """Where the camera looks for a mistake: the region, at the moment the two forms differ most."""
    rig = b.rig; ids = np.concatenate([spots(rig, b)[m[2] + k] for k in 'LR'])[::5]; c = np.mean([rig.pose(M)[ids].mean(0) for M in wrong[:: max(1, len(wrong) // 6)]], 0); home = np.array(camera['from']); sx = np.sign(home[0]) or 1; body = np.array(camera['center'])
    views = {'side': [(sx, .12, .28), (-sx, .12, .28)], 'front': [(.42 * sx, .14, 1), (-.42 * sx, .14, 1)], 'high': [(.35 * sx, .95, .62), (-.35 * sx, .95, .62)], 'home': []}[m[3]] + [tuple(home)]
    def hidden(v):
        if not len(room): return 0
        v = np.array(v) / np.linalg.norm(v); d = room - c; a = d @ v; return int(((a > .10) & (np.linalg.norm(d - a[:, None] * v, axis=1) < .11)).sum())
    view = np.array(next((v for v in views if hidden(v) < 8), min(views, key=hidden))); view = view / np.linalg.norm(view); h = max(.95, camera['height'] * .66); w = max(.9, min(h, camera['width'] * .7)); center = c * .62 + body * .38
    right = np.cross([0, 1, 0], view); right /= np.linalg.norm(right); track = np.array([rig.pose(M)[ids].mean(0) for Ms in (good, wrong) for M in Ms[:: max(1, len(Ms) // 9)]]) - center      # the marked place stays in the picture all the way
    x, y = track @ right, track @ np.cross(view, right); side = .22 + min(.24, np.ptp(x) * .5); wide = np.ptp(x) + 2 * side
    center = center + right * (np.clip(0, x.max() + side - w / 2, x.min() - side + w / 2) if wide < w else (x.max() + x.min()) / 2); w = max(w, wide); h = max(h, 2 * np.abs(y).max() + .4)
    return dict(center=center.round(3).tolist(), **{'from': view.round(4).tolist()}, height=round(float(h), 3), width=round(float(w), 3), radius=SPOTS[m[2]][2])

def _build(ex, sex):
    b, sha, areas = body(ex['rig'], sex); rig = b.rig; b.stands = {}
    count = round(ex['seconds'] * FPS); keys = count // 2; good = Ms, Ws, bars = solve(b, ex, ex['spec'], keys); gear = equip(b, ex, good)
    wrong, extra_notes = {}, []; clean = inside(rig, Ms); hands = b.flow.hands_apart(Ms[:-1]) if WRONG else {}
    for m in mistakes.of(ex) if WRONG else ():
        if m[4] is None: wrong[m[0]] = m, None, None; continue
        n = keys if len(ex['spec']['keys']) > 5 else max(18, round(keys * .6)); tried = []
        for amount in SHARES:       # as much of the mistake as a body can do
            if amount > SHARES[-1]:     # tried roughly first, and solved in full only when the legs pass: the solving is what takes time
                if {'legs', 'lap'} & set(excess(clean, inside(rig, rough(b, ex, mistakes.spoil(b, ex, m, amount), 18)))): continue
            spec = mistakes.spoil(b, ex, m, amount); live = solve(b, ex, {**spec, 'modes': {**hands, **spec['modes']}}, n); over = excess(clean, inside(rig, live[0])); tried.append((sum(over.values()), -amount, live, over))
            if not over: break
        else: _, _, live, over = min(tried, key=lambda t: t[:2]); extra_notes.append(f'INTO {m[0]} ' + ' '.join(f'{k} {1000 * v:.0f}' for k, v in over.items()))
        g = equip(b, ex, good, live, gear.good); wrong[m[0]] = m, live, g
        if [p[:3] for p in g.moving] != [p[:3] for p in gear.moving] or g.rigid != gear.rigid: extra_notes.append(f'PARTS {m[0]}')
        i = np.linspace(0, keys, 25).astype(int); j = np.linspace(0, n, 25).astype(int); far = np.linalg.norm(Ms[i][:, :, :, 3] - live[0][j][:, :, :, 3], axis=2).max()
        if far < .037: extra_notes.append(f'SAME {m[0]} {1000 * far:.0f}')
        miss = max(w['slack'] for w in live[1])
        if miss > .03: extra_notes.append(f'MISS {m[0]} {1000 * miss:.0f}')
    skins = np.array([rig.pose(M) for M in Ms[:: max(1, keys // 20)]]); lo, hi = skins.min((0, 1)), skins.max((0, 1)); reach = []
    if ex['prop']:
        pts = np.concatenate(shapes_of(ex['prop'])); q = np.array([pts.min(0), pts.max(0)]); q = np.array([[q[i][0], q[j][1], q[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        if ex['held']: reach += [M[rig.joints.index('grip' + k)] @ np.concatenate([q, np.ones((8, 1))], 1).T for M in Ms[::4] for k in ex['held']]; reach = [r.T for r in reach]
        else: reach += [q + c for c in bars[::4]]
    if gear.moving: reach += [e.reshape(-1, 3) for e in gear.ends]
    if reach: r = np.concatenate(reach); lo, hi = np.minimum(lo, np.maximum(r.min(0), lo - .6)), np.maximum(hi, np.minimum(r.max(0), hi + np.array([.6, .3, .6])))
    room = [m[:, :3] for m in ground(gear)] + ([np.concatenate(gear.mesh.v)] if gear.mesh.v else [])
    if room: v = np.concatenate(room); lo, hi = np.minimum(lo, np.maximum(v.min(0), lo - .35)), np.maximum(hi, np.minimum(v.max(0), hi + np.array([.35, .3, .35])))
    lo[1] = max(lo[1], -.05) if lo[1] < 0 else min(lo[1], 0); mid = (lo[2] + hi[2]) / 2       # over the middle of the floor
    Ms[:, :, 2, 3] -= mid; bars[:, 2] -= mid; skins[..., 2] -= mid; lo[2] -= mid; hi[2] -= mid; gear.shift(-mid)
    for _, live, g in wrong.values():
        if live: live[0][:, :, 2, 3] -= mid; live[2][:, 2] -= mid; g.shift(-mid)
    faces, used = [], np.zeros(len(rig.tri), bool)
    for m, _ in ex['muscles']: a = areas[m] & ~used; used |= a; faces.append(np.nonzero(a)[0])
    counts = [3 * (len(rig.tri) - sum(map(len, faces)))] + [3 * len(f) for f in faces]
    low = skins.reshape(-1, 3); low = low[low[:, 1] < .12]; shadows = []
    room = ground(gear) + ([np.concatenate(gear.mesh.v)] if gear.mesh.v else [])
    if room: v = np.concatenate(room); v = v[v[:, 1] < .10]; v = v[:: max(1, len(v) // 1500)]; low = np.concatenate([low] + [v] * max(1, len(low) // max(1, 6 * len(v))))
    if len(low):
        xz = (low[:, [0, 2]] / .12).round(); cells, n = np.unique(xz, axis=0, return_counts=True); order = np.argsort(-n)[:70]; keep = n[order] > n.max() * .03
        shadows = [[round(float(x) * .12, 3), round(float(z) * .12, 3), .16, .05] for x, z in cells[order][keep]]
    view = np.array(ex['camera'], float); view /= np.linalg.norm(view); right = np.cross([0, 1, 0], view); right /= np.linalg.norm(right); up = np.cross(view, right)
    corners = np.array([[a, c, d] for a in (lo[0], hi[0]) for c in (lo[1], hi[1]) for d in (lo[2], hi[2])]); size = lambda d: float(np.ptp(corners @ d))
    head, extra = gear.arrays()
    header = dict(rig=rig.name, rigHash=sha, fps=FPS, steps=[[0]], paths={'good': 'good'}, counts=counts, colors=[12437191] + [0xFF5A4E] * len(faces), bounds=[lo.round(3).tolist(), hi.round(3).tolist()], shadows=shadows,
        camera=dict(center=((lo + hi) / 2).round(3).tolist(), **{'from': view.round(4).tolist()}, height=round(size(up) * 1.1, 3), width=round(size(right) * 1.08, 3)), **head)
    arrays = dict(depth=(np.arange(count) / count).astype('<f4'), good=Ms.astype('<f4'), faces=np.concatenate(faces).astype('<u2'), **extra)
    if ex['prop'] and not ex['spec']['modes'].get('ghost'):      # a ghost is only there for the solver, the machine has the bar
        header['prop'] = ex['prop']
        if ex['held']: header['propJoints'] = ['grip' + k for k in ex['held']]
        else: arrays['goodBar'] = bars.astype('<f4')
    if wrong:
        solid = np.concatenate(room)[::2] if room else np.zeros((0, 3)); header['guides'] = {}; seeds = spots(rig, b)
        for id_, (m, live, g) in wrong.items():
            header['paths'][id_] = id_ if live else 'good'
            header['guides'][id_] = guide(b, ex, m, Ms, live[0] if live else Ms, header['camera'], solid)
            for k in 'LR': arrays[m[2] + k] = seeds[m[2] + k].astype('<u2')
            if not live: continue
            arrays[id_] = live[0].astype('<f4')
            if 'goodBar' in arrays: arrays[id_ + 'Bar'] = live[2].astype('<f4')
            for k, a in g.arrays()[1].items(): arrays[id_ + k[4:]] = a
    if gear.mesh.v:
        gear.mesh.save(DATA / 'equipment', '.new-' + ex['id'] + sex); t = DATA / 'equipment' / ('.new-' + ex['id'] + sex + '.bin'); name = 'set-' + hashlib.sha256(t.read_bytes()).hexdigest()[:12]
        t.replace(DATA / 'equipment' / (name + '.bin')); (DATA / 'equipment' / ('.new-' + ex['id'] + sex + '.json')).replace(DATA / 'equipment' / (name + '.json')); header['stationary'] = name
    write(DATA / 'clips' / f"{ex['id']}-{sex}.bin", header, arrays)
    ang = lambda a, m, c: np.degrees(np.arccos(np.clip((a - m) @ (c - m) / np.linalg.norm(a - m) / np.linalg.norm(c - m), -1, 1)))
    R = lambda v: f'{min(v):.0f}..{max(v):.0f}'; slack = max(w['slack'] for w in Ws)
    knee = [ang(w['hip' + k], w['knee' + k], w['ankle' + k]) for w in Ws for k in 'LR']; elbow = [ang(w['shoulder' + k], w['elbow' + k], w['wrist' + k]) for w in Ws for k in 'LR']; twist = [w['twist' + k] for w in Ws for k in 'LR']
    v = np.diff(skins_all(rig, Ms), axis=0) * 15; acc = np.linalg.norm(np.diff(np.concatenate([v, v[:1]]), axis=0) * 15, axis=-1); at = np.unravel_index(acc.argmax(), acc.shape); acc = acc.max(); where = rig.joints[rig.weight[np.arange(0, len(rig.spans), 23)[at[1]]].argmax()]; when = (at[0] + 1) / keys
    bend = [np.degrees(np.arccos(np.clip(unit(w['wrist' + k] - w['elbow' + k]) @ unit(w['grip' + k] - w['wrist' + k]), -1, 1))) for w in Ws for k in 'LR']
    notes = extra_notes
    if slack > .004: notes.append(f'REACH {1000 * slack:.0f}')
    if min(knee) < 25: notes.append('KNEE')
    if min(elbow) < 22: notes.append('ELBOW')
    if min(twist) < -25 or max(twist) > 210: notes.append('TWIST')
    if max(bend) > 62: runs = [i for i in range(len(Ws)) if max(bend[2 * i:2 * i + 2]) > 62]; notes.append(f'WRIST {max(bend):.0f} at ' + ' '.join(f'{i / (len(Ws) - 1):.2f}' for i in runs if i - 1 not in runs or i + 1 not in runs))
    if skins[..., 1].min() < -.022: notes.append(f'FLOOR {1000 * skins[..., 1].min():.0f} {rig.joints[rig.weight[skins[..., 1].min(0).argmin()].argmax()]}')
    if acc > (ex['spec']['modes']['fast'] if ex['spec']['modes'].get('fast', 0) > 1 else 60 if ex['spec']['flow'] or 'fast' in ex['spec']['modes'] else 40): notes.append(f'JERK {acc:.0f} {where} {when:.2f}')
    return f"{ex['id']:42}{sex:7} knee {R(knee):9} elbow {R(elbow):9} turn {R(twist):9} wrist {R(bend):7} low {1000 * skins[..., 1].min():4.0f} acc {acc:3.0f} {' '.join(notes)}"

def ground(gear):
    """Points of the machines that stand still, in the room."""
    out = []
    for name, *at in gear.pieces + [[n, *w[0]] for n, w in zip(gear.rigid, gear.ways)]:
        R = matrix(at[3:]); out.append(surface(name)[::3] @ R.T + at[:3])
    return out

SHAPES = {}
def shapes_of(name):
    if name not in SHAPES: SHAPES[name] = lib.HELD[name]().v
    return SHAPES[name]

def touch(name):
    """What of a held thing may meet the body: points about 3 cm apart."""
    if name not in TOUCH: m = lib.HELD[name](); v, _, i, _, _ = m.merged(); TOUCH[name] = probe([(v, i)], .03, 300 if np.ptp(v[:, 0]) < 1 else 420, .62)
    return TOUCH[name]
TOUCH = {}

def skins_all(rig, Ms): return np.array([p.pose(M) for p in [_probe(rig)] for M in Ms])
def _probe(rig):
    from flow import Part
    if not hasattr(rig, 'probe'): rig.probe = Part(rig, np.arange(0, len(rig.spans), 23))
    return rig.probe

def main():
    want = sys.argv[1:]; pick = [i for i, e in enumerate(lib.ALL) if not want or e['id'] in want or 'set:' + e['set'] in want]
    ids = [e['id'] for e in lib.ALL]; twice = {i for i in ids if ids.count(i) > 1}
    if twice: print('TWICE', twice)
    for name in {lib.ALL[i]['prop'] for i in pick} - {None}: lib.HELD[name]().save(DATA / 'equipment', name)
    jobs = [(i, s) for i in pick for s in os.environ.get('SEX', 'male female').split()]; quiet = True
    with ProcessPoolExecutor(9) as pool:
        for line in pool.map(build, jobs, chunksize=1):
            if not quiet or line.startswith('FAIL') or any(w in line for w in ('REACH', 'WRIST', 'KNEE', 'ELBOW', 'TWIST', 'FLOOR', 'JERK', 'PARTS', 'SAME', 'MISS', 'INTO')): print(line)
    done = [e for e in lib.ALL if all((DATA / 'clips' / f"{e['id']}-{s}.bin").exists() for s in ('male', 'female'))]
    (DATA / 'catalog.json').write_text(json.dumps([dict(id=e['id'], name=e['name'], muscles=[dict(name=m, share=s) for m, s in e['muscles']], mistakes=[dict(id=m[0], label=m[1], region=m[2]) for m in mistakes.of(e)] if WRONG else [], frames=round(e['seconds'] * FPS), fps=FPS, set=e['set']) for e in done], indent=1)); print(len(pick), 'built,', len(done), 'in the catalogue')

if __name__ == '__main__': main()
