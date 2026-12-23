"""What every engine does, 50 times a second: the feed gives revs, gear, speed and pedals only about four times a second, so between two samples the revs follow road speed times gear ratio, and a gear change is a step.
Run: uv run --with numpy python data/scripts/audio/drive.py [--check]     writes public/audio/drive.bin + drive.json
Output at 10 Hz: equivalent road speed (u16), throttle (u8), brake (u8); gear changes in JSON. --check compares with the revs heard in the real onboards."""
import sys, json, glob, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import align as A
R = A.R; FS = 50; T_A, T_B = -15.0, 5400.0; g = np.arange(T_A, T_B, 1/FS); EV_LAG, V_LAG = .07, 0.  # median shift lag against the aligned onboards
def ratios(q):
    """rpm per km/h in every gear: median over steady samples."""
    r, v, n = q['rpm'], q['speed'], q['n_gear']; out = {}
    for k in range(1, 9):
        m = (n == k) & (v > (60 if k < 3 else 90)) & (r > 5000); m[1:] &= n[1:] == n[:-1]; m[:-1] &= n[1:] == n[:-1]
        if m.sum() > 30: out[k] = float(np.median(r[m]/v[m]))
    return out
def build(c, lag=0.0):
    q = c['raw']; t = q['raw_t']+lag; o = np.r_[True, np.diff(t) > .01] & (q['n_gear'] <= 8) & (q['rpm'] < 14500);   # the feed has a few impossible readings (gear 11)
    t = t[o]; r, v, n, th, br = (q[k][o] for k in ('rpm', 'speed', 'n_gear', 'throttle', 'brake')); K = ratios(q)
    # The gear feed sometimes holds the old gear through several downshifts
    # (e.g. #3, t=25.75 to 26.07). Accept a non-adjacent ratio only if the
    # reported gear is well off, the match is close and the car is braking.
    ks = sorted(K); M = np.abs(r[:, None]/np.maximum(v[:, None]*np.array([K[k] for k in ks]), 1)-1); gr = np.array(ks)[M.argmin(1)]
    close = (M.min(1) < .035) & (np.abs(gr-n) <= 1)
    stale = (br > 50) & (v > 100) & (gr < n-1) & (M.min(1) < .078)
    n = np.where((close | stale) & (v > 60) & (n > 0), gr, n).astype(int)
    for j in range(1, len(n)-1):                                                 # a single sample that disagrees with both neighbours is noise
        if n[j-1] == n[j+1] != n[j]: n[j] = n[j-1]
    vs = np.interp(g+V_LAG, t, v); rpm = np.interp(g, t, r); gear = np.zeros(len(g), int); ev = []
    i = np.searchsorted(t, g, side='right').clip(1, len(t)-1)-1; gear[:] = n[i]
    for a in np.flatnonzero((n[1:] != n[:-1]) & (n[1:] > 0) & (n[:-1] > 0) & (np.diff(t) < 1.2)):
        g0, g1 = int(n[a]), int(n[a+1]); m = abs(g1-g0); step = 1 if g1 > g0 else -1
        if g0 not in K or g1 not in K: continue
        for j in range(m):                                                       # several changes between two samples: spread them
            u = (j+.5)/m; tc = t[a]+(t[a+1]-t[a])*u
            if m == 1:                                                           # one change: the sample whose revs do not yet fit its own gear tells which side it is nearer
                e0, e1 = r[a]/(v[a]*K[g0]+1), r[a+1]/(v[a+1]*K[g1]+1); 
                if abs(e1-1) > .05 and abs(e0-1) < .04: tc = t[a+1]-.02
                elif abs(e0-1) > .05 and abs(e1-1) < .04: tc = t[a]+.02
            ev.append((tc, g0+j*step, g0+(j+1)*step))
    ev = sorted((a-EV_LAG, b, c_) for a, b, c_ in ev)
    # up and back down within 0.4 s is noise in the feed, not a driver: the pair goes, and so does the odd gear between
    k = 0
    while k < len(ev)-1:
        if ev[k][1] == ev[k+1][2] and ev[k][2] == ev[k+1][1] and ev[k+1][0]-ev[k][0] < .4: n[(t >= ev[k][0]-.3) & (t <= ev[k+1][0]+.3) & (n == ev[k][2])] = ev[k][1]; del ev[k:k+2]; k = max(k-1, 0)
        else: k += 1
    # Move late shifts to the nearest plausible speed in the same manoeuvre.
    # Otherwise a group of missing samples can give an 8-7-6-5-4 stutter
    # after the car has already slowed to third-gear speed.
    if ev:
        times, before, after = map(np.array, zip(*ev))
        step = np.where(after > before, 1, -1)
        ratio = np.array([K[a] for a in before])
        target = np.where(step > 0, 12500., 9200.)
        predicted = np.interp(times, g, vs) * ratio
        late = ((predicted-target)*step > 0) & (times > T_A) & (times < T_B)
        for j in np.flatnonzero(late):
            tc = times[j]
            start = max(tc-.85, times[j-1]+.14 if j else T_A)
            i0, i1 = np.searchsorted(g, [start, tc])
            if i1 <= i0: continue
            m = (vs[i0:i1]*ratio[j]-target[j])*step[j]
            if m.min() <= 0: times[j] = g[i0+np.flatnonzero(m <= 0)[-1]]
        for j in range(1, len(times)):
            times[j] = max(times[j], times[j-1]+.105)
        ev = list(zip(times, before, after))
        gear = np.r_[before[0], after][np.searchsorted(np.round(times, 2), np.round(g, 2), side='right')]
    # locked: revs = speed x ratio x the slowly varying slip measured at the samples
    kk = np.array([K.get(int(x), 0) for x in range(10)]); e = np.where((kk[n.astype(int)] > 0) & (v > 40), r/np.maximum(v*kk[n.astype(int)], 1), np.nan); ok = np.isfinite(e) & (np.abs(e-1) < .06); slip = np.interp(g, t[ok], e[ok]) if ok.sum() > 10 else np.ones(len(g)); lock = vs*kk[gear]*slip
    near = np.interp(g, t, np.where(ok, 1., 0.)); w = np.clip(near*1.5, 0, 1)*(vs > 55); out = rpm*(1-w)+lock*w
    # Feed RPM can be halfway through a shift. Dividing that by the
    # ratio on either side would put a false dip or spike in road speed.
    # Through each shift bridge with wheel speed, retaining measured slip.
    if ev:
        shifts = np.array([tc for tc, _, _ in ev])
        idx = shifts.searchsorted(g)
        dist = np.minimum(abs(shifts[np.maximum(idx-1, 0)]-g),
                          abs(shifts[np.minimum(idx, len(shifts)-1)]-g))
        mix = np.clip((.26-dist)/.16, 0, 1) * np.clip((vs-55)/30, 0, 1)
        mix *= np.clip((13800-lock)/1050, 0, 1)
        out = out*(1-mix)+lock*mix
    gap = np.interp(g, t, np.r_[np.diff(t), 1.]); out = np.where(gap > 2.5, rpm, out)
    return dict(rpm=np.clip(out, 0, 14000), throttle=np.interp(g, t, np.minimum(th, 100)), brake=np.interp(g, t, br), gear=gear, ev=ev, K=K)
if __name__ == '__main__':
    C = A.cars(); D = {n: build(c) for n, c in C.items()}
    print({n: len(d['ev']) for n, d in D.items()}); print('ratios of car 3', {k: round(v, 1) for k, v in D[3]['K'].items()})
    seg = json.loads((R/'research/audio/track/align.json').read_text()); zz = [np.load(f) for f in sorted(glob.glob(str(R/'research/audio/track/race_onboards_*.npz')), key=lambda f: int(f.split('_')[-1][:-4]))]; tt = np.concatenate([z['t'] for z in zz]); rr = np.concatenate([z['rpm'] for z in zz]); cc = np.concatenate([z['conf'] for z in zz]); E, Er, S = [], [], []
    for s in seg:
        m = (tt > s['a']+.3) & (tt < s['b']-.3) & (cc > .4); ts, h = tt[m], rr[m]; d = D[s['car']]; best = min(((np.mean(np.minimum(np.abs(np.interp(ts+s['offset']+o, g, d['rpm'])-h), 900)), o) for o in np.arange(-.8, .81, .02))); raw = min((np.median(np.abs(np.interp(ts+s['offset']+o, C[s['car']]['t'], C[s['car']]['rpm'])-h)) for o in np.arange(-.8, .81, .02))); E.append(best[0]); Er.append(raw); s['offset2'] = s['offset']+best[1]
        jt = ts[np.flatnonzero(np.abs(np.diff(h)) > 400)]+s['offset2']; et = np.array([e[0] for e in d['ev']]); S += [et[np.abs(et-j).argmin()]-j for j in jt if np.abs(et-j).min() < .5]
    print('revs against the recordings: median error', np.round(np.median(E)), 'rpm, before', np.round(np.median(Er)), '| gear changes compared', len(S), 'median distance', round(float(np.median(np.abs(S))), 3), 's, 90 %', round(float(np.percentile(np.abs(S), 90)), 3)); (R/'research/audio/track/align2.json').write_text(json.dumps(seg))
    S = np.array(S); print('signed: 10 25 50 75 90 %', np.round(np.percentile(S, [10, 25, 50, 75, 90]), 2)); per = []
    for s in seg:                                                                # heard changes against worked-out ones, clip by clip, same direction only
        d = D[s['car']]; m = (tt > s['a']+.3) & (tt < s['b']-.3); ts, h, c_ = tt[m], rr[m], cc[m]; k = np.flatnonzero(np.abs(h[4:]-h[:-4]) > .07*h[4:]); k = k[np.r_[True, np.diff(k) > 12]] if len(k) else k; H = [(ts[q+2]+s['offset2'], np.sign(h[q+4]-h[q])) for q in k if np.median(c_[max(q-12, 0):q+16]) > .4]; Ev = [(e[0], -np.sign(e[2]-e[1])) for e in d['ev'] if s['a']+s['offset2'] < e[0] < s['b']+s['offset2']]
        got = [min((abs(e[0]-j[0]), e[0]-j[0]) for e in Ev if e[1] == j[1])[1] for j in H if any(e[1] == j[1] for e in Ev)]; per.append((s['car'], len(H), len(Ev), np.round(np.median(got), 2) if got else None, np.round(np.median(np.abs(np.array(got)-np.median(got))), 2) if got else None))
    print('car, heard, worked out, typical shift, spread around it:', per)
    # written small: "wheel" = revs / ratio of the gear in use (smooth), plus the list of changes; the player multiplies them again, so a change is a clean step at its own moment
    O = R/'public/audio'; O.mkdir(exist_ok=True); nums = sorted(D); st = FS//10; parts, J = [], {}
    for n in nums:
        d = D[n]; K = np.array([d['K'].get(i, d['K'].get(1, 110.)) for i in range(9)]); K[0] = K[1]; parts.append(np.round(np.clip(d['rpm']/K[d['gear'].clip(0, 8)]*100, 0, 65535)[::st]).astype('<u2'))
        J[n] = dict(ratio=[round(float(v), 2) for v in K], changes=[v for e in d['ev'] for v in (round(e[0], 2), int(e[2]))])
    buf = b''.join(p.tobytes() for p in parts)+b''.join(np.round(D[n][c][::st]).astype('u1').tobytes() for c in ('throttle', 'brake') for n in nums)
    (O/'drive.bin').write_bytes(buf); (O/'drive.json').write_text(json.dumps(dict(hz=10, tStart=T_A, count=len(parts[0]), cars=nums, order=['wheel:u16*0.01', 'throttle:u8', 'brake:u8'], perCar=J), separators=(',', ':'))); print(round(len(buf)/1e6, 1), 'MB +', round((O/'drive.json').stat().st_size/1e6, 2), 'MB')
