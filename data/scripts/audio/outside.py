"""The same measurement for recordings made beside the track: lines and gaps of a car standing still at high revs (practice starts) and of cars going past.
Run: uv run --with numpy --with scipy python data/scripts/audio/outside.py     writes research/audio/track/outside.npz"""
import sys, glob, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import track_rpm as T, orders as O
np.set_printoptions(linewidth=230, precision=0, suppress=True); R = T.R; out = {}
for name in ('pstart_bahrain26', 'track_spa26a', 'track_spa26b', 'start_china26'):
    x = T.load(name).mean(1); D = {k: [] for k in ('t', 'rpm', 'conf', 'L', 'N', 'lev', 'slope')}
    for f in sorted(glob.glob(str(R/f'research/audio/track/{name}_*.npz'))):
        z = np.load(f); tt, rr, cc = z['t'], z['rpm'], z['conf']; sr, dj = O.smooth_rpm(tt, rr, cc); y, ct = O.cycles(x, 0, tt, sr, tt[0]+.1, tt[-1]-.1); L, N, m = O.levels(y); t = ct[m.clip(0, len(ct)-1)]; i = np.searchsorted(tt, t).clip(0, len(tt)-1); q = (cc[i] > .42) & (dj[i] > .1); j = np.minimum(i+20, len(sr)-1)
        for k, v in dict(t=t, rpm=sr[i], conf=cc[i], L=L, N=N, lev=10*np.log10((10**(L/10)+10**(N/10)).sum(1)), slope=(sr[j]-sr[i])/sr[i]/.2).items(): D[k].append(v[q])
    D = {k: np.concatenate(v) for k, v in D.items()}; out |= {f'{name}/{k}': v for k, v in D.items()}; print(f"\n{name}: {len(D['t'])} pieces")
    for lo in (6000, 8000, 9500, 10500, 11500, 12500):
        m = (D['rpm'] >= lo) & (D['rpm'] < lo+1000)
        if m.sum() > 25: v = np.median(D['L'][m]-D['lev'][m][:, None], 0); g = np.median(D['N'][m]-D['lev'][m][:, None], 0); print(f'  {lo:5d} {m.sum():5d}  lines 1-24', v[:24], ' 30 36 48 72 96', v[[29, 35, 47, 71, 95]], ' gap at 3 6 12 24 48 96', g[[2, 5, 11, 23, 47, 95]])
np.savez(R/'research/audio/track/outside.npz', **out)
