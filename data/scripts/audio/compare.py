"""Every onboard clip of this race against our own sound for the same car and the same second: revs, engine lines 1-24 and spectrum. Run: uv run --with numpy --with scipy python data/scripts/audio/compare.py"""
import sys, json, subprocess, tempfile, numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import track_rpm as T, orders as O
from scipy.io import wavfile
B = 1000*2.**(np.arange(-9, 10)/3)
def measure(x):
    Q = T.score(x); r = T.path(Q); t = (np.arange(len(r))*T.HOP+T.WIN/2)/T.SR; c = Q[np.arange(len(r)), r]; rr = O.smooth_rpm(t, T.RPM[r], c)[0]; y, ct = O.cycles(x, 0, t, rr, .2, len(x)/T.SR-.2)[:2]; L, N, m = O.levels(y); k = np.interp(ct[m.clip(0, len(ct)-1)], t, c) > .35; L = L[k] if k.sum() > 5 else L; L = np.median(L-10*np.log10((10**(L[:, :48]/10)).sum(1))[:, None], 0)
    W = 8192; F = (np.abs(np.fft.rfft(np.stack([x[i:i+W] for i in range(0, len(x)-W, 4096)])*np.hanning(W), axis=1))**2).mean(0); f = np.fft.rfftfreq(W, 1/T.SR); S = np.array([10*np.log10(F[(f > b/1.122) & (f <= b*1.122)].sum()/F.sum()+1e-9) for b in B]); return t, rr, c, L[:24], S
def one(s):
    n = s['b']-s['a']
    with tempfile.TemporaryDirectory() as d: subprocess.run(['bun', str(T.R/'data/scripts/audio/render.ts'), f'{d}/o.wav', f"{s['a']+s['offset']:.2f}", f'{n:.2f}', f"inside:{s['car']}", 'raw'], check=True, capture_output=True); o = wavfile.read(f'{d}/o.wav')[1].astype(np.float32).mean(1)/32768
    a, b = measure(T.load('race_onboards', s['a'], n).mean(1)), measure(o); q = (a[2][:len(b[2])] > .35) & (b[2][:len(a[2])] > .35); m = min(len(a[1]), len(b[1])); return s['car'], n, np.median(np.abs(a[1][:m]-b[1][:m])[q[:m]]) if q.any() else np.nan, np.corrcoef(a[3], b[3])[0, 1], np.median(np.abs(a[3]-b[3])), np.median(np.abs(a[4]-b[4]))
if __name__ == '__main__':
    J = json.loads((T.R/'research/audio/track/align.json').read_text())
    with ThreadPoolExecutor(6) as P: E = list(P.map(one, J))
    print(' car  length  revs off by  engine lines: likeness, off by  spectrum off by')
    for e in E: print(f'{e[0]:4d} {e[1]:5.0f} s {e[2]:8.0f} rpm {e[3]:15.2f} {e[4]:9.1f} dB {e[5]:14.1f} dB')
    print('middle:', *np.round(np.nanmedian(np.array(E)[:, 2:], 0), 2))
