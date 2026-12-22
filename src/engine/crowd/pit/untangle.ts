/**
 * Nobody walks through anybody: every longer walk of a crew is compared with where all the others are at the same moment. Where two would touch, one of them
 * swings a little to the side or leaves a little later. Works on the plan, once, before the race is shown, so scrubbing stays exact.
 */
import type { Actor, Crew, Pass, Stay } from './choreography';

/** Distance between two people's middles at which their shoulders just clear, and from a person to a carried wheel. */
const BODY = .60, WHEEL = .62, CHAIR = .46, REACH = .42, STEP = .12, FINE = .03;
const ramp = (u: number) => { const k = u < 0 ? 0 : u > 1 ? 1 : u; return k * k * (3 - 2 * k); };
interface Leg { who: number; k: number }

/** Same path as poseActor, without the poses: x, z, and the place of a carried wheel (NaN without one). Starts looking at stay k, returns the stay found. */
function at(a: Actor, t: number, k: number, out: Float64Array, o: number): number {
  const s = a.stays; while (k + 1 < s.length && s[k + 1].t0 <= t) k++; const A = s[k], B = s[k + 1]; let x = A.x, z = A.z, way = NaN;
  if (!B || t <= A.t1) { if (A.clip === 'grab' && (A.carry || A.tied)) way = A.yaw; }
  else {
    const u = Math.min(1, (t - A.t1) / (B.t0 - A.t1)), e = u + (ramp(u) - u) * .6, dx = B.x - A.x, dz = B.z - A.z, d = Math.sqrt(dx * dx + dz * dz), w = B.bow && d >= .3 ? (B.bow * Math.sin(Math.PI * e)) / d : 0;
    x += dx * e + dz * w; z += dz * e - dx * w; if (B.carry) way = d > 1.3 ? Math.atan2(dx, dz) : B.yaw;
  }
  out[o] = x; out[o + 1] = z; if (way === way) { out[o + 2] = x + Math.sin(way) * REACH; out[o + 3] = z + Math.cos(way) * REACH; } else out[o + 2] = out[o + 3] = NaN; return k;
}

export function untangle(crew: Crew, cars: Pass[]) {
  const n = crew.actors.length, b = crew.box, sn = Math.sin(b.yaw), cs = Math.cos(b.yaw), one = new Float64Array(4), chairs = crew.actors.filter((a) => a.chair);
  for (const [w0, w1] of crew.busy) {
    const N = Math.ceil((w1 - w0) / STEP) + 1, W = n * 4, P = new Float64Array(N * W), base = crew.actors.map((a) => { let k = 0; while (k + 1 < a.stays.length && a.stays[k + 1].t0 <= w0) k++; return k; });
    const fill = (i: number, q0 = 0, q1 = N - 1) => { let k = base[i]; for (let q = Math.max(0, q0); q <= Math.min(N - 1, q1); q++) k = at(crew.actors[i], w0 + q * STEP, k, P, q * W + i * 4); }; for (let i = 0; i < n; i++) fill(i);
    const ways = cars.filter((c) => c.way[0][0] < w1 && c.way[c.way.length - 1][0] > w0).map((c) => new Map(c.way.map(([t, f, l]) => [Math.round((t - w0) / STEP), [f, l]] as const)));
    /** How much person i, as planned now, touches others between two moments; stops counting above `limit`. */
    const cost = (i: number, from: number, q0: number, q1: number, limit: number) => {
      let sum = 0, k = from; const a = crew.actors[i];
      for (let q = Math.max(0, q0); q <= Math.min(N - 1, q1) && sum < limit; q++) {
        k = at(a, w0 + q * STEP, k, one, 0); const x = one[0], z = one[1], hx = one[2], hz = one[3], held = hx === hx;
        for (let j = 0, o = q * W; j < n; j++, o += 4) {
          const dx = P[o] - x, dz = P[o + 1] - z, d2 = dx * dx + dz * dz; if (d2 > 1.1 || j === i) continue; if (d2 < BODY * BODY) sum += (1 - Math.sqrt(d2) / BODY) ** 2 + .02;
          if (held) { const u = P[o] - hx, v = P[o + 1] - hz, e = u * u + v * v; if (e < WHEEL * WHEEL) sum += .7 * (1 - Math.sqrt(e) / WHEEL) ** 2; }
          const u = P[o + 2] - x, v = P[o + 3] - z, e = u * u + v * v; if (e < WHEEL * WHEEL) sum += .7 * (1 - Math.sqrt(e) / WHEEL) ** 2;
        }
        const l = (x - b.x) * cs - (z - b.z) * sn; if (l > 7) for (const c of chairs) if (c !== a) { const u = c.chair!.x - x, v = c.chair!.z - z, e = u * u + v * v; if (e < CHAIR * CHAIR) sum += .5 * (1 - Math.sqrt(e) / CHAIR) ** 2; }
        if (ways.length && l < 5) { const f = (x - b.x) * sn + (z - b.z) * cs; for (const w of ways) { const c = w.get(q); if (c && Math.abs(c[0] - f) < 3.3 && Math.abs(c[1] - l) < 1.35) sum += 2 * (1.35 - Math.abs(c[1] - l)); } }
      }
      return sum;
    };
    const legs: Leg[] = []; crew.actors.forEach((a, who) => { for (let k = 1; k < a.stays.length; k++) { const A = a.stays[k - 1], B = a.stays[k]; if (B.t0 > w0 && A.t1 < w1 && (A.x - B.x) ** 2 + (A.z - B.z) ** 2 > 1) legs.push({ who, k }); } });
    legs.sort((p, q) => crew.actors[p.who].stays[p.k].t0 - crew.actors[q.who].stays[q.k].t0);
    for (let round = 0; round < 3; round++) {
      let changed = false;
      for (const { who, k } of legs) {
        const s = crew.actors[who].stays, A = s[k - 1], B = s[k], q0 = Math.floor((A.t1 - w0) / STEP) - 1, q1 = Math.ceil((B.t0 - w0) / STEP) + 1, from = Math.max(0, k - 2), now = cost(who, from, q0, q1, Infinity); if (now < FINE) continue;
        const most = Math.min(1.5, Math.sqrt((A.x - B.x) ** 2 + (A.z - B.z) ** 2) * .3), bow0 = B.bow ?? 0, C: Stay | undefined = s[k + 1], home = !!B.habit && !B.lane && B.t1 > 1e8, sit = !!C?.habit && C.t1 > 1e8 && (C.x - B.x) ** 2 + (C.z - B.z) ** 2 < .25;
        const free = !!B.ends || (!A.tied && !B.tied && !B.carry), shift = (d: number) => { A.t1 += d; B.t0 += d; if (B.ends) B.ends.end += d; if (sit) { B.t1 += d; C!.t0 += d; } };
        let best = now + .02 * Math.abs(bow0), bow = bow0, late = 0;
        for (const d of free ? (home || sit ? [0, .4, .8, 1.3, 1.9] : [0, -.4, .4, -.8, .8, -1.4]) : [0]) {
          if (best < 2 * FINE) break; if (A.t1 + d < A.t0 + .1 || (!home && !sit && B.t0 + d > B.t1 - .4)) continue; shift(d);
          for (const u of [0, .25, -.25, .5, -.5, .75, -.75, 1, -1]) { B.bow = u * most; const extra = .02 * Math.abs(B.bow) + .015 * Math.abs(d), c = cost(who, from, q0 + Math.floor(Math.min(0, d) / STEP), q1 + Math.ceil(Math.max(0, d) / STEP), best - extra) + extra; if (c < best - 1e-6) { best = c; bow = B.bow; late = d; } }
          shift(-d);
        }
        B.bow = bow || undefined; if (late) shift(late); if (bow !== bow0 || late) { changed = true; fill(who, q0 - 16, q1 + 32); }
      }
      if (!changed) break;
    }
  }
}
