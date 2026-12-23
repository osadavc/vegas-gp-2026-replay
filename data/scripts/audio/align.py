"""Which car and which race second does a recording show? The tracked revs are compared with the revs of every car at every moment of the race.
Run: uv run --with numpy python data/scripts/audio/align.py race_onboards_*   writes research/audio/track/align.json: [{file, a, b, car, offset, err}] (race time = recording time + offset)"""
import sys, json, glob, numpy as np
from datetime import datetime
from pathlib import Path
R = Path(__file__).resolve().parents[3]; T0 = datetime.fromisoformat(json.loads((R/'public/data/race.json').read_text())['t0Iso'].replace('Z', '+00:00')).timestamp(); FS = 10
def cars(folder='data/raw', keys=('rpm', 'speed', 'n_gear', 'throttle', 'brake'), t0=T0, a=-30, b=5500):
    out = {}; g = np.arange(a, b, 1/FS)
    for f in sorted(glob.glob(str(R/folder/'car_data_*.json'))):
        D = json.load(open(f)); t = np.array([datetime.fromisoformat(d['date']).timestamp() for d in D])-t0; n = int(f.split('_')[-1][:-5]); o = np.argsort(t); q = {k: np.array([D[i][k] or 0 for i in o], float) for k in keys}; q['raw_t'] = t[o]
        if (q['rpm'] > 5000).sum() < 100: continue
        out[n] = {k: np.interp(g, t[o], q[k]) for k in keys} | {'t': g, 'raw': q}
    return out
def match(rt, rr, rc, C, win=7.0, step=2.0):
    """Best car and offset for windows of the recording; median error in rpm, robust to gear-change moments."""
    out = []; g0 = next(iter(C.values()))['t'][0]
    for a in np.arange(rt[0], rt[-1]-win, step):
        ts = np.arange(a, a+win, .25); k = np.searchsorted(rt, ts).clip(0, len(rt)-1); ok = rc[k] > .35
        if ok.sum() < 16 or np.ptp(rr[k][ok]) < 900: continue
        r = rr[k][ok]; d = np.round((ts[ok]-a)*FS).astype(int); best = (9e9, 0, 0); 
        for n, c in C.items():
            v = c['rpm']; N = len(v)-int(win*FS)-2; E = np.zeros(N, np.float32)
            for q, dd in zip(r, d): E += np.minimum(np.abs(v[dd:dd+N]-q), 900)
            i = int(E.argmin()); e = E[i]/len(r)
            if e < best[0]: best = (float(e), n, i/FS+g0-a)
        out.append((float(a), *best))
    return out
if __name__ == '__main__':
    C = cars(); print(len(C), 'cars'); W = []
    for f in sorted((x for p in sys.argv[1:] for x in glob.glob(str(R/f'research/audio/track/{p}.npz'))), key=lambda f: int(f.split('_')[-1][:-4])):
        z = np.load(f); W += [(Path(f).stem, *w) for w in match(z['t'], z['rpm'], z['conf'], C)]
    seg = []
    for f, a, e, n, o in W:
        s = seg[-1] if seg else None
        if s and s['car'] == n and abs(s['offset']-o) < .6: s['b'] = a+7; s['errs'].append(e); s['off'].append(o)
        else: seg.append(dict(a=a, b=a+7, car=n, offset=o, errs=[e], off=[o]))
    good = [s for s in seg if len(s['errs']) >= 2 and np.median(s['errs']) < 260]
    for s in good: s['offset'] = round(float(np.median(s['off'])), 2); s['err'] = round(float(np.median(s['errs']))); s['windows'] = len(s.pop('errs')); s.pop('off'); print(f"{s['a']:6.0f}-{s['b']:<6.0f} car {s['car']:3d}  race t {s['a']+s['offset']:8.1f}  err {s['err']} rpm  windows {s['windows']}")
    print('windows', len(W), 'explained', sum(s['windows'] for s in good)); (R/'research/audio/track/align.json').write_text(json.dumps(good))
