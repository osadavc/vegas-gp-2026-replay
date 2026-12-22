/** How excited each block of people is and where it looks: a pure function of race time, so scrubbing works both ways. */
import { safetyCarAt, type CarPose, type Telemetry } from '../../data';
import { FLAG_VISIBLE, type RaceEvent, type RaceMeta, type TrackData } from '../../types';
import type { Block } from './people';
import { trackAt } from './zones';

const smooth = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** Longest time it takes until people far away react, in seconds. */
const LATEST = 4;
interface Burst { /** Driver number to stand in for a missing track position. */ who?: number; t: number; rise: number; hold: number; fall: number; /** people who see it point at it */ point: boolean; gain: number; far: number; x: number; z: number; reach: number }

/** Cheering caused by things that happen in the race. `far` is how much of it the rest of the circuit joins (they follow on big screens). */
function bursts(race: RaceMeta | null, track: TrackData | null): Burst[] {
  if (!race) return [];
  const out: Burst[] = [{ point: false, t: 0, rise: 14, hold: 16, fall: 14, gain: 1, far: .62, x: 0, z: 0, reach: 700 }];
  if (track) { const p = trackAt(track, 40); out[0].x = p.x; out[0].z = p.z; }
  const shape: Partial<Record<RaceEvent['kind'], [gain: number, far: number, hold: number, fall: number]>> = {
    lead: [.95, .45, 3, 7], overtake: [.55, .10, 1.5, 4], incident: [.60, .25, 3, 6], retirement: [.35, .10, 2, 5], fastestLap: [.25, .12, 1, 4], finish: [1.05, .80, 45, 60], pit: [.18, .0, 1, 3], safetyCar: [.30, .2, 2, 6],
  };
  let finished = false;
  for (const e of race.events) {
    const k = shape[e.kind]; if (!k) continue; if (e.kind === 'finish') { if (finished) continue; finished = true; }
    const w = e.importance === 1 ? 1 : e.importance === 2 ? .8 : .5; const p = track ? trackAt(track, e.s ?? 0) : { x: 0, z: 0 }; const line = e.kind === 'finish';
    out.push({ point: e.kind === 'overtake' || e.kind === 'lead' || e.kind === 'incident', t: e.t, rise: 1.2, hold: k[2], fall: k[3], gain: k[0] * w, far: k[1] * w, x: p.x, z: p.z, reach: line ? 700 : 260, who: e.s === undefined && !line ? e.drivers[0] : undefined });
  }
  return out.sort((a, b) => a.t - b.t);
}

export class Mood {
  /** Three rows of vec4 per block. Row 0: level, look-at x, look-at z, attention. Row 1: spill light, ground height. Row 2: share of the track lighting, softness with distance, how many point at something. */
  readonly data: Float32Array;
  private readonly list: Burst[];
  private readonly pose: CarPose = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 };
  /** Cars on the circuit at the last update; also used by the people at work. */
  readonly cars: { data: Float32Array; count: number }; private located = false;
  private readonly live: Burst[] = [];

  constructor(private readonly blocks: Block[], race: RaceMeta | null, track: TrackData | null, readonly width: number) {
    this.data = new Float32Array(width * 3 * 4); this.list = bursts(race, track); this.cars = { data: new Float32Array(6 * 32), count: 0 };
    blocks.forEach((b, i) => { const o = (width + i) * 4; this.data[o] = b.tint[0]; this.data[o + 1] = b.tint[1]; this.data[o + 2] = b.tint[2]; this.data[o + 3] = b.ground; this.data[(width * 2 + i) * 4] = b.light; this.data[(width * 2 + i) * 4 + 1] = b.soft; });
  }

  /** Events without a track position happen where their driver is at that moment. */
  private locate(telemetry: Telemetry | null, race: RaceMeta | null) {
    if (this.located || !telemetry || !race) return; this.located = true;
    for (const b of this.list) if (b.who !== undefined) { const i = telemetry.index(b.who); if (i < 0) continue; telemetry.pose(i, b.t, this.pose); if (Number.isFinite(this.pose.x)) { b.x = this.pose.x; b.z = this.pose.z; } }
  }

  private readCars(t: number, telemetry: Telemetry | null, race: RaceMeta | null) {
    this.cars.count = 0; if (!telemetry || !race) return;
    const c = this.cars.data, p = this.pose;
    for (let i = 0; i < race.drivers.length && this.cars.count < 32; i++) {
      telemetry.pose(i, t, p); if (!(p.flags & FLAG_VISIBLE)) continue; if (!Number.isFinite(p.x)) continue;
      const o = this.cars.count++ * 6; const place = telemetry.value(i, 'position', t);
      c[o] = p.x; c[o + 1] = p.z; c[o + 2] = Math.sin(p.yaw); c[o + 3] = Math.cos(p.yaw); c[o + 4] = Math.min(1, .25 + p.speed / 160); c[o + 5] = place >= 1 && place <= 3 ? .74 : .56;
    }
    if (this.cars.count < 32 && safetyCarAt(race, t, p)) { const o = this.cars.count++ * 6; c[o] = p.x; c[o + 1] = p.z; c[o + 2] = Math.sin(p.yaw); c[o + 3] = Math.cos(p.yaw); c[o + 4] = 1; c[o + 5] = .35; }
  }

  update(t: number, telemetry: Telemetry | null, race: RaceMeta | null) {
    this.locate(telemetry, race); this.readCars(t, telemetry, race);
    const live = this.live; live.length = 0; for (const b of this.list) { if (b.t - b.rise > t) break; if (t <= b.t + b.hold + b.fall * 4 + LATEST) live.push(b); }
    const d = this.data, c = this.cars.data, n = this.cars.count;
    for (let i = 0; i < this.blocks.length; i++) {
      const b = this.blocks[i]; let calm = 1, sx = 0, sz = 0, sw = 0;
      for (let o = 0; o < n * 6; o += 6) {
        const dx = b.x - c[o], dz = b.z - c[o + 1]; const d2 = dx * dx + dz * dz; if (d2 > 90000) continue;
        // Cars are noticed from far as they arrive and forgotten soon after they pass.
        const along = dx * c[o + 2] + dz * c[o + 3], lat2 = Math.max(0, d2 - along * along); const a = along > 0 ? along : along * 1.9; const k = Math.exp(-(a * a) / 15000 - lat2 / 9000);
        calm *= 1 - k * c[o + 4] * c[o + 5]; const w = k * k + 1e-5; sx += c[o] * w; sz += c[o + 1] * w; sw += w;
      }
      let level = 1 - calm * .93, point = 0;
      for (let q = 0; q < live.length; q++) {
        const e = live[q]; const dx = b.x - e.x, dz = b.z - e.z, d2 = dx * dx + dz * dz; const near = Math.exp(-d2 / (e.reach * e.reach));
        // The reaction runs through the stands as a wave: the further away, the later people notice.
        const u = t - e.t - Math.min(LATEST, Math.sqrt(d2) / 95); if (u < -e.rise || u > e.hold + e.fall * 4) continue; const now = u < 0 ? smooth(-e.rise, 0, u) : u < e.hold ? 1 : Math.exp(-(u - e.hold) / e.fall); if (e.point) point = Math.max(point, now * near);
        const k = now * (e.far + (e.gain - e.far) * near); level = level + (1.1 - level) * Math.min(1, k);
      }
      d[(this.width * 2 + i) * 4 + 2] = point;
      const o = i * 4; d[o] = level; d[o + 1] = sw > 0 ? sx / sw : b.x + Math.sin(b.yaw) * 40; d[o + 2] = sw > 0 ? sz / sw : b.z + Math.cos(b.yaw) * 40; d[o + 3] = Math.min(1, sw * 14);
    }
  }
}
