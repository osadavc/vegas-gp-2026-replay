/** Measured levels (public/audio/engine.json) -> single engine cycles and noise the audio thread can play. Nothing here is a recording: levels and shares were measured, the waves are built. */
export interface EngineSpec {
  rpm: number[]; inside: { on: number[][]; off: number[][] }; outside: { on: number[][]; off: number[][] }; team: Record<string, number[]>; steady: number[];
  bands: number[]; windSpeed: number[]; wind: number[][]; exhaustNoise: number[]; rush: number[];
}
export const CYCLE = 2048;

/** In-place inverse FFT without scaling. */
function ifft(re: Float32Array, im: Float32Array) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
  for (let len = 2; len <= n; len <<= 1) {
    const h = len >> 1, wr = new Float32Array(h), wi = new Float32Array(h);
    for (let k = 0; k < h; k++) { wr[k] = Math.cos((2 * Math.PI * k) / len); wi[k] = Math.sin((2 * Math.PI * k) / len); }
    for (let i = 0; i < n; i += len) for (let k = 0; k < h; k++) { const a = i + k, b = a + h, x = re[b] * wr[k] - im[b] * wi[k], y = re[b] * wi[k] + im[b] * wr[k]; re[b] = re[a] - x; im[b] = im[a] - y; re[a] += x; im[a] += y; }
  }
}
const random = (seed: number) => () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };

/**
 * [off, on] x rev nodes x 4 waves of one cycle: the steady part, then three wavering parts (the share of every line that changes from cycle to cycle).
 * Phases: a 90 degree V6 with three crank pins fires at 0, 90, 240, 330, 480 and 570 degrees, so line k gets the sign of cos(k pi / 8);
 * lines that only exist because no two cylinders are alike (not a multiple of three) get fixed odd phases.
 */
export function cycles(spec: EngineSpec, place: 'inside' | 'outside', team: string, share = 1): Float32Array {
  const nodes = spec.rpm.length, out = new Float32Array(2 * nodes * 4 * CYCLE), extra = spec.team[team] ?? [], K = 96, re = new Float32Array(CYCLE), im = new Float32Array(CYCLE);
  const r = random(90), phase = Array.from({ length: 4 }, (_, q) => Array.from({ length: K + 1 }, (_, k) => { const any = r() * Math.PI * 2; return q > 0 ? any : k % 3 === 0 ? (Math.cos((k * Math.PI) / 8) < 0 ? Math.PI : 0) + 0.012 * k * k : any; }));
  for (let load = 0; load < 2; load++) for (let n = 0; n < nodes; n++) {
    const level = (load ? spec[place].on : spec[place].off)[n]; let sum = 0; const amp = level.map((v, k) => { const a = 10 ** ((v + share * (extra[k] ?? 0)) / 20); if (k < 48) sum += a * a; return a; });
    for (let q = 0; q < 4; q++) {
      re.fill(0); im.fill(0);
      for (let k = 1; k <= K; k++) { const s = spec.steady[k - 1], a = amp[k - 1] * Math.sqrt(2 / sum) * Math.sqrt(q ? (1 - s) / 3 : s); re[k] = a * Math.cos(phase[q][k]); im[k] = a * Math.sin(phase[q][k]); }
      ifft(re, im); out.set(re, ((load * nodes + n) * 4 + q) * CYCLE);
    }
  }
  return out;
}

/** Endless noise with a measured spectrum; `level` in dB per Hz against an engine of level 1, or a shape brought to total power 1. */
export function noise(bands: number[], level: number[], rate: number, seed: number, shapeOnly = false): Float32Array {
  const n = 1 << 17, re = new Float32Array(n), im = new Float32Array(n), r = random(seed), df = rate / n; let power = 0;
  for (let i = 1; i < n / 2; i++) {
    const f = i * df, x = Math.log(f); let k = 0; while (k < bands.length - 2 && f > bands[k + 1]) k++;
    const a = Math.log(bands[k]), b = Math.log(bands[k + 1]), u = Math.min(1.5, Math.max(-3, (x - a) / (b - a))), db = level[k] + (level[k + 1] - level[k]) * u, A = Math.sqrt(2 * df * 10 ** (db / 10)) * (f < 35 ? f / 35 : 1), p = r() * Math.PI * 2; power += (A * A) / 2; re[i] = A * Math.cos(p); im[i] = A * Math.sin(p);
  }
  ifft(re, im); if (shapeOnly) { const g = 1 / Math.sqrt(power); for (let i = 0; i < n; i++) re[i] *= g; }
  return re;
}
