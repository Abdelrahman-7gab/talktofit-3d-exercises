"""Checks that every clip has all its equipment files: python3 motions/files.py [clean]. clean removes the drawn sets that no clip uses."""
import json, struct, sys
from pathlib import Path
DATA = Path(__file__).resolve().parent.parent / 'data'

def header(f): b = f.read_bytes(); return json.loads(b[8:struct.unpack('<I', b[4:8])[0]].decode())
def needs(h): return {x for x in [h.get('stationary'), h.get('prop'), *(p[0] for p in h.get('pieces', [])), *h.get('rigid', [])] if x}
def there(name): return all((DATA / 'equipment' / f'{name}.{k}').exists() for k in ('json', 'bin'))

if __name__ == '__main__':
    ids = [e['id'] for e in json.loads((DATA / 'catalog.json').read_text())]; clips = [DATA / 'clips' / f'{i}-{s}.bin' for i in ids for s in ('male', 'female')]
    lost = [f.name for f in clips if not f.exists()]; used, bad = set(), []
    for f in clips:
        if f.exists(): n = needs(header(f)); used |= n; bad += [f.stem] * any(not there(x) for x in n)
    print(len(clips), 'clips,', len(lost), 'missing,', len(bad), 'without some equipment'); [print(x) for x in lost + bad]
    old = {f for f in (DATA / 'equipment').glob('set-*') if f.stem not in used}; print(len(old), 'unused files')
    if 'clean' in sys.argv and not lost + bad: [f.unlink() for f in old]
    sys.exit(bool(lost or bad))
