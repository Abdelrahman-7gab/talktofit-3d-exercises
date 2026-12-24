"""Pictures for review: python3 motions/see.py out-prefix [set:name|id ...] [sex=male,female] [per=26]. Several sheets run side by side."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from rig import ROOT
out, args = sys.argv[1], sys.argv[2:]; opt = dict(a.split('=') for a in args if '=' in a); want = [a for a in args if '=' not in a]
cat = json.loads((ROOT / 'data/catalog.json').read_text()); ids = [e['id'] for e in cat if not want or e['id'] in want or 'set:' + e.get('set', '') in want]
sex = opt.get('sex', 'male'); per = int(opt.get('per', 24)) // len(sex.split(',')); shots = opt.get('shots', 'home:0,home:.25,home:.5,side:.25,side:.5'); size = opt.get('size', '170x170'); across = int(opt.get('across', 2))
w, h = map(int, size.split('x'))
def shot(i):
    part = ids[i * per:(i + 1) * per]; rows = -(-len(part) * len(sex.split(',')) // across); f = f'{out}{i}.png'
    subprocess.run([ROOT / 'motions/look.sh', f, f'ids={",".join(part)}&sex={sex}&shots={shots}&size={size}&across={across}&zoom={opt.get("zoom", 1.05)}', str(w * across * len(shots.split(','))), str(h * rows)], check=True); print(f, *part)
with ThreadPoolExecutor(4) as pool: list(pool.map(shot, range(-(-len(ids) // per))))
