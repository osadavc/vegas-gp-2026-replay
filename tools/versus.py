"""Real video frame on the left, our picture from the same spot on the right, with numbers for the upper half (scenery) and the road.
uv run -q --with pillow --with numpy python tools/versus.py --out shots/compare/mine.jpg turn8 strip_openai ...     (no ids = all)
Ids come from research/track/benchmarks.json (solved cameras) and research/track/moments.json ({id, video, second, query}: same place and moment through our own cameras)."""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); a = sys.argv[1:]
out = a.pop(a.index('--out')+1) if '--out' in a else 'shots/compare/versus.jpg'; a = [x for x in a if x != '--out']
L = []
for b in json.load(open('research/track/benchmarks.json')):
    c = b['camera']; on = 'antonelli' in b['video']
    L.append(dict(id=b['id'], video=b['video'], second=b['second'], crop=on, query=f"t=300&ui=0&cam={'tcam' if on else 'tv'}&pose={c['x']},{c['y']},{c['z']},{c['yaw']},{c['pitch']},{c['roll']},{c['fov']}"))
if os.path.exists('research/track/moments.json'): L += json.load(open('research/track/moments.json'))
L = [x for x in L if not a or x['id'] in a]; assert L, 'no such id'
d = tempfile.mkdtemp(); args = sum([[f"{d}/{x['id']}.png", x['query']] for x in L], [])
subprocess.run(['node', 'tools/shot.mjs', *args, '--timeout', '40'], stdout=subprocess.DEVNULL, check=False)
W, H = 800, 450; rows = []
def nums(im):
    p = np.asarray(im.resize((640, 360) if im.height/im.width > .4 else (640, 157))).astype(float); h = p.shape[0]; up = p[:int(h*.45), 110:]; g = up@[.3, .59, .11]; mx, mn = up.max(2), up.min(2); s = (mx-mn)/np.maximum(mx, 1)
    e = np.abs(np.diff(g, axis=1)).mean()+np.abs(np.diff(g, axis=0)).mean(); return dict(dark=np.percentile(g, 5), mid=np.median(g), light=np.percentile(g, 95), colour=100*((s > .45) & (mx > 90)).mean(), detail=e, road=np.median(p[int(h*.7):int(h*.85), 200:440]@[.3, .59, .11]))
for x in L:
    r = Image.open(f"research/video/stills/{x['video']}/{int(round(x['second'])):04d}.jpg").convert('RGB'); f = f"{d}/{x['id']}.png"
    if not os.path.exists(f): print(x['id'], 'no picture from the app'); continue
    q = Image.open(f).convert('RGB')
    if x.get('crop'): r = r.crop((0, 0, r.width, int(r.height*470/1080))); q = q.crop((0, int(q.height*363/1080), q.width, int(q.height*833/1080)))
    h = int(W*r.height/r.width); rows.append((x['id'], r.resize((W, h)), q.resize((W, h)))); A, B = nums(r), nums(q); print(x['id'].ljust(20), '  '.join(f"{k} {A[k]:.0f}/{B[k]:.0f}" for k in A))
o = Image.new('RGB', (W*2+6, sum(r.height+6 for _, r, _ in rows))); y = 0
for n, r, q in rows: o.paste(r, (0, y)); o.paste(q, (W+6, y)); ImageDraw.Draw(o).text((6, y+4), n, fill='yellow'); y += r.height+6
os.makedirs(os.path.dirname(out) or '.', exist_ok=True); o.save(out, quality=90); print('numbers are real/ours; picture:', out)
