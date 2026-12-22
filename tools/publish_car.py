#!/usr/bin/env python3
"""Put a finished car on the live site: tools/publish_car.py <team> [--check]
Copies blender/cars/<team>/out/ to public/models/cars/, manifest last, and lists the team in index.json, which switches the site to it. Stops if any file the manifest names is missing or empty."""
import fcntl, json, os, shutil, sys
from pathlib import Path
if len(sys.argv) < 2: sys.exit(__doc__)
team, check = sys.argv[1], '--check' in sys.argv
root = Path(__file__).resolve().parent.parent
out, pub = root / 'blender/cars' / team / 'out', root / 'public/models/cars'
man = out / f'{team}.json'
if not man.exists(): sys.exit(f'not published: {man} does not exist')
m = json.loads(man.read_text())
files = [l['file'] for l in m['lods']] + [d[k] for d in m['drivers'].values() for k in ('livery', 'liverySmall', 'helmet')]
bad = [f for f in files if not f or not (out / f).is_file() or (out / f).stat().st_size == 0]
if len(m['lods']) != 3: bad.append(f"3 LODs (manifest has {len(m['lods'])})")
if len(m['drivers']) != 2: bad.append(f"2 drivers (manifest has {len(m['drivers'])})")
bad += [f'source {s}' for s in m.get('sources', []) if s.startswith(('research/', 'blender/')) and not (root / s).exists()]
if bad: sys.exit('not published, missing: ' + ', '.join(bad))
if check: sys.exit(print(f'{team}: complete, {len(files)} files') or 0)
for f in files + [man.name]:
    tmp = pub / (f + '.tmp'); shutil.copyfile(out / f, tmp); os.replace(tmp, pub / f)
with open(pub / '.index.lock', 'w') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    idx = pub / 'index.json'; teams = json.loads(idx.read_text()) if idx.exists() else []
    if team not in teams:
        tmp = pub / 'index.json.tmp'; tmp.write_text(json.dumps(teams + [team])); os.replace(tmp, idx)
print(f'{team}: published {len(files) + 1} files')
