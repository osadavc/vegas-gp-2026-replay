import type { TrackData } from '../../types';

export interface TrackPoint { x: number; y: number; z: number; tx: number; tz: number; lx: number; lz: number; k: number; wl: number; wr: number; wallL: number; wallR: number }
export const trackPoint = (): TrackPoint => ({ x: 0, y: 0, z: 0, tx: 0, tz: 1, lx: 1, lz: 0, k: 0, wl: 6, wr: 6, wallL: 8, wallR: 8 });

/** Fast lookups on the closed centreline. `k` is curvature, positive in left-hand corners. */
export class TrackMath {
  readonly n: number;
  readonly length: number;
  readonly step: number;
  readonly k: Float32Array;
  readonly min: [number, number];
  readonly max: [number, number];
  private grid = new Map<number, number[]>();
  private cell = 25;

  constructor(readonly data: TrackData) {
    this.n = data.x.length;
    this.length = data.length;
    this.step = data.length / this.n;
    const n = this.n;
    const heading = new Float64Array(n);
    for (let i = 0; i < n; i++) heading[i] = Math.atan2(-data.leftZ[i], data.leftX[i]);
    const raw = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      let dy = heading[(i + 2) % n] - heading[(i + n - 2) % n];
      while (dy > Math.PI) dy -= 2 * Math.PI;
      while (dy < -Math.PI) dy += 2 * Math.PI;
      raw[i] = dy / (4 * this.step);
    }
    this.k = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      let sum = 0, weight = 0;
      for (let j = -5; j <= 5; j++) { const w = 6 - Math.abs(j); sum += raw[(i + j + n) % n] * w; weight += w; }
      this.k[i] = sum / weight;
    }
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let i = 0; i < n; i++) {
      const x = data.x[i], z = data.z[i];
      x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z);
      const key = this.key(x, z);
      const list = this.grid.get(key);
      if (list) list.push(i); else this.grid.set(key, [i]);
    }
    this.min = [x0, z0]; this.max = [x1, z1];
  }

  private room: { mask: Uint8Array; w: number; h: number } | null = null;
  /** True between the walls anywhere on the circuit. A one-metre raster, so it is cheap enough to march rays through. */
  between(x: number, z: number) {
    if (!this.room) {
      const pad = 90, w = Math.ceil(this.max[0] - this.min[0]) + 2 * pad, h = Math.ceil(this.max[1] - this.min[1]) + 2 * pad, mask = new Uint8Array(w * h), d = this.data;
      const paint = (px: number, pz: number) => { const i = Math.floor(px - this.min[0]) + pad, j = Math.floor(pz - this.min[1]) + pad; if (i >= 0 && j >= 0 && i < w && j < h) mask[j * w + i] = 1; };
      for (let i = 0; i < this.n; i++) for (let u = 0; u < 1; u += 0.5) { const j = (i + 1) % this.n, x0 = d.x[i] + (d.x[j] - d.x[i]) * u, z0 = d.z[i] + (d.z[j] - d.z[i]) * u; for (let o = -d.wallRight[i]; o <= d.wallLeft[i]; o += 0.5) paint(x0 + d.leftX[i] * o, z0 + d.leftZ[i] * o); }
      this.room = { mask, w, h };
    }
    const { mask, w, h } = this.room, i = Math.floor(x - this.min[0]) + 90, j = Math.floor(z - this.min[1]) + 90;
    return i >= 0 && j >= 0 && i < w && j < h && mask[j * w + i] === 1;
  }

  private key(x: number, z: number) { return Math.floor(x / this.cell) * 100003 + Math.floor(z / this.cell); }
  wrap(s: number) { const m = s % this.length; return m < 0 ? m + this.length : m; }
  /** Shortest signed distance from a to b along the lap. */
  delta(a: number, b: number) { let d = this.wrap(b - a); if (d > this.length / 2) d -= this.length; return d; }

  at(s: number, out: TrackPoint): TrackPoint {
    const f = this.wrap(s) / this.step;
    const i = Math.floor(f) % this.n, j = (i + 1) % this.n, u = f - Math.floor(f);
    const d = this.data, mix = (a: ArrayLike<number>) => a[i] + (a[j] - a[i]) * u;
    out.x = mix(d.x); out.y = mix(d.y); out.z = mix(d.z);
    let lx = mix(d.leftX), lz = mix(d.leftZ);
    const m = Math.hypot(lx, lz) || 1; lx /= m; lz /= m;
    out.lx = lx; out.lz = lz; out.tx = -lz; out.tz = lx;
    out.k = mix(this.k);
    out.wl = mix(d.widthLeft); out.wr = mix(d.widthRight); out.wallL = mix(d.wallLeft); out.wallR = mix(d.wallRight);
    return out;
  }

  /** Nearest lap distance and lateral offset (+ = left) of a world position. */
  locate(x: number, z: number, out: { s: number; d: number; dist: number } = { s: 0, d: 0, dist: 0 }) {
    const cx = Math.floor(x / this.cell), cz = Math.floor(z / this.cell);
    let best = Infinity, bi = 0;
    for (let ring = 0; ring < 40; ring++) {
      for (let a = -ring; a <= ring; a++) for (let b = -ring; b <= ring; b++) {
        if (Math.max(Math.abs(a), Math.abs(b)) !== ring) continue;
        const list = this.grid.get((cx + a) * 100003 + cz + b);
        if (!list) continue;
        for (const i of list) {
          const dx = x - this.data.x[i], dz = z - this.data.z[i], q = dx * dx + dz * dz;
          if (q < best) { best = q; bi = i; }
        }
      }
      if (best < Infinity && Math.sqrt(best) <= ring * this.cell) break;
    }
    const d = this.data, dx = x - d.x[bi], dz = z - d.z[bi];
    const along = dx * -d.leftZ[bi] + dz * d.leftX[bi];
    out.s = this.wrap(bi * this.step + along);
    out.d = dx * d.leftX[bi] + dz * d.leftZ[bi];
    out.dist = Math.sqrt(best);
    return out;
  }
}
