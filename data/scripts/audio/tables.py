"""Measurements -> what the player needs: public/audio/engine.json. No sample of any recording goes in, only levels, shares and spectra.
inside / outside: level (dB) of lines 1..96 at the rev nodes, on and off the throttle; steady: how much of a line is steady; per team: difference to the average car (inside)
noise: spectra in third-octave bands: inside (engine and wind, by speed), outside engine, and the rush of a car going past.
Run: uv run --with numpy --with scipy python data/scripts/audio/tables.py"""
import sys, json, glob, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import track_rpm as T
R = T.R; Q = np.load(R/'research/audio/track/orders.npz'); D = {k: Q[k] for k in Q.files}; O = np.load(R/'research/audio/track/outside.npz'); NODE = np.array([4000, 5500, 7000, 8000, 9000, 10000, 10750, 11500, 12250, 13000.]); K = np.arange(1, 97)
TEAM = {1: 'mclaren', 81: 'mclaren', 3: 'redbull', 6: 'redbull', 10: 'alpine', 12: 'mercedes', 63: 'mercedes', 16: 'ferrari', 44: 'ferrari', 27: 'audi', 41: 'racingbulls', 87: 'haas'}
BAND = 1000*2.**(np.arange(-13, 13)/3)                                                         # 50 Hz to 16 kHz
def local(x, Y, w0, node, bw):
    """Weighted mean at every node; far from data it takes the nearest data."""
    out = []
    for n in node:
        w = w0*np.exp(-.5*((x-np.clip(n, np.percentile(x, 2), np.percentile(x, 98)))/bw)**2); out.append((w[:, None]*Y).sum(0)/w.sum())
    return np.array(out)
def smooth_k(v, a=6):
    """Lines above 40 carry little detail worth keeping."""
    w = v.copy()
    for k in range(40, len(v)): w[k] = v[max(k-a, 0):k+a+1].mean()
    return w
tone = lambda L, N: 10*np.log10(np.maximum(10**(L/10)-10**(N/10), 10**((L-9)/10)))               # the line without the noise under it
q = (D['conf'] > .38) & (D['jump'] > .08); on, off = q & (D['throttle'] > 90), q & (D['throttle'] < 8); X = tone(D['L'], D['N']); tot = 10*np.log10((10**(X[:, :48]/10)).sum(1)); X = X-tot[:, None]
cars = D['car']; wt = np.array([1/np.sqrt((on & (cars == c)).sum()+20.) for c in cars])
ins = {n: np.array([smooth_k(r) for r in local(D['rpm'][m], X[m], wt[m], NODE, 420)]) for n, m in (('on', on), ('off', off))}
team = {}
for t in sorted(set(TEAM.values())):
    m = on & np.isin(cars, [c for c, v in TEAM.items() if v == t])
    if m.sum() < 12: continue
    base = np.array([np.interp(D['rpm'][m], NODE, ins['on'][:, k]) for k in range(96)]).T; d = np.median(X[m]-base, 0); n = m.sum(); d = d*n/(n+25.); team[t] = np.round(np.clip(smooth_k(d, 4), -12, 14), 1).tolist()
# outside: average of the three trackside sources, each brought to the same total first; no loaded/unloaded split there, so the inside difference is applied, halved
Y, r, w = [], [], []
for s in ('pstart_bahrain26', 'track_spa26a', 'track_spa26b', 'start_china26'):
    L, N = O[f'{s}/L'], O[f'{s}/N']; x = tone(L, N); x = x-10*np.log10((10**(x[:, :48]/10)).sum(1))[:, None]; Y.append(x); r.append(O[f'{s}/rpm']); w.append(np.full(len(x), {'start_china26': .15}.get(s, 1.)/np.sqrt(len(x))))
Y, r, w = np.concatenate(Y), np.concatenate(r), np.concatenate(w); o_on = np.array([smooth_k(v) for v in local(r, Y, w, NODE, 420)]); o_off = o_on+np.clip((ins['off']-ins['on'])*.5, -6, 6)
# noise: gap level per Hz, read in bands
def bands(N, rpm, tot):
    f = (K+.5)*rpm[:, None]/120; d = N-10*np.log10(5*rpm[:, None]/120/8)-tot[:, None]                 # the gap value stands for 5 bins of 1/8 line spacing: per Hz
    return np.array([np.interp(np.log(BAND), np.log(f[i]), d[i]) for i in range(len(f))])
B = bands(D['N'], D['rpm'], tot); sp = np.array([60, 120, 180, 240, 300, 340.]); wind = local(D['speed'][q], B[q], np.ones(q.sum()), sp, 22)
oB, oV = [], []
for s in ('pstart_bahrain26',):
    L, N = O[f'{s}/L'], O[f'{s}/N']; x = tone(L, N); oB.append(bands(N, O[f'{s}/rpm'], 10*np.log10((10**(x[:, :48]/10)).sum(1))))
stand = np.median(np.concatenate(oB), 0)
# the rush of a passing car: the loudest moments above 2.5 kHz in the trackside clips, against the quiet around them
rush = []
for s in ('track_spa26a', 'track_spa26b'):
    x = T.load(s).mean(1); W = 4096; F = np.abs(np.fft.rfft(np.stack([x[i:i+W] for i in range(0, len(x)-W, 1024)])*np.hanning(W), axis=1))**2; f = np.fft.rfftfreq(W, 1/T.SR); hf = F[:, f > 2500].sum(1); hi = hf > np.percentile(hf, 93); P = np.array([[F[m][:, (f > b/1.13) & (f <= b*1.13)].mean() for b in BAND] for m in (hi, hf < np.percentile(hf, 40))]); rush.append(10*np.log10(np.maximum(P[0]-P[1], P[0]*.1))); print(s, 'loud part above the quiet part in dB, 50 Hz to 16 kHz', np.round(10*np.log10(P[0]/P[1])).astype(int))
rush = np.mean([v-v.max() for v in rush], 0)
steady = [0.07, 0.42, 0.45, 0.8, 0.67, 0.51, 0.6, 0.56, 0.55, 0.48, 0.47, 0.7, 0.59, 0.43, 0.58, 0.58, 0.54, 0.51, 0.48, 0.45, 0.42, 0.42, 0.34, 0.42]+np.repeat([.32, .28, .2, .16, .12, .09, .08, .08, .07], 8).tolist()    # fine.py, part 1
J = dict(rpm=NODE.tolist(), inside={k: np.round(v, 1).tolist() for k, v in ins.items()}, outside=dict(on=np.round(o_on, 1).tolist(), off=np.round(o_off, 1).tolist()), team=team, steady=np.round(steady, 2).tolist(), bands=np.round(BAND).tolist(), windSpeed=sp.tolist(), wind=np.round(wind, 1).tolist(), exhaustNoise=np.round(stand, 1).tolist(), rush=np.round(rush, 1).tolist())
(R/'public/audio').mkdir(exist_ok=True); (R/'public/audio/engine.json').write_text(json.dumps(J, separators=(',', ':'))); print('teams', list(team), 'size kB', round((R/'public/audio/engine.json').stat().st_size/1e3))
np.set_printoptions(linewidth=220, precision=0, suppress=True); print('outside, 11500, on, lines 1-24', o_on[7][:24]); print('inside', ins['on'][7][:24]); print('wind per Hz at 120 and 300 km/h', wind[1][::3], wind[4][::3]); print('exhaust noise', stand[::3]); print('rush', rush[::3])
