"""Revs of an F1 V6 read from a recording. The four-stroke cycle takes two turns, so every line of the engine sits on a multiple of rpm/120 (half orders).
Run: uv run --with numpy --with scipy python data/scripts/audio/track_rpm.py <name> [from s] [length s]    reads research/audio/wav/<name>.wav, writes research/audio/track/<name>.npz (t, rpm, conf)
Score of a candidate: whitened level on its lines minus the level halfway between them (that rules out the double), then the best path through time: slow drift is free, a jump (gear change) costs."""
import sys, numpy as np
from pathlib import Path
from scipy.io import wavfile
from scipy.ndimage import median_filter
R = Path(__file__).resolve().parents[3]; HOP = 480; WIN = 4096; SR = 48000; RPM = np.arange(3600, 13600, 12.)
def load(name, a=0, n=None):
    sr, x = wavfile.read(R/f'research/audio/wav/{name}.wav', mmap=True); x = x[int(a*sr):None if n is None else int((a+n)*sr)]; return x.astype(np.float32)/32768.
def score(x, kmax=44):
    n = (len(x)-WIN)//HOP; w = np.hanning(WIN).astype(np.float32); NF = 8192; out = np.zeros((n, len(RPM)), np.float32); df = SR/NF
    k = np.arange(1, kmax+1); wt = np.where(k % 6 == 0, 1.6, np.where(k % 3 == 0, 1.25, 1.)); wt = wt/wt.sum(); fk = RPM[:, None]/120*k/df; fm = RPM[:, None]/120*(k+.5)/df
    i0, m0 = np.floor(fk).astype(int), np.floor(fm).astype(int); u, um = (fk-i0).astype(np.float32), (fm-m0).astype(np.float32); wt = wt.astype(np.float32); B = 200
    for a in range(0, n, B):
        F = np.stack([x[(a+j)*HOP:(a+j)*HOP+WIN] for j in range(min(B, n-a))])*w; S = np.log(np.abs(np.fft.rfft(F, NF))[:, :1200]+1e-5).astype(np.float32); S -= median_filter(S, size=(1, 61)); S = np.clip(S, -1., 2.5)
        for j in range(len(S)): s = S[j]; out[a+j] = ((s[i0]*(1-u)+s[i0+1]*u)*wt).sum(1)-((s[m0]*(1-um)+s[m0+1]*um)*wt).sum(1)
    return out
def path(Q, drift=9, jump=1.1):
    n, m = Q.shape; C = Q[0].copy(); P = np.zeros((n, m), np.int32); idx = np.arange(m)
    for t in range(1, n):
        best = C.copy(); arg = idx.copy()
        for d in range(1, drift+1):
            p = .004*d
            v = np.r_[np.full(d, -9e9), C[:-d]]-p; q = v > best; best[q] = v[q]; arg[q] = idx[q]-d
            v = np.r_[C[d:], np.full(d, -9e9)]-p; q = v > best; best[q] = v[q]; arg[q] = idx[q]+d
        g = int(C.argmax()); q = C[g]-jump > best; best[q] = C[g]-jump; arg[q] = g; P[t] = arg; C = best+Q[t]
    i = int(C.argmax()); r = np.zeros(n, int)
    for t in range(n-1, -1, -1): r[t] = i; i = P[t, i]
    return r
if __name__ == '__main__':
    name = sys.argv[1]; a = float(sys.argv[2]) if len(sys.argv) > 2 else 0; n = float(sys.argv[3]) if len(sys.argv) > 3 else None
    x = load(name, a, n).mean(1); Q = score(x); r = path(Q); t = a+(np.arange(len(r))*HOP+WIN/2)/SR; c = Q[np.arange(len(r)), r]
    np.savez(R/f'research/audio/track/{name}.npz', t=t, rpm=RPM[r], conf=c); print(name, len(t), 'frames; confident', f'{(c > .35).mean():.0%}', 'rpm 5/50/95 %', np.percentile(RPM[r][c > .35], [5, 50, 95]).astype(int) if (c > .35).any() else '-')
