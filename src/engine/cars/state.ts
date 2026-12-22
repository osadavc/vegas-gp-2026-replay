import type { Telemetry, CarPose } from '../../data/telemetry';
import { FLAG_PIT, FLAG_STOPPED, FLAG_STRAIGHT_MODE, FLAG_VISIBLE, type Compound, type RaceMeta } from '../../types';
import { clamp, noise, smooth, wrapAngle } from '../core/math';
import type { TrackMath, TrackPoint } from '../core/track';
import { trackPoint } from '../core/track';

export interface CarState {
  x: number; y: number; z: number; yaw: number;
  /** m/s */
  v: number; kph: number;
  s: number; d: number; dist: number;
  /** m/s2, + = speeding up / + = towards the left */
  aLong: number; aLat: number;
  steer: number;
  slope: number; pitch: number; roll: number; heave: number;
  spin: number;
  brake: number; throttle: number; heat: number; flap: number; rain: number;
  visible: boolean; pit: boolean; stopped: boolean;
  /** 0..1 on the jacks (JACK metres), and which wheels are on the car: bits 1 FL, 2 FR, 4 RL, 8 RR. */
  jack: number; wheels: number;
  flags: number;
}
export const carState = (): CarState => ({ x: 0, y: 0, z: 0, yaw: 0, v: 0, kph: 0, s: 0, d: 0, dist: 0, aLong: 0, aLat: 0, steer: 0, slope: 0, pitch: 0, roll: 0, heave: 0, spin: 0, brake: 0, throttle: 0, heat: 0, flap: 0, rain: 0, visible: true, pit: false, stopped: false, jack: 0, wheels: 15, flags: 0 });
const pose = (): CarPose => ({ x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 });

/** What the crowd agent's pit module says about a car at a moment; see src/engine/crowd/pit. */
export interface PitCrewState { active: boolean; lift: number; wheels: readonly string[]; before: Compound; after: Compound }
interface PitModule { pitStopState?: (driver: number, t: number) => PitCrewState; PIT_LIFT?: number }
const pitModule = import.meta.glob<PitModule>('../crowd/pit/index.ts');
/** Metres a car stands above the road on both jacks. */
export const JACK = 0.11;

export interface PitStop { driver: number; from: number; to: number }

/** Everything about a car at time t. No memory between frames, so seeking, pausing and any replay speed look the same. */
export class CarSampler {
  readonly count: number;
  readonly stops: PitStop[] = [];
  private a = pose(); private b = pose(); private c = pose();
  private tp: TrackPoint = trackPoint();
  private at = { s: 0, d: 0, dist: 0 };

  constructor(readonly race: RaceMeta, readonly telemetry: Telemetry, readonly track: TrackMath) {
    this.count = race.drivers.length;
    for (const p of race.pits) {
      const i = telemetry.index(p.driver);
      if (i < 0) continue;
      let from = NaN, to = NaN;
      for (let t = p.tIn; t <= p.tOut; t += 0.1) {
        if (telemetry.value(i, 'speed', t) < 2) { if (Number.isNaN(from)) from = t; to = t; }
      }
      if (to - from > 1) this.stops.push({ driver: p.driver, from, to });
    }
  }

  private crew: PitModule['pitStopState'] = undefined; private lift = 1;
  /** Without the crews the cars use the simple jack below. */
  async loadCrew() { try { const m = await Object.values(pitModule)[0]?.(); this.crew = m?.pitStopState; this.lift = (m?.PIT_LIFT ?? JACK) / JACK; } catch (e) { console.warn('pit crews skipped', e); } }
  crewState(i: number, t: number): PitCrewState | null { const s = this.crew?.(i, t); return s?.active ? s : null; }

  pose(i: number, t: number, out: CarPose) { return this.telemetry.pose(i, t, out); }

  compound(driver: number, t: number): Compound {
    let result: Compound = 'MEDIUM', found = false;
    const stints = this.race.stints;
    for (let k = 0; k < stints.length; k++) {
      const st = stints[k];
      if (st.driver !== driver) continue;
      let start = st.tStart;
      for (const stop of this.stops) if (stop.driver === driver && Math.abs(stop.from - st.tStart) < 90) start = (stop.from + stop.to) / 2;
      if (!found || t >= start) { result = st.compound; found = true; }
    }
    return result;
  }

  read(i: number, t: number, o: CarState, detail = true): CarState {
    const tel = this.telemetry, p = tel.pose(i, t, this.a);
    o.x = p.x; o.y = p.y; o.z = p.z; o.yaw = p.yaw; o.kph = p.speed; o.v = p.speed / 3.6; o.flags = p.flags;
    o.visible = (p.flags & FLAG_VISIBLE) !== 0; o.pit = (p.flags & FLAG_PIT) !== 0; o.stopped = (p.flags & FLAG_STOPPED) !== 0;
    o.dist = tel.value(i, 'dist', t);
    if (!detail) return o;
    this.track.locate(p.x, p.z, this.at); o.s = this.at.s; o.d = this.at.d;
    const h = 0.14, before = tel.pose(i, t - h, this.b), after = tel.pose(i, t + h, this.c);
    const dx = after.x - before.x, dz = after.z - before.z, run = Math.hypot(dx, dz);
    const turn = wrapAngle(after.yaw - before.yaw);
    o.aLong = clamp((after.speed - before.speed) / 3.6 / (2 * h), -60, 25);
    const rate = run > 0.3 ? turn / (2 * h) : 0;
    o.aLat = clamp(rate * o.v, -55, 55);
    o.steer = p.steer;
    o.slope = run > 1 ? clamp(Math.atan2(after.y - before.y, run), -0.15, 0.15) : 0;
    // Suspension: small and stiff, plus road texture that follows the place on track, not the clock.
    const v01 = o.v / 95, rough = o.v > 0.5 ? 1 : 0;
    const bump = rough * (noise(o.dist * 0.22, i) * 0.6 + noise(o.dist * 0.71, i + 40) * 0.4);
    o.pitch = -o.aLong * 0.00028 + bump * 0.0011 * v01;
    o.roll = o.aLat * 0.00042 + rough * noise(o.dist * 0.31, i + 80) * 0.0010 * v01;
    o.heave = -0.012 * v01 * v01 + bump * 0.0022 * v01;
    this.track.at(o.s, this.tp);
    const over = o.d > 0 ? o.d + 0.95 - this.tp.wl : -o.d + 0.95 - this.tp.wr;
    if (over > 0 && !o.pit && o.v > 5) { const k = clamp(over, 0, 1); o.heave += k * 0.012 * (0.6 + 0.4 * Math.sin(o.dist * 9)); o.roll += (o.d > 0 ? 1 : -1) * k * 0.008; }
    o.throttle = tel.value(i, 'throttle', t); o.brake = tel.value(i, 'brake', t);
    let heat = 0;
    for (let k = 0; k < 10; k++) { const tk = t - k * 0.22; heat += (tel.value(i, 'brake', tk) > 20 ? 1 : 0) * tel.value(i, 'speed', tk) / 320 * Math.exp(-k * 0.26); }
    o.heat = clamp(heat / 2.6, 0, 1);
    let flap = 0;
    for (let k = 0; k < 5; k++) if ((tel.value(i, 'flags', t - k * 0.07) & FLAG_STRAIGHT_MODE) !== 0) flap += 0.2;
    o.flap = flap;
    // Rear light: flashes in the pit lane and while the car harvests energy at full throttle (estimated from speed falling flat out).
    const harvest = o.throttle > 90 && o.aLong < -0.6 && o.kph > 200;
    o.rain = o.pit || harvest ? (Math.floor(t * 8) % 2 ? 0.05 : 1) : 0;
    o.jack = 0; o.wheels = 15;
    if (this.crew) {
      const c = this.crew(i, t);
      if (c.active) { o.jack = c.lift * this.lift; o.wheels = 0; for (let k = 0; k < 4; k++) if (c.wheels[k] !== 'none') o.wheels |= 1 << k; }
      return o;
    }
    for (const stop of this.stops) {
      if (t < stop.from || t > stop.to || tel.index(stop.driver) !== i) continue;
      o.jack = smooth(stop.from + 0.15, stop.from + 0.4, t) * (1 - smooth(stop.to - 0.45, stop.to - 0.25, t));
    }
    return o;
  }

  /** Wheel angle in radians for a tyre radius. */
  spin(dist: number, radius: number) { return (dist / radius) % (Math.PI * 2); }
}
