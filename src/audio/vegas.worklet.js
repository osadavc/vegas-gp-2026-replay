/* The race as sound, on the audio thread. It holds the whole race data and runs on the audio clock, so a slow picture never makes the sound stutter.
   Every car: one engine cycle (two turns of the crank) from measured tables, noise, the rush of air and tyres, written into its own line of air.
   Every ear reads those lines at the distance the sound had to travel: the falling pitch of a passing car, its delay and the ground reflection come out by themselves. */
const OUT = 0.2, C = 343, N = 2048, RING = 1 << 17, MASK = RING - 1, HEAD = 0.0875, TAU = Math.PI * 2, REF = 12;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
let seed = 22222; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const gauss = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(TAU * rnd());

class Vegas extends AudioWorkletProcessor {
  constructor() {
    super(); this.d = null; this.t = 0; this.rate = 1; this.playing = false; this.level = 0; this.jump = null; this.ears = []; this.pos = 0; this.agc = 1; this.power = 0.02; this.used = 0; this.count = 0;
    this.verb = [2311, 2903, 3697, 4337, 5101, 6007].map((n) => ({ b: new Float32Array(n), i: 0, lp: 0 }));
    this.port.onmessage = (e) => this.take(e.data);
  }
  take(m) {
    if (m.kind === 'race') {
      this.d = m; this.cars = m.X.map((_, i) => ({ i, phase: rnd() * N, rpm: 0, inc: 0, load: 0, cut: 0, blip: 0, gi: 0, gear: 0, amp: 0, rush: 0, scrape: 0, on: false, clear: 0, exh: new Float32Array(RING), air: new Float32Array(RING), g: [0, 0, 0], h: [0, 0, 0], n1: (rnd() * RING) | 0, n2: (rnd() * RING) | 0, x: 0, y: 0, z: 0, x0: 0, y0: 0, z0: 0, yaw: 0, v: 0, whine: [0, 0, 0], ei: 0 }));
    } else if (m.kind === 'inside') { this.insides ??= new Map(); this.insides.delete(m.car); this.insides.set(m.car, m); if (this.insides.size > 3) this.insides.delete(this.insides.keys().next().value); }                                   // tables of the car whose driver we sit with
    else if (m.kind === 'clock') {
      this.playing = m.playing; this.rate = m.rate; const now = m.t + (m.playing ? Math.max(0, currentTime - m.at) * m.rate : 0), err = now - this.t;
      if (m.jump || Math.abs(err) > 1.5 * Math.max(1, m.rate)) { this.jump = now; this.jumps = (this.jumps ?? 0) + 1; } else { const most = 0.012 * Math.max(0.5, m.rate); this.t += clamp(err * 0.08, -most, most); }     // a hiccup of the picture is caught up unheard
    } else if (m.kind === 'ear') {
      let e = this.ears.find((q) => q.id === m.ear.id && !q.leaving);
      if (!e) { for (const q of this.ears) q.leaving = true; e = { gain: 0, leaving: false, cars: [], fade: m.ear.fade ?? 0.03, ...m.ear, sx: m.ear.x, sy: m.ear.y, sz: m.ear.z, sfx: m.ear.fx, sfz: m.ear.fz, wL: 0, wR: 0 }; this.ears.push(e); for (const q of this.ears) if (q.leaving) q.fade = e.fade; if (this.ears.length > 3) this.ears.shift(); } else Object.assign(e, m.ear);
    } else if (m.kind === 'solo') this.solo = m.car;                                    // tests: one car only
  }
  static cubic(a, i, u) { const n = a.length - 1, p1 = a[i], e0 = (i > 0 ? a[i - 1] : p1) - p1, e2 = a[Math.min(n, i + 1)] - p1, e3 = a[Math.min(n, i + 2)] - p1, m1 = (e2 - e0) * 0.5, m2 = e3 * 0.5; return p1 + u * (m1 + u * (3 * e2 - 2 * m1 - m2 + u * (m1 + m2 - 2 * e2))); }
  /** Where a car is and what its engine does at race time t. */
  read(c, t, first) {
    const d = this.d, f = clamp((t - d.tStart) * d.hz, 0, d.count - 1.001), i = f | 0, u = f - i, k = c.i;
    c.x0 = c.x; c.y0 = c.y; c.z0 = c.z; c.x = Vegas.cubic(d.X[k], i, u); c.y = Vegas.cubic(d.Y[k], i, u); c.z = Vegas.cubic(d.Z[k], i, u);
    let a = d.YAW[k][i] * d.yawScale, b = d.YAW[k][Math.min(d.count - 1, i + 1)] * d.yawScale; b -= TAU * Math.round((b - a) / TAU); c.yaw = a + (b - a) * u;
    const g = clamp((t - d.tStart) * d.speedHz, 0, d.SPEED[k].length - 1.001), j = g | 0; c.v = (d.SPEED[k][j] + (d.SPEED[k][j + 1] - d.SPEED[k][j]) * (g - j)) * d.speedScale;
    const T = d.changeT[k], G = d.changeG[k];
    if (first) { let lo = 0, hi = T.length; while (lo < hi) { const m = (lo + hi) >> 1; if (T[m] <= t) lo = m + 1; else hi = m; } c.gi = lo; c.gear = lo ? G[lo - 1] : 1; c.ei = 0; }
    let shift = 0; while (c.gi < T.length && T[c.gi] <= t) { shift = Math.sign(G[c.gi] - c.gear); c.gear = G[c.gi++]; }
    const e = clamp((t - d.driveStart) * d.driveHz, 0, d.wheel[k].length - 1.001), q = e | 0, w = e - q, W = d.wheel[k];
    c.want = (W[q] + (W[q + 1] - W[q]) * w) * 0.01 * d.ratio[k][c.gear]; c.pedal = (d.throttle[k][q] + (d.throttle[k][q + 1] - d.throttle[k][q]) * w) * 0.01; c.brake = d.brake[k][q] * 0.01;
    if (first) { c.rpm = c.want; c.load = c.pedal; c.x0 = c.x; c.y0 = c.y; c.z0 = c.z; }
    return shift;
  }
  /** One block of one engine into its line of air. */
  play(c, n, first) {
    const d = this.d, sr = sampleRate, shift = first ? (this.read(c, this.t, true), 0) : this.read(c, this.t, false), blk = n / sr;
    if (shift > 0) { c.cut = 1; c.fast = 0.09; } else if (shift < 0) { c.blip = 1; c.fast = 0.16; }
    // Revs: a change is over in a few hundredths of a second (measured), otherwise the engine follows the road.
    c.fast = Math.max(0, (c.fast || 0) - blk); const tau = c.fast > 0 ? (shift < 0 || c.blip > 0.1 ? 0.022 : 0.011) : 0.02; c.rpm += (c.want - c.rpm) * (1 - Math.exp(-blk / tau));
    c.load += (c.pedal - c.load) * (1 - Math.exp(-blk / 0.045)); c.cut *= Math.exp(-blk / 0.075); c.blip *= Math.exp(-blk / 0.12);
    const rpm = Math.max(0, c.rpm), node = d.nodes; let k = 0; while (k < node.length - 2 && rpm > node[k + 1]) k++; const u = clamp((rpm - node[k]) / (node[k + 1] - node[k]), 0, 1);
    for (let q = 0; q < 3; q++) { const w = q === 0 ? 3 : q === 1 ? 5 : 9, a = Math.exp(-TAU * w * blk), s = Math.sqrt(1 - a * a); c.h[q] = c.g[q]; c.g[q] = c.g[q] * a + gauss() * s; }     // lines waver from cycle to cycle, as measured
    const run = clamp((rpm - 900) / 2500, 0, 1), amp = run * Math.pow(rpm / 11500, 1.2) * (0.62 + 0.38 * c.load) * (1 - 0.1 * c.cut) * (1 + 0.08 * c.blip), a0 = first ? amp : c.amp, inc1 = (rpm / 120 / sr) * N * (1 + 0.0012 * c.g[0]), inc0 = first ? inc1 : c.inc;
    const s = Math.min(1.25, c.v / 300), rush = s * s * Math.sqrt(s) * d.rushGain, r0 = first ? rush : c.rush;
    // Plank and skid block on the road, tyres sliding: moments from the race data.
    let scrape = 0; const E = d.effects[c.i]; while (c.ei < E.length && E[c.ei + 1] < this.t) c.ei += 3; if (c.ei < E.length && E[c.ei] <= this.t) scrape = E[c.ei + 2]; const sc0 = c.scrape; c.scrape += (scrape - c.scrape) * 0.12;
    const T = d.tables[d.team[c.i]], S = 4 * N, off0 = k * S, on0 = off0 + node.length * S, st = S, l = c.load, w00 = (1 - u) * (1 - l), w10 = u * (1 - l), w01 = (1 - u) * l, w11 = u * l, X = c.exh, A = c.air, NE = d.noise.exhaust, NR = d.noise.rush, NS = d.noise.scrape, p0 = this.pos, live = !this.ears.length || c.on; let ph = c.phase;
    if (live) {
      const [g0, g1, g2] = c.g, [h0, h1, h2] = c.h, nl = NE.length - 1;
      for (let i = 0; i < n; i++) {
        const f = i / n, a = a0 + (amp - a0) * f, x = ph | 0, y = ph - x, x1 = (x + 1) & (N - 1), G0 = h0 + (g0 - h0) * f, G1 = h1 + (g1 - h1) * f, G2 = h2 + (g2 - h2) * f; let v = 0;
        for (let q = 0; q < 4; q++) { const o = q * N, m = q === 0 ? 1 : q === 1 ? G0 : q === 2 ? G1 : G2; const at = (b, wt) => { const z = T[b + o + x]; return wt * (z + (T[b + o + x1] - z) * y); }; v += m * (at(off0, w00) + at(off0 + st, w10) + at(on0, w01) + at(on0 + st, w11)); }
        const z = (p0 + i) & MASK; X[z] = a * (v + NE[(c.n1 + p0 + i) & nl]); A[z] = (r0 + (rush - r0) * f) * NR[(c.n2 + p0 + i) & nl] + (sc0 + (c.scrape - sc0) * f) * NS[(c.n1 + p0 + i) & nl];
        ph += inc0 + (inc1 - inc0) * f; if (ph >= N) ph -= N;
      }
    } else { ph = (ph + inc1 * n) % N; for (let i = 0; i < n; i++) { const z = (p0 + i) & MASK; X[z] = 0; A[z] = 0; } }
    c.phase = ph; c.amp = amp; c.inc = inc1; c.rush = rush;
  }
  /** What one ear hears of one car. */
  hear(e, c, n, L, R, W, g0, g1, first) {
    let q = e.cars[c.i]; const fresh = !q || first; q ??= e.cars[c.i] = { d: 0, gx: 0, ga: 0, gd: 0, it: 0, aL: 1, aR: 1, lp: 0, lp2: 0, zL: 0, zR: 0, yL: 0, yR: 0, b: 0, line: new Float32Array(128), li: 0 };
    const dx = c.x - e.sx, dy = c.y + 0.5 - e.sy, dz = c.z - e.sz, r = Math.max(1.5, Math.hypot(dx, dy, dz)), sr = sampleRate;
    if (r > 1000) { q.d = 0; return; }
    const front = -(Math.sin(c.yaw) * dx + Math.cos(c.yaw) * dz) / r, near = REF / Math.max(3.2, r), hush = e.others ?? 1;
    // Exhaust points backwards; the rush of air and front tyres goes forwards and sideways.
    const gx = near * (0.86 - 0.3 * front) * hush, ga = near * Math.min(1, 26 / (r + 8)) * 1.25 * (0.9 + 0.14 * front) * hush * (e.inside ? 0.5 : 1), D1 = Math.min(RING - 700, (r / C) * sr + 4), D0 = fresh || !q.d || Math.abs(D1 - q.d) > n * 1.5 ? D1 : q.d;
    const h = Math.max(0.3, Math.abs(e.high ?? 1.6)), flat = Math.hypot(dx, dz), G1 = ((Math.hypot(flat, h + 0.5) - Math.hypot(flat, h - 0.5)) / C) * sr, gG = r > 4 ? 0.45 : 0.2;
    const rx = -e.sfz, rz = e.sfx, side = clamp((dx * rx + dz * rz) / r, -1, 1), ahead = (dx * e.sfx + dz * e.sfz) / r;          // right of the head, ahead of the head
    const ang = Math.asin(side), itd = (HEAD / C) * (ang + side) * sr * 0.5, thR = Math.acos(side), thL = Math.PI - thR, al = (t) => 1.05 + 0.95 * Math.cos((t / 2.618) * Math.PI), aR = al(thR), aL = al(thL);
    const fc = clamp(1.1e6 / (r + 45), 700, 19000) * (ahead < 0 ? 1 + 0.35 * ahead : 1), k = 1 - Math.exp((-TAU * fc) / sr), beta = (2 * C) / HEAD, kk = 2 * sr, b0 = (kk) / (kk + beta), b1 = beta / (kk + beta), pa = (kk - beta) / (kk + beta);
    const X = c.exh, A = c.air, p0 = this.pos, f0x = fresh ? gx : q.gx, f0a = fresh ? ga : q.ga, i0 = fresh ? itd : q.it, l0 = fresh ? aL : q.aL, r0 = fresh ? aR : q.aR, gd0 = fresh ? G1 : q.gd, wet = 0.05 + 0.13 * Math.min(1, r / 120), ln = q.line; let { lp, lp2, zL, zR, yL, yR, li } = q;
    for (let i = 0; i < n; i++) {
      const f = (i + 1) / n, d = D0 + (D1 - D0) * f, p = p0 + i - d, j = Math.floor(p), y = p - j, a = f0x + (gx - f0x) * f, b = f0a + (ga - f0a) * f;
      const rd = (B) => { const s0 = B[(j - 1) & MASK], s1 = B[j & MASK], s2 = B[(j + 1) & MASK], s3 = B[(j + 2) & MASK]; return s1 + 0.5 * y * (s2 - s0 + y * (2 * s0 - 5 * s1 + 4 * s2 - s3 + y * (3 * (s1 - s2) + s3 - s0))); };
      const p2 = p - (gd0 + (G1 - gd0) * f), j2 = Math.floor(p2), y2 = p2 - j2, x0 = X[j2 & MASK], a0 = A[j2 & MASK], xg = x0 + (X[(j2 + 1) & MASK] - x0) * y2, ag = a0 + (A[(j2 + 1) & MASK] - a0) * y2;
      const s = a * (rd(X) + gG * xg) + b * (rd(A) + gG * ag); lp += (s - lp) * k; lp2 += (lp - lp2) * Math.min(1, k * 1.6);
      const g = g0 + (g1 - g0) * f, v = lp2 * g; W[i] += v * wet; ln[li] = v; const it = i0 + (itd - i0) * f, dl = 32 + it, dr = 32 - it, tap = (q_) => { const m = li - q_ + 256, o = Math.floor(m), w = m - o; return ln[o & 127] * (1 - w) + ln[(o + 1) & 127] * w; }, xL = tap(dl), xR = tap(dr); li = (li + 1) & 127;
      const AL = l0 + (aL - l0) * f, AR = r0 + (aR - r0) * f; yL = (AL * b0 + b1) * xL + (b1 - AL * b0) * zL + pa * yL; zL = xL; yR = (AR * b0 + b1) * xR + (b1 - AR * b0) * zR + pa * yR; zR = xR; L[i] += yL; R[i] += yR;
    }
    q.d = D1; q.gx = gx; q.ga = ga; q.gd = G1; q.it = itd; q.aL = aL; q.aR = aR; q.lp = lp; q.lp2 = lp2; q.zL = zL; q.zR = zR; q.yL = yL; q.yR = yR; q.li = li;
  }
  /** Sitting in the car: the onboard microphone's own mixture of engine, wind and gears. */
  ride(e, c, n, L, R, W, g0, g1) {
    const I = this.insides?.get(c.i), d = this.d; if (!I) return; const T = I.table, node = d.nodes, sr = sampleRate, rpm = Math.max(0, c.rpm); let k = 0; while (k < node.length - 2 && rpm > node[k + 1]) k++;
    const u = clamp((rpm - node[k]) / (node[k + 1] - node[k]), 0, 1), l = c.load, S = 4 * N, o0 = k * S, o1 = o0 + node.length * S, run = clamp((rpm - 900) / 2500, 0, 1), amp = run * Math.pow(rpm / 11500, 0.7) * (0.84 + 0.16 * l) * (1 - 0.1 * c.cut) * (1 + 0.08 * c.blip), a0 = e.amp ?? amp; e.amp = amp;
    const v = c.v, wind = clamp((v - 60) / 280, 0, 1), quiet = clamp(v / 60, 0, 1) * 0.8 + 0.2 * run, w0 = e.wind ?? wind; e.wind = wind; const lo = d.noise.windLow, hi = d.noise.windHigh, m = lo.length - 1, p0 = this.pos; let ph = c.rid ?? 0; const inc = c.inc, muff = e.muffle, km = 1 - Math.exp((-TAU * (muff ? 4200 : 17000)) / sr), hz = I.whine, sc = c.scrape;
    for (let i = 0; i < n; i++) {
      const f = i / n, x = ph | 0, y = ph - x, x1 = (x + 1) & (N - 1), a = a0 + (amp - a0) * f; let s = 0, s2 = 0;
      for (let q = 0; q < 4; q++) { const o = q * N, z = q === 0 ? 1 : c.h[q - 1] + (c.g[q - 1] - c.h[q - 1]) * f, t = (b) => { const z0 = T[b + o + x]; return z0 + (T[b + o + x1] - z0) * y; }, r = z * ((1 - l) * ((1 - u) * t(o0) + u * t(o0 + S)) + l * ((1 - u) * t(o1) + u * t(o1 + S))); s += r; if (q === 2 || q === 3) s2 += r; }
      const w = w0 + (wind - w0) * f, i1 = (p0 + i + 911) & m, i2 = (p0 + i + 60013) & m, nL = lo[i1] * (1 - w) + hi[i1] * w, nR = lo[i2] * (1 - w) + hi[i2] * w; let wh = 0;
      for (let q = 0; q < 3; q++) { c.whine[q] += (hz[q][0] * v) / sr; if (c.whine[q] > 1) c.whine[q] -= 1; wh += Math.sin(TAU * c.whine[q]) * hz[q][1]; }
      const g = (g0 + (g1 - g0) * f) * 0.62, scr = sc * d.noise.scrape[i1] * 0.5, l1 = a * (s + 0.75 * s2) + quiet * nL + wh * wind * 1.4 + scr, r1 = a * (s - 0.75 * s2) + quiet * nR + wh * wind * 1.4 + scr;
      e.wL += (l1 - e.wL) * km; e.wR += (r1 - e.wR) * km; L[i] += e.wL * g * (muff ? 1.25 : 1); R[i] += e.wR * g * (muff ? 1.25 : 1); W[i] += (l1 + r1) * g * 0.02; ph += inc; if (ph >= N) ph -= N;
    }
    c.rid = ph;
  }
  process(_, outputs) {
    const L = outputs[0][0], R = outputs[0][1], n = L.length, d = this.d; if (!d || !R) return true; const W = (this.w ??= new Float32Array(n)); W.fill(0);
    let first = !!this.started === false; this.started = true;
    // A jump in time: out within two blocks, jump in silence, in again.
    if (this.jump !== null && this.level < 0.02) { this.t = this.jump; this.jump = null; first = true; for (const c of this.cars) { c.exh.fill(0); c.air.fill(0); } for (const e of this.ears) e.cars.length = 0; }
    const wanted = this.playing && this.jump === null ? (this.rate > 4 ? 0 : this.rate > 2 ? 0.5 : 1) : 0, was = this.level; this.level += (wanted - this.level) * (wanted < was ? 0.3 : 0.05); if (wanted === 0 && this.level < 0.004) this.level = 0;
    if (this.playing && this.jump === null) this.t += (this.rate * n) / sampleRate;
    if (this.level > 0 || was > 0) {
      // Ears move smoothly; one that is fixed to a car rides with it exactly, or its pitch would tremble.
      for (const e of this.ears) { const goal = e.leaving ? 0 : 1, step = n / sampleRate / e.fade; e.g0 = e.gain; e.gain = clamp(e.gain + Math.sign(goal - e.gain) * step, 0, 1); }
      this.ears = this.ears.filter((e) => !(e.leaving && e.gain === 0 && e.g0 === 0));
      for (const c of this.cars) {
        let r = 1e9; for (const e of this.ears) r = Math.min(r, Math.hypot(c.x - e.sx, c.z - e.sz)); const on = (r < 950 || first) && (this.solo === undefined || this.solo === c.i); c.on = on; this.play(c, n, first);
      }
      for (const e of this.ears) {
        const s = 1 - Math.exp(-n / sampleRate / 0.05), c = e.car >= 0 ? this.cars[e.car] : null;
        if (c) { e.ox = (e.ox ?? e.x) + (e.x - (e.ox ?? e.x)) * s; e.oy = (e.oy ?? e.y) + (e.y - (e.oy ?? e.y)) * s; e.oz = (e.oz ?? e.z) + (e.z - (e.oz ?? e.z)) * s; e.sx = c.x + e.ox; e.sy = c.y + e.oy; e.sz = c.z + e.oz; } else { e.sx += (e.x - e.sx) * s; e.sy += (e.y - e.sy) * s; e.sz += (e.z - e.sz) * s; }
        e.sfx += (e.fx - e.sfx) * s; e.sfz += (e.fz - e.sfz) * s; const q = Math.hypot(e.sfx, e.sfz) || 1; e.sfx /= q; e.sfz /= q;
        const g0 = Math.sin((e.g0 * Math.PI) / 2), g1 = Math.sin((e.gain * Math.PI) / 2);
        for (const k of this.cars) { if (this.solo !== undefined && this.solo !== k.i) continue; if (e.inside && e.car === k.i) this.ride(e, k, n, L, R, W, g0, g1); else if (k.on) this.hear(e, k, n, L, R, W, g0, g1, first); }
      }
    }
    this.pos = (this.pos + n) & 0x3fffffff;
    // Walls, stands and hotels throw a little back.
    const V = this.verb; for (let i = 0; i < n; i++) { let sum = 0; for (const v of V) sum += v.b[v.i]; sum *= 0.333; let l = 0, r = 0; for (let q = 0; q < 6; q++) { const v = V[q], o = v.b[v.i]; v.lp += (o - sum - v.lp) * 0.34; v.b[v.i] = W[i] + v.lp * 0.8; if (++v.i === v.b.length) v.i = 0; if (q & 1) l += o; else r += o; } L[i] += l * 0.5; R[i] += r * 0.5; }
    // The hand on the fader: half of the level differences are evened out, slowly, as a broadcast mixer does.
    let p = 0; for (let i = 0; i < n; i++) p += L[i] * L[i] + R[i] * R[i]; p /= 2 * n; this.power += (p - this.power) * (p > this.power ? 0.012 : 0.0025); const g = this.even === false ? 1 : clamp(Math.pow(0.08 / (this.power + 0.0002), 0.36), 0.3, 6), h0 = this.agc; this.agc = g; for (let i = 0; i < n; i++) { const f = i / n, m = OUT * (h0 + (g - h0) * f) * (was + (this.level - was) * f); L[i] *= m; R[i] *= m; }
    if (++this.count % 48 === 0) { let peak = 0; for (let i = 0; i < n; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i])); this.port.postMessage({ t: this.t, level: Math.sqrt(p), peak, ears: this.ears.length, agc: g, jumps: this.jumps ?? 0 }); }
    return true;
  }
}
registerProcessor('vegas-sound', Vegas);
