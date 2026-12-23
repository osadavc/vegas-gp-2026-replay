"""The fine structure: (1) how steady each line is from cycle to cycle, (2) how the noise pulses inside a cycle, (3) revs and level around every gear change, (4) lines that follow the road speed instead of the revs (gear and motor whine).
Run: uv run --with numpy --with scipy --with pillow python data/scripts/audio/fine.py"""
import sys, json, glob, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import track_rpm as T, align as A, orders as O
from scipy.signal import butter, sosfiltfilt
R = T.R; np.set_printoptions(linewidth=220, precision=2, suppress=True)
C = A.cars(); seg = json.loads((R/'research/audio/track/align.json').read_text()); x = T.load('race_onboards').mean(1)
zz = [np.load(f) for f in sorted(glob.glob(str(R/'research/audio/track/race_onboards_*.npz')), key=lambda f: int(f.split('_')[-1][:-4]))]; tt = np.concatenate([z['t'] for z in zz]); rr = np.concatenate([z['rpm'] for z in zz]); cc = np.concatenate([z['conf'] for z in zz]); o = np.argsort(tt); tt, rr, cc = tt[o], rr[o], cc[o]; sr, dj = O.smooth_rpm(tt, rr, cc)
# 1 + 2: cycles of steady stretches, each stretch phase-locked to itself by its own slow drift
coh = {}; env = []; K = np.arange(1, 97)
for s in seg:
    y, ct = O.cycles(x, 0, tt, sr, s['a']+.2, s['b']-.2); Y = y.reshape(-1, O.NS); i = np.searchsorted(tt, ct[:len(Y)]).clip(0, len(tt)-1); good = (cc[i] > .4) & (dj[i] > .06); th = np.interp(ct[:len(Y)]+s['offset'], C[s['car']]['t'], C[s['car']]['throttle'])
    a = 0
    while a+24 <= len(Y):
        if not good[a:a+24].all() or th[a:a+24].min() < 95: a += 6; continue
        F = np.fft.rfft(Y[a:a+24], axis=1)[:, 1:97]                                  # 24 cycles, about a quarter of a second
        ref = F.mean(0); sh = np.zeros(24)
        for _ in range(12):
            g = np.linspace(-.12, .12, 61); E = np.exp(2j*np.pi*np.outer(g, K[:40])); sc = np.real(np.einsum('ck,gk,k->cg', F[:, :40], E, ref[:40].conj()/np.abs(ref[:40]))); sh = g[sc.argmax(1)]; sh = np.convolve(np.pad(sh, 2, 'edge'), np.ones(5)/5, 'valid'); G = F*np.exp(2j*np.pi*np.outer(sh, K)); ref = G.mean(0)
        c = np.abs(G.mean(0))**2/(np.abs(G)**2).mean(0); coh.setdefault(s['car'], []).append(c)
        f = sr[i[a]]/120; hp = np.fft.irfft(np.where(np.arange(24*256+1)/24*f > 2500, np.fft.rfft(Y[a:a+24].ravel()), 0)).reshape(24, -1); e = (hp**2).mean(0); e = np.roll(e, int(round(-np.angle(ref[5])/(2*np.pi*6)*O.NS))); env.append(e/e.mean()); a += 12
allc = np.concatenate([np.array(v) for v in coh.values()]); print('stretches', len(allc)); print('steady share of lines 1-24', allc.mean(0)[:24]); print('lines 25-96 by 8', allc.mean(0)[24:].reshape(-1, 8).mean(1))
E = np.mean(env, 0); E6 = E[:O.NS//6*6].reshape(6, -1).mean(0); print('noise above 2.5 kHz inside one firing interval, 10 steps', np.array([q.mean() for q in np.array_split(E6, 10)])); print('typical depth of the pulse in single stretches', np.median([np.std([q.mean() for q in np.array_split(e, 48)]) for e in env]))
# 3: gear changes, lined up on the jump of the revs
hop = 96; lev = np.sqrt(np.convolve(x**2, np.ones(240)/240, 'same'))[::hop]; up, dn = [], []; ut, dt_ = [], []
cut = np.flatnonzero((np.abs(np.diff(rr)) > 300))+1; last = -9
for k in cut:
    if k-last < 12 or k < 60 or k > len(rr)-60: continue
    last = k; b, a_ = np.median(rr[k-14:k-3]), np.median(rr[k+5:k+16]); 
    if cc[k-14:k-3].min() < .3 or cc[k+5:k+16].min() < .3: continue
    j = int(tt[k]*T.SR/hop); w = lev[j-100:j+150]; 
    if len(w) < 250: continue
    w = 20*np.log10(w/np.median(lev[j-100:j-30])+1e-6); (up if a_ < b else dn).append(w); (ut if a_ < b else dt_).append((b, a_, a_/b))
for n, W, Q in (('up', up, ut), ('down', dn, dt_)):
    if W: q = np.array(Q); print(n, len(W), 'revs before/after', np.median(q, 0), '\n  level in dB every 20 ms from -200 to +300 ms', np.median(W, 0)[::10])
# 4: lines that follow road speed: spectrum read at frequency per km/h
from numpy.fft import rfft
acc = {}; W = 8192; w = np.hanning(W); g = np.arange(2, 40, .02)
for s in seg:
    c = C[s['car']]
    for t in np.arange(s['a']+.2, s['b']-.4, .05):
        v = np.interp(t+s['offset'], c['t'], c['speed']); 
        if v < 90: continue
        S = 20*np.log10(np.abs(rfft(x[int(t*T.SR):int(t*T.SR)+W]*w))+1e-6); f = np.arange(len(S))*T.SR/W; S = S-np.convolve(np.pad(S, 40, 'edge'), np.ones(81)/81, 'valid'); acc.setdefault(s['car'], []).append((v, np.interp(g*v, f, S)))
for car, Q in acc.items():
    v = np.array([q[0] for q in Q]); M = np.array([q[1] for q in Q]); lo, hi = v < np.median(v), v >= np.median(v); m = np.minimum(M[lo].mean(0), M[hi].mean(0)); j = np.argsort(-m)[:200]; pk = []
    for q in j:
        if all(abs(g[q]-p) > .4 for p, _ in pk): pk.append((g[q], m[q]))
        if len(pk) == 5: break
    print('car', car, len(v), 'speed range', np.percentile(v, [5, 95]).astype(int), 'Hz per km/h and dB:', [f'{a:.2f} (+{b:.1f})' for a, b in pk])
