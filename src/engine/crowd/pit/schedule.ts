/**
 * When everything happens in a pit stop, from the race data.
 * Measured: the car stands still from `from` to `to` (speed below 2 km/h, the same rule the engine uses) and which tyres went on.
 * Estimated: the timing inside a stop. A slow stop is shown as one slow corner, because the data does not say what went wrong.
 */
import type { CarPose, Telemetry } from '../../../data/telemetry';
import type { Compound, RaceMeta, TeamId } from '../../../types';

export type WheelState = 'old' | 'none' | 'new';
export interface PitStopState {
  /** True while the car stands in its box. */
  active: boolean;
  /** 0 = on its wheels, 1 = up on both jacks. */
  lift: number;
  /** FL, FR, RL, RR */
  wheels: [WheelState, WheelState, WheelState, WheelState];
  /** Waiting out a time penalty: nobody may touch the car. */
  holding: boolean;
  /** The nose is off for a new front wing. */
  noseOff: boolean;
  /** Tyres before and after this stop. */
  before: Compound; after: Compound;
}
export interface Corner { /** wheel leaves the hub */ off: number; /** new wheel on the hub */ on: number; /** gun done, hand up */ done: number }
export interface Frame { x: number; y: number; z: number; yaw: number }
export interface Stop {
  index: number; team: TeamId; from: number; to: number; /** work may begin */ work: number; corners: [Corner, Corner, Corner, Corner];
  up: [number, number]; down: [number, number]; before: Compound; after: Compound; wing: boolean; frame: Frame;
}

const smooth = (a: number, b: number, t: number) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const hash = (n: number) => { const s = Math.sin(n * 78.233 + 1.7) * 43758.5453; return s - Math.floor(s); };

export function buildStops(race: RaceMeta, telemetry: Telemetry): Stop[] {
  const out: Stop[] = []; const pose: CarPose = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 };
  for (const p of race.pits) {
    const index = telemetry.index(p.driver); if (index < 0) continue; let from = NaN, to = NaN;
    for (let t = p.tIn; t <= p.tOut; t += 0.1) if (telemetry.value(index, 'speed', t) < 2) { if (Number.isNaN(from)) from = t; to = t; }
    if (!(to - from > 1)) continue; const driver = race.drivers[index];
    // A time penalty is served at the first stop after it was given, before any work starts.
    const earlier = race.pits.filter((q) => q.driver === p.driver && q.tIn < p.tIn);
    const hold = driver.penalties.filter((x) => x.seconds && x.t < from && !earlier.some((q) => q.tIn > x.t) && to - from > x.seconds + 1.4).reduce((s, x) => s + (x.seconds ?? 0), 0);
    const work = from + hold, long = to - work; const wing = race.events.some((e) => e.t > p.tIn - 5 && e.t < p.tOut + 5 && e.drivers.includes(p.driver) && /front wing|the nose/i.test(`${e.title} ${e.detail ?? ''}`));
    const last = wing ? Math.min(long - .42, 2.6) : long - .42, slow = Math.floor(hash(index * 7.3 + p.lap) * 4);
    const corners = [0, 1, 2, 3].map((c) => {
      const r = hash(index * 3.1 + c * 11.7 + p.lap); const done = c === slow ? last : Math.min(last - .04 * (1 + c), 1.62 + .34 * r); const off = Math.min(.40 + .09 * r, done - .95);
      return { off: work + off, on: work + Math.max(off + .5, done - .36), done: work + done };
    }) as Stop['corners'];
    // Same rule as the engine for which stint's tyres are on the car.
    let before: Compound = p.from ?? 'MEDIUM', after: Compound = p.to ?? before; const mine = race.stints.filter((s) => s.driver === p.driver).sort((a, b) => a.tStart - b.tStart);
    const k = mine.findIndex((s) => Math.abs(from - s.tStart) < 90); if (k > 0) { before = mine[k - 1].compound; after = mine[k].compound; } else { const s = mine.filter((x) => x.tStart < from).pop(); if (s) before = after = s.compound; }
    telemetry.pose(index, (from + to) / 2, pose);
    out.push({ index, team: driver.team, from, to, work, corners, up: [work + .12, work + .38], down: [to - .42, to - .22], before, after, wing, frame: { x: pose.x, y: pose.y, z: pose.z, yaw: pose.yaw } });
  }
  return out.sort((a, b) => a.from - b.from);
}

export const pitState = (): PitStopState => ({ active: false, lift: 0, wheels: ['old', 'old', 'old', 'old'], holding: false, noseOff: false, before: 'MEDIUM', after: 'MEDIUM' });

/** State of one car at time t. Outside a stop the car stands on its wheels, all 'old'. */
export function stateAt(stops: Stop[], index: number, t: number, out: PitStopState): PitStopState {
  out.active = out.holding = out.noseOff = false; out.lift = 0; for (let c = 0; c < 4; c++) out.wheels[c] = 'old';
  for (const s of stops) {
    if (s.index !== index || t < s.from || t > s.to) continue;
    out.active = true; out.holding = t < s.work; out.before = s.before; out.after = s.after; out.lift = smooth(s.up[0], s.up[1], t) * (1 - smooth(s.down[0], s.down[1], t));
    for (let c = 0; c < 4; c++) { const k = s.corners[c]; out.wheels[c] = t < k.off ? 'old' : t < k.on ? 'none' : 'new'; }
    out.noseOff = s.wing && t > s.work + 1.6 && t < s.to - 2.2; break;
  }
  return out;
}
