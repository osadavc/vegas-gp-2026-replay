"""Level of every engine line (half orders 1 to 96) and of the noise between them, in pieces of 8 engine cycles, together with what the car was doing (race data).
The recording is first resampled so that one engine cycle (two turns of the crank) always has 512 samples: then a rev change no longer smears the lines.
Run: uv run --with numpy --with scipy python data/scripts/audio/orders.py      writes research/audio/track/orders.npz"""
import sys, json, glob, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import track_rpm as T, align as A
R = T.R; NC = 8; NS = 512; KM = 96
def smooth_rpm(t, r, c):
    """Fine rev curve: small steps of the tracker's grid removed, gear changes kept."""
    from scipy.ndimage import median_filter, gaussian_filter1d
    r = median_filter(r, 5); cut = np.flatnonzero(np.abs(np.diff(r)) > 130)+1; out = r.astype(float).copy()
    for a, b in zip(np.r_[0, cut], np.r_[cut, len(r)]):
        if b-a > 6: out[a:b] = gaussian_filter1d(r[a:b].astype(float), 3, mode='nearest')
    d = np.full(len(r), 99.)
    for q in cut: d = np.minimum(d, np.abs(np.arange(len(r))-q)*T.HOP/T.SR)
    return out, d
def refine(seg, r, f=np.linspace(-.006, .006, 13)):
    pass
def cycles(x, t0, tt, rr, a, b):
    """x resampled to NS samples a cycle between a and b seconds; also the time of every cycle."""
    n = int((b-a)*T.SR); ts = a+np.arange(n)/T.SR; ph = np.cumsum(np.interp(ts, tt, rr)/120)/T.SR; m = int(ph[-1]-ph[0])-1; g = ph[0]+np.arange(m*NS)/NS; tg = np.interp(g, ph, ts); i = (tg-t0)*T.SR; j = np.floor(i).astype(int); u = (i-j).astype(np.float32); ok = j+2 < len(x)
    j = np.where(ok, j, 0); xm, x0, x1, x2 = x[j-1], x[j], x[j+1], x[j+2]   # 4-point Hermite
    y = x0+.5*u*(x1-xm+u*(2*xm-5*x0+4*x1-x2+u*(3*(x0-x1)+x2-xm))); return y*ok, tg[::NS]
def levels(y):
    """Power on every line and in the gap above it (per piece of NC cycles, half overlapped), in dB; the gap is scaled to the same width as the line."""
    P = NC*NS; w = np.hanning(P).astype(np.float32); n = (len(y)-P)//(P//2)+1; F = np.abs(np.fft.rfft(np.stack([y[i*P//2:i*P//2+P] for i in range(n)])*w, axis=1))**2/(w**2).sum()/P*2; k = np.arange(1, KM+1)*NC
    L = sum(F[:, k+d] for d in (-2, -1, 0, 1, 2)); N = sum(F[:, k+d] for d in (3, 4, 5))*5/3; return 10*np.log10(L+1e-12), 10*np.log10(N+1e-12), np.arange(n)*NC//2+NC//2
if __name__ == '__main__':
    C = A.cars(); seg = json.loads((R/'research/audio/track/align.json').read_text()); X = T.load('race_onboards'); mono = X.mean(1); print('side/mid', round(20*np.log10(np.std(X[:, 0]-X[:, 1])/np.std(X[:, 0]+X[:, 1])), 1), 'dB')
    zz = [np.load(f) for f in sorted(glob.glob(str(R/'research/audio/track/race_onboards_*.npz')), key=lambda f: int(f.split('_')[-1][:-4]))]; tt = np.concatenate([z['t'] for z in zz]); rr = np.concatenate([z['rpm'] for z in zz]); cc = np.concatenate([z['conf'] for z in zz]); o = np.argsort(tt); tt, rr, cc = tt[o], rr[o], cc[o]; sr, dj = smooth_rpm(tt, rr, cc)
    out = {k: [] for k in ('t', 'race', 'car', 'rpm', 'conf', 'jump', 'speed', 'gear', 'throttle', 'brake', 'L', 'N')}
    for s in seg:
        y, ct = cycles(mono, 0, tt, sr, max(s['a'], .2), s['b']-.2); L, N, m = levels(y); t = ct[m.clip(0, len(ct)-1)]; c = C[s['car']]; i = np.searchsorted(tt, t).clip(0, len(tt)-1); race = t+s['offset']
        for k, v in dict(t=t, race=race, car=np.full(len(t), s['car']), rpm=sr[i], conf=cc[i], jump=dj[i], L=L, N=N, speed=np.interp(race, c['t'], c['speed']), gear=np.interp(race, c['t'], c['n_gear']), throttle=np.interp(race, c['t'], c['throttle']), brake=np.interp(race, c['t'], c['brake'])).items(): out[k].append(v)
    out = {k: np.concatenate(v) for k, v in out.items()}; np.savez(R/'research/audio/track/orders.npz', **out)
    q = (out['conf'] > .35) & (out['jump'] > .08); print('pieces', len(q), 'used', q.sum()); D = out
    np.set_printoptions(linewidth=230, precision=0, suppress=True)
    for name, z in (('full throttle', D['throttle'] > 95), ('off throttle', (D['throttle'] < 5))):
        for lo in range(7000, 12600, 1000):
            m = q & z & (D['rpm'] >= lo) & (D['rpm'] < lo+1000)
            if m.sum() > 12: print(name, lo, m.sum(), 'lines 1-24', np.median(D['L'][m], 0)[:24], 'gap', np.median(D['N'][m], 0)[[2, 5, 11, 23, 47, 95]])
    for car in np.unique(D['car']):
        m = q & (D['car'] == car) & (D['throttle'] > 95) & (D['rpm'] > 10500)
        if m.sum() > 12: v = np.median(D['L'][m], 0); print(f'car {car:3d} {m.sum():4d}', v[[2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 35, 41, 47]], 'others', v[[0, 1, 3, 4, 6, 7]], 'gap', np.median(D['N'][m], 0)[[5, 23, 47]])
