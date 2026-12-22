import * as THREE from 'three';
import type { CameraMode, TeamId } from '../../types';
import type { CarPose } from '../../data/telemetry';
import type { Car } from '../cars/car';
import type { CarSampler, CarState } from '../cars/state';
import { carState } from '../cars/state';
import { clamp, hash, lerp, noise, smooth, wrapAngle } from '../core/math';
import { HELI_LEGS, HELI_SIDE, ON_AIR, PIT_IN, PIT_OUT, SPHERE, TV_PLACES, type Choice, type TvId, type TvPlace } from './places';
import { trackPoint, type TrackMath } from '../core/track';

export interface Shot { pos: THREE.Vector3; look: THREE.Vector3; up: THREE.Vector3; fov: number; near: number; attached: boolean; cut: string;
  /** What kind of picture this is, and whose lens: the television view sometimes cuts to an onboard camera or to the helicopter. */
  as: CameraMode; who: number }
export const makeShot = (): Shot => ({ pos: new THREE.Vector3(), look: new THREE.Vector3(), up: new THREE.Vector3(0, 1, 0), fov: 50, near: 0.3, attached: true, cut: '', as: 'tv', who: 0 });
export const copyShot = (a: Shot, b: Shot) => { a.pos.copy(b.pos); a.look.copy(b.look); a.up.copy(b.up); a.fov = b.fov; a.near = b.near; a.attached = b.attached; a.cut = b.cut; a.as = b.as; a.who = b.who; };

interface TvCamera { id: TvId; name: string; s: number; x: number; y: number; z: number; zoom: Curve; widest: number; held?: TvPlace['held']; sphere: boolean }
/** One piece of a lap: from this many metres after the split on, this camera is on air. */
interface Leg { from: number; cam: number; as: 'tv' | 'heli' | 'tcam'; who: number }

/** A lap of pictures starts here, just after turn 17's camera has let the cars go. */
const SPLIT = 50;

/** Smooth curve through points without overshoot (Fritsch and Carlson), on the logarithm because zooms feel even that way. */
class Curve {
  private x: number[] = []; private y: number[] = []; private m: number[] = [];
  readonly start: number;
  constructor(points: readonly (readonly [number, number])[], wrap: (s: number) => number) {
    this.start = points[0][0]; const { x, y, m } = this, n = points.length;
    for (const [s, w] of points) { x.push(wrap(s - this.start)); y.push(Math.log(w)); }
    const g = x.slice(1).map((v, k) => (y[k + 1] - y[k]) / (v - x[k]));
    for (let k = 0; k < n; k++) { const a = g[k - 1], b = g[k]; m.push(a === undefined || b === undefined || a * b <= 0 ? 0 : (2 * a * b) / (a + b)); }
  }
  at(u: number) {
    const { x, y, m } = this, n = x.length; if (u <= 0) return Math.exp(y[0]); if (u >= x[n - 1]) return Math.exp(y[n - 1]);
    let k = 0; while (u > x[k + 1]) k++; const h = x[k + 1] - x[k], t = (u - x[k]) / h, q = t * t, c = q * t;
    return Math.exp((2 * c - 3 * q + 1) * y[k] + (c - 2 * q + t) * h * m[k] + (3 * q - 2 * c) * y[k + 1] + (c - q) * h * m[k + 1]);
  }
}

/**
 * Where the real cameras are, solved from 2026 Las Vegas footage (src/engine/dev/fit-tcam.mjs): front tyres, halo and vanishing point of a
 * Gasly T-cam frame matched to 7 px on a car of regulation size. The lens looks out of the left arm of the T, not its middle.
 */
type Mount = { offset: THREE.Vector3; yaw: number; pitch: number; fov: number };
const mount = (x: number, y: number, z: number, yaw: number, pitch: number, fov: number): Mount => ({ offset: new THREE.Vector3(x, y, z), yaw, pitch, fov });
/** Measured on two cars; the others use the average. */
const TCAMS: Partial<Record<TeamId, Mount>> = { alpine: mount(0.156, 0.047, -0.25, -0.041, -0.313, 49.9), mercedes: mount(0.095, 0.015, -0.27, -0.003, -0.288, 48.6) };
const TCAM = mount(0.125, 0.032, -0.26, -0.022, -0.3, 49.3);
/** Verstappen's helmet camera, solved from two sharp qualifying frames with one lens on the regulation car (src/engine/dev/fit-helmet.mjs, at most 33 px off in 1280): scaled. */
const HELMET = { offset: new THREE.Vector3(-0.087, 0.001, 0.03), yaw: 0.058, pitch: -0.094, roll: 0.03, fov: 54.5 };

const m = new THREE.Matrix4(), v = new THREE.Vector3(), f = new THREE.Vector3();
const pose = (): CarPose => ({ x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 });

/** Turns (mode, car, time) into a camera. Every mode except the mouse-driven orbit depends on nothing else, so seeking and pausing are exact. */
export class Director {
  readonly tv: TvCamera[] = [];
  orbit = { yaw: 2.6, pitch: 0.22, dist: 6.4 };
  /** Mouse look on top of the attached cameras; springs back when released. */
  peek = { yaw: 0, pitch: 0 };
  aspect = 16 / 9;
  private p = pose(); private q = pose(); private tp = trackPoint(); private at = { s: 0, d: 0, dist: 0 };
  private st: CarState = carState();

  /** Lap distance of the front grid slot (the start line is not at s = 0). */
  private pole: number;

  constructor(private track: TrackMath, private sampler: CarSampler) {
    const front = track.data.grid.reduce<{ position: number; s: number } | null>((a, g) => (!a || g.position < a.position ? g : a), null);
    this.pole = front?.s ?? 0;
    this.placeTv();
  }

  /** The broadcast's own places. A lens on the wall pokes through the fence line, read from the track file, so it follows the walls. */
  private placeTv() {
    const t = this.track, p = trackPoint();
    for (const [id, c] of Object.entries(TV_PLACES) as [TvId, TvPlace][]) {
      let x: number, y: number, z: number;
      if (c.at) [x, y, z] = c.at; else { t.at(c.s, p); const off = c.side === 'L' ? Math.min(20, p.wallL - 0.3) : -Math.min(20, p.wallR - 0.3); x = p.x + p.lx * off; y = p.y + (c.h ?? 1.7); z = p.z + p.lz * off; }
      this.tv.push({ id, name: c.name, s: c.s, x, y, z, zoom: new Curve(c.zoom, (s) => t.wrap(s)), widest: c.widest ?? 46, held: c.held, sphere: !!c.sphere });
    }
  }
  private camera = (id: TvId) => this.tv.findIndex((c) => c.id === id);

  /** Metres since the first start line, without the small jump between the distance channel and the nearest point of the road. */
  private travelled(i: number, t: number, s: number) { const d = this.sampler.telemetry.value(i, 'dist', t); return d + this.track.delta(this.track.wrap(d), s); }
  /** When a car reaches a distance. */
  private timeAt(i: number, dist: number) {
    let a = this.sampler.race.tStart, b = this.sampler.race.tEnd; const tel = this.sampler.telemetry;
    for (let k = 0; k < 18; k++) { const m = (a + b) / 2; if (tel.value(i, 'dist', m) < dist) a = m; else b = m; }
    return b;
  }
  /** Seconds to the nearest car on the road, and which car follows. */
  private company(i: number, t: number) {
    const tel = this.sampler.telemetry, d = tel.value(i, 'dist', t), v = Math.max(12, tel.value(i, 'speed', t) / 3.6); let near = 99, behind = -1, back = 99;
    for (let j = 0; j < this.sampler.count; j++) { if (j === i) continue; const p = this.sampler.pose(j, t, this.q); if (!(p.flags & 4) || p.flags & 1) continue; const g = this.track.delta(d, tel.value(j, 'dist', t)) / v; near = Math.min(near, Math.abs(g)); if (g < 0 && -g < back) { back = -g; behind = j; } }
    return { near, behind, back };
  }

  /** Set by the engine once its picture settings follow `Shot.as`; until then the television view never goes on board. */
  cars: ((i: number) => Car | null) | null = null;
  private plans = new Map<number, Leg[]>();
  /**
   * The pictures of one lap for one car. The order of the corners is always the same on television; what changes from lap to lap is turn 1 (low or high), turn 14 (low or
   * high), the helicopter and the onboard cameras. The choice hangs on car and lap only, so any moment gives the same picture however one gets there.
   */
  private plan(i: number, lap: number): Leg[] {
    const key = (lap + 2) * 64 + i + (this.cars ? 1e6 : 0), known = this.plans.get(key); if (known) return known;
    const out: Leg[] = [], L = this.track.length, pick = (k: number) => hash(lap, k, i + 5);
    const add = (s: number, id: TvId | 'heli' | 'tcam', who = i) => { const air = id === 'heli' || id === 'tcam'; out.push({ from: this.track.wrap(s - SPLIT), cam: air ? -1 : this.camera(id), as: air ? id : 'tv', who }); };
    const at = (s: number) => this.company(i, this.timeAt(i, lap * L + s));
    if (lap < 0) add(SPLIT, 't1low');
    else {
      const a = pick(1), b = pick(2), c = pick(3), e = pick(4), g = pick(5), fight = lap > 0 && at(4100).near < 0.75, aboard = !!this.cars && lap > 0;
      const is: Choice = {
        t1: a < 0.1 ? 'start' : a < 0.34 ? 'tcam' : a > 0.86 ? 'high' : 'low', koval: b < 0.33 ? 'tcam' : 'tv', exit: b > 0.93 ? 'heli' : 'tv', t12: c < 0.24 ? 'heli' : 'tv',
        strip: e < 0.42 && !(fight && e > 0.2) ? (g < 0.5 ? 'tcam high' : 'tcam low') : fight || e > 0.78 ? 'long' : e < 0.5 ? 'heli' : g < 0.55 ? 'high' : 'low', t8: pick(6) < 0.4 && !(lap in ON_AIR), ...ON_AIR[lap],
      };
      // The helicopter shows fights and groups, never one car on an empty road.
      const alone = (s: number) => at(s).near > 1.1;
      if (is.exit === 'heli' && alone(1840)) is.exit = 'tv'; if (is.t12 === 'heli' && alone(3230)) is.t12 = 'tv'; if (is.strip === 'heli' && at(4200).near > 1.5) is.strip = 'long';
      // On board: the followed car, or now and then the one close behind it.
      const lens = (s: number, other: boolean) => { const n = at(s); return other && n.back < 0.9 ? n.behind : i; };
      if (lap === 0) { add(SPLIT, 't1low'); add(284, 't1high'); }
      else if (is.t1 === 'tcam' && aboard) { add(SPLIT, 'start'); add(190, 'tcam', lens(190, a < 0.17)); }
      else { add(SPLIT, is.t1 === 'start' ? 'start' : 't1low'); if (is.t1 === 'start') add(196, 't1low'); if (is.t1 === 'high') add(262, 't1high'); }
      if (is.t1 !== 'tcam' || !aboard) add(397, 't2'); add(497, 't3'); add(684, 't4');
      if (is.koval === 'tcam' && aboard) { add(955, 'tcam', lens(960, b < 0.11)); add(1452, 't5high'); } else { add(952, 'koval'); add(1262, 't5high'); }
      add(1690, is.exit === 'heli' ? 'heli' : 't5exit'); add(is.exit === 'heli' ? 1985 : 1936, 't7'); if (is.t8) { add(2078, 't8'); add(2217, 't9'); } else add(2140, 't9'); add(2436, 'sands'); add(2652, 't10'); add(2824, 't11');
      add(3100, is.t12 === 'heli' ? 'heli' : 't12'); add(is.t12 === 'heli' ? 3480 : 3410, 'lenovo'); add(3702, 't13');
      if (is.strip === 'long') { add(4085, 'openai'); add(4396, 't14high'); }
      else if (is.strip.startsWith('tcam') && aboard) { add(3990, 'tcam', lens(3990, e < 0.12)); add(4860, is.strip === 'tcam high' ? 't14high' : 't14low'); }
      else if (is.strip === 'heli') { add(4030, 'heli'); add(4396, 't14high'); }
      else { add(4085, 'openai'); add(4498, is.strip.endsWith('low') ? 't14low' : 't14high'); }
      add(5239, 't16'); add(5396, 'harmon'); add(5772, 't17');
    }
    if (this.plans.size > 600) this.plans.clear();
    this.plans.set(key, out); return out;
  }

  private smoothPose(i: number, t: number, a: number, b: number, n: number, out: { x: number; y: number; z: number; fx: number; fz: number; speed: number }) {
    out.x = out.y = out.z = out.fx = out.fz = out.speed = 0;
    for (let k = 0; k < n; k++) { const p = this.sampler.pose(i, t + lerp(a, b, n > 1 ? k / (n - 1) : 0.5), this.q); out.x += p.x / n; out.y += p.y / n; out.z += p.z / n; out.fx += Math.sin(p.yaw) / n; out.fz += Math.cos(p.yaw) / n; out.speed += p.speed / n; }
    const l = Math.hypot(out.fx, out.fz) || 1; out.fx /= l; out.fz /= l;
    return out;
  }
  private sp = { x: 0, y: 0, z: 0, fx: 0, fz: 1, speed: 0 }; private gp = { x: 0, y: 0, z: 0, fx: 0, fz: 1, speed: 0 };

  /** Keep a point between the walls (unless it is above them or the car is in the pits). */
  private inside(p: THREE.Vector3, margin: number, maxHeight = 3.4) {
    this.track.locate(p.x, p.z, this.at); this.track.at(this.at.s, this.tp); const t = this.tp;
    if (p.y - t.y > maxHeight) return;
    const lim = this.at.d > 0 ? t.wallL - margin : t.wallR - margin, over = Math.abs(this.at.d) - lim;
    if (over > 0 && over < 30) { const k = this.at.d > 0 ? -over : over; p.x += t.lx * k; p.z += t.lz * k; }
    if (p.y < t.y + 0.25) p.y = t.y + 0.25;
  }

  shot(mode: CameraMode, i: number, t: number, car: Car | null, out: Shot): Shot {
    const c = this.sampler.pose(i, t, this.p); const fx = Math.sin(c.yaw), fz = Math.cos(c.yaw);
    out.up.set(0, 1, 0); out.near = 0.3; out.attached = true; out.cut = mode; out.as = mode; out.who = i;
    switch (mode) {
      case 'chase': {
        const s = this.smoothPose(i, t, -0.75, 0.05, 6, this.sp), fast = clamp(c.speed / 330, 0, 1);
        const back = 5.7 + fast * 0.9;
        out.pos.set(c.x - s.fx * back, c.y + 1.72, c.z - s.fz * back);
        if (!(c.flags & 1)) this.inside(out.pos, 0.55);
        out.pos.y += noise(t * 9, 3) * 0.008 * fast; out.pos.x += noise(t * 8, 4) * 0.006 * fast;
        const a = this.smoothPose(i, t, 0, 0.35, 3, this.sp);
        this.look(out, c.x + a.fx * 5.5, c.y + 0.72, c.z + a.fz * 5.5); out.fov = 50 + fast * 12;
        return this.applyPeek(out);
      }
      case 'orbit': {
        const s = this.smoothPose(i, t, -0.6, 0, 4, this.sp), head = Math.atan2(s.fx, s.fz), a = head + this.orbit.yaw, r = this.orbit.dist, cp = Math.cos(this.orbit.pitch);
        out.look.set(c.x, c.y + 0.5, c.z);
        out.pos.set(c.x + Math.sin(a) * r * cp, c.y + 0.5 + Math.sin(this.orbit.pitch) * r, c.z + Math.cos(a) * r * cp);
        if (!(c.flags & 1)) this.inside(out.pos, 0.35);
        out.near = 0.1; out.fov = 38; return out;
      }
      case 'heli': return this.heli(i, t, 66, out);
      case 'map': {
        const tr = this.track, cx = (tr.min[0] + tr.max[0]) / 2, cz = (tr.min[1] + tr.max[1]) / 2, w = tr.max[0] - tr.min[0] + 260, d = tr.max[1] - tr.min[1] + 260;
        out.fov = 32; const half = Math.tan(THREE.MathUtils.degToRad(16)), h = Math.max(d / 2 / half, w / 2 / half / this.aspect);
        out.pos.set(cx, h * 0.98, cz + h * 0.22); out.look.set(cx, 0, cz + 20); out.near = 20; out.attached = false; return out;
      }
      case 'tv': return this.tvShot(i, t, c, out);
      default: return this.onboard(mode, i, t, car, out);
    }
  }

  private look(out: Shot, x: number, y: number, z: number) { out.look.set(x, y, z); }
  private applyPeek(out: Shot) {
    if (!this.peek.yaw && !this.peek.pitch) return out;
    f.subVectors(out.look, out.pos); const l = f.length(); f.divideScalar(l);
    f.applyAxisAngle(out.up, this.peek.yaw); v.crossVectors(f, out.up).normalize(); f.applyAxisAngle(v, this.peek.pitch);
    out.look.copy(out.pos).addScaledVector(f, l); return out;
  }

  private onboard(mode: CameraMode, i: number, t: number, car: Car | null, out: Shot): Shot {
    const s = this.sampler.read(i, t, this.st), fast = clamp(s.v / 92, 0, 1);
    const name = mode === 'cockpit' ? 'cam_cockpit' : mode === 'visor' ? 'cam_visor' : mode === 'tcam' ? 'cam_tcam' : mode === 'nose' ? 'cam_nose' : 'cam_rear';
    if (car) car.anchor(name, s, m); else m.makeRotationY(s.yaw).setPosition(s.x, s.y + 0.85, s.z);
    let yaw = 0, pitch = 0; out.near = 0.06;
    const shake = fast * fast;
    if (mode === 'cockpit' || mode === 'visor') {
      // Eyes go to where the car will be: about 0.9 s ahead, more in slow corners.
      let sum = 0; const n = 4;
      for (let k = 0; k < n; k++) { const a = this.sampler.pose(i, t + 0.45 + k * 0.28, this.q); const dx = a.x - s.x, dz = a.z - s.z; if (dx * dx + dz * dz > 4) sum += wrapAngle(Math.atan2(dx, dz) - s.yaw); }
      yaw = clamp(sum / n, -0.62, 0.62) * 0.72; pitch = -0.045;
      // The head leans with the load on the neck.
      const lean = clamp(s.aLat / 50, -1, 1), nod = clamp(s.aLong / 50, -1, 1);
      v.set(-lean * 0.02 + noise(t * 13, 21) * 0.0016 * shake, noise(t * 17, 22) * 0.0026 * shake, -nod * 0.022); m.multiply(new THREE.Matrix4().makeTranslation(v));
      out.fov = mode === 'visor' ? HELMET.fov : 60; if (mode === 'visor') { yaw += HELMET.yaw; pitch = HELMET.pitch; m.multiply(new THREE.Matrix4().makeTranslation(HELMET.offset)); }
      const tilt = -lean * 0.035 + (mode === 'visor' ? HELMET.roll : 0); out.up.set(Math.sin(tilt), Math.cos(tilt), 0).transformDirection(m);
    } else {
      out.up.set(noise(t * 11, 31) * 0.004 * shake, 1, 0).transformDirection(m);
      const lens = TCAMS[this.sampler.race.drivers[i].team] ?? TCAM, own = car?.tcamLens;
      // A model with its own lens data is used as it is; the solved offsets below only serve models without it.
      v.copy(lens.offset); if (own) v.set(0, 0, 0);
      pitch = mode === 'tcam' ? lens.pitch : mode === 'rear' ? -0.09 : -0.012; out.fov = mode === 'tcam' ? lens.fov : mode === 'nose' ? 62 : 60;
      if (mode === 'tcam') { m.multiply(new THREE.Matrix4().makeTranslation(v)); yaw = own ? own.yaw : lens.yaw; if (own) { pitch = own.pitch; out.fov = own.fov; } out.near = 0.12; }
      if (mode === 'nose') out.near = 0.05;
    }
    yaw += this.peek.yaw; pitch += this.peek.pitch + noise(t * 15, 23) * 0.0011 * shake; yaw += noise(t * 12, 24) * 0.0008 * shake;
    if (mode === 'rear') yaw += Math.PI;
    out.pos.setFromMatrixPosition(m);
    f.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).transformDirection(m);
    out.look.copy(out.pos).addScaledVector(f, 10);
    return out;
  }

  /**
   * The race helicopter: about 330 m away, high up, with a long lens (tsn 0084, 0169, 0697, 0815, 0819), flying along with the car and turning only slowly.
   * `across` is the width of the picture in metres at the car.
   */
  private heli(i: number, t: number, across: number, out: Shot, leg: (typeof HELI_LEGS)[number] | null = null): Shot {
    // Which side of the cars it flies on comes from the lap; ten seconds of it at once, so it swings round calmly.
    const n = HELI_SIDE.length, L = this.track.length; let x = 0, y = 0, z = 0, e = 0, o = 0; const M = 13;
    for (let k = 0; k < M; k++) {
      const p = this.sampler.pose(i, t - 5 + (10 * k) / (M - 1), this.q); x += p.x / M; y += p.y / M; z += p.z / M; this.track.locate(p.x, p.z, this.at);
      const u = (this.at.s / L) * n - 0.5, a = Math.floor(u), side = leg ? lerp(leg.side[0], leg.side[1], clamp((this.at.s - leg.from) / (leg.to - leg.from), 0, 1)) : lerp(HELI_SIDE[(a + n) % n], HELI_SIDE[(a + 1) % n], u - a);
      const w = THREE.MathUtils.degToRad(side); e += Math.sin(w) / M; o += Math.cos(w) / M;
    }
    const a = Math.atan2(e, o) + 0.05 * Math.sin(t * 0.045 + i), r = leg?.r ?? 190, h = (leg?.h ?? 265) + 6 * Math.sin(t * 0.031 + 1), { x: bx, y: by, z: bz } = this.smoothPose(i, t, -0.5, 0.7, 5, this.sp);
    if (leg) {
      // Wide enough for the nearest rival: 157 m of road in tsn 0169, 200 m in 0084 where the second car is 120 m behind.
      let gap = 999; for (let j = 0; j < this.sampler.count; j++) { if (j === i) continue; const c = this.sampler.pose(j, t, this.q); if (c.flags & 4 && !(c.flags & 1)) gap = Math.min(gap, Math.hypot(c.x - bx, c.z - bz)); }
      across = clamp(gap / 0.62, across, across * 1.3);
    }
    // It looks at the group, not at one car (tsn 0752, 0815): the middle of everybody near, with the followed car always well inside the picture.
    let gx = 0, gz = 0, all = 1;
    for (let j = 0; j < this.sampler.count; j++) {
      if (j === i) continue; const c = this.sampler.pose(j, t, this.q); if (!(c.flags & 4) || c.flags & 1 || Math.hypot(c.x - bx, c.z - bz) > across * 1.2) continue;
      const g = this.smoothPose(j, t, -0.5, 0.7, 5, this.gp), dx = g.x - bx, dz = g.z - bz, w = smooth(across * 0.85, across * 0.35, Math.hypot(dx, dz)); gx += dx * w; gz += dz * w; all += w;
    }
    gx /= all; gz /= all; const far = Math.max(1, Math.hypot(gx, gz) / (across * 0.2)); gx /= far; gz /= far;
    out.pos.set(x + Math.sin(a) * r + noise(t * 0.35, 8) * 0.8, y + h + noise(t * 0.3, 9) * 0.6, z + Math.cos(a) * r); out.look.set(bx + gx + noise(t * 0.5, 11) * 1.4, by, bz + gz + noise(t * 0.45, 12) * 1.4);
    out.fov = 2 * THREE.MathUtils.radToDeg(Math.atan((across / this.aspect) * 0.5 / out.pos.distanceTo(out.look))); out.near = 2; return out;
  }

  /** A camera whose whole picture was solved: held almost still, turning only when the car leaves its middle. */
  private hold(cam: TvCamera, x: number, y: number, z: number, side: number, up: number, out: Shot): Shot {
    const r = Math.PI / 180, [yaw, pitch, roll, fov] = cam.held!, dx = x - cam.x, dz = z - cam.z, off = wrapAngle(Math.atan2(dx, dz) - yaw * r), rise = Math.atan2(y - cam.y, Math.hypot(dx, dz)) - pitch * r;
    const a = yaw * r + off - clamp(off, -side, side), b = pitch * r + rise - clamp(rise, -up, up);
    out.pos.set(cam.x, cam.y, cam.z); out.look.set(cam.x + Math.sin(a) * Math.cos(b) * 90, cam.y + Math.sin(b) * 90, cam.z + Math.cos(a) * Math.cos(b) * 90);
    out.up.set(-Math.cos(a) * Math.sin(roll * r), Math.cos(roll * r), Math.sin(a) * Math.sin(roll * r)); out.fov = fov; return out;
  }

  private tvShot(i: number, t: number, c: CarPose, out: Shot): Shot {
    const tr = this.track; this.track.locate(c.x, c.z, this.at); const s = this.at.s, fx = Math.sin(c.yaw), fz = Math.cos(c.yaw);
    out.attached = false; out.near = 0.4;
    // The lights and the launch: the lens before turn 1 holds the whole grid (tsn 0040 to 0051), whichever car is followed.
    if (t < 4 && Math.abs(tr.delta(this.pole, s)) < 330) {
      const cam = this.tv[this.camera('start')], g = tr.at(this.pole + smooth(0.5, 5.5, t) * 74, this.tp);
      out.cut = 'tv:0:grid'; return this.hold(cam, g.x, g.y + 0.6, g.z, 0.05, 0.09, out);
    }
    if (c.flags & 1) {
      // Pit lane: the high camera over the end of the straight looks down the whole lane; at the box one stands in front of the crew.
      const box = this.track.data.pit.boxes.find((b) => b.team === this.sampler.race.drivers[i].team), near = box ? Math.hypot(box.x - c.x, box.z - c.z) : 999;
      const bx = box ? Math.sin(box.yaw) : 0, bz = box ? Math.cos(box.yaw) : 0;
      // Once the car has pulled away past this camera the high one takes over.
      if (box && near < 32 && (c.x - box.x) * bx + (c.z - box.z) * bz < 3.5) {
        out.pos.set(box.x + bx * 9.5 + bz * -3.4, box.y + 2.3, box.z + bz * 9.5 - bx * -3.4); out.look.set(c.x, c.y + 0.5, c.z);
        out.fov = clamp(2 * THREE.MathUtils.radToDeg(Math.atan(4.2 / Math.max(3, out.pos.distanceTo(out.look)))), 10, 48); out.cut = 'tv:box'; return out;
      }
      // The way in and the way out belong to the cameras of turns 17 and 1. Between them one lens above the way in looks after the car, and one
      // low at the way out looks up the lane.
      const u = tr.delta(0, s);
      if (u > -76 && u < 318) {
        const into = u < 2, [ps, pd, ph] = into ? PIT_IN : PIT_OUT, q = tr.at(ps, this.tp); out.pos.set(q.x + q.lx * pd, q.y + ph, q.z + q.lz * pd);
        const d = Math.hypot(c.x - out.pos.x, c.z - out.pos.z), across = clamp(d * 0.36, 8, into ? 24 : 17);
        out.look.set(c.x + fx * 0.8, c.y + 0.7, c.z + fz * 0.8); out.fov = clamp(2 * THREE.MathUtils.radToDeg(Math.atan(across / this.aspect / 2 / Math.max(3, d))), 3, 46); out.cut = into ? 'tv:pitin' : 'tv:pitout'; return out;
      }
    }
    const gone = this.travelled(i, t, s) - SPLIT, lap = Math.floor(gone / tr.length), along = gone - lap * tr.length, legs = this.plan(i, lap); let leg = legs[0];
    for (const l of legs) if (l.from <= along) leg = l;
    if (leg.as === 'heli') { const way = HELI_LEGS.find((l) => s < l.to + 200) ?? HELI_LEGS[0]; this.heli(i, t, way.across, out, way); out.cut = `tv:heli:${lap}`; out.as = 'heli'; return out; }
    if (leg.as === 'tcam') { this.onboard('tcam', leg.who, t, this.cars?.(leg.who) ?? null, out); out.attached = true; out.as = 'tcam'; out.who = leg.who; out.cut = `tv:on:${leg.who}:${lap}`; return out; }
    const k = leg.cam, cam = this.tv[k]; out.cut = `tv:${k}:${lap}`;
    if (cam.id === 't1high') return this.hold(cam, c.x, c.y + 0.5, c.z, 0.2, 0.1, out);
    out.pos.set(cam.x, cam.y, cam.z);
    const nx = c.x + fx * 0.3, nz = c.z + fz * 0.3, dx = nx - cam.x, dz = nz - cam.z, flat = Math.max(3, Math.hypot(dx, dz)), ux = dx / flat, uz = dz / flat, drop = cam.y - c.y - 0.5;
    // The followed car is the picture. Rivals widen it only while they fit beside it; one that comes too close to the lens or slides too far out is let go.
    // All measured in metres on a plane through the followed car: right of it (x) and below it (y).
    const size = (yaw: number, d: number) => (Math.abs(Math.sin(yaw) * uz - Math.cos(yaw) * ux) * 2.8 + Math.abs(Math.sin(yaw) * ux + Math.cos(yaw) * uz) * 1.0) * (flat / d), own = size(c.yaw, flat);
    let F = cam.zoom.at(tr.delta(cam.zoom.start, s)) * lerp(0.93, 1.1, hash(lap, k, 3)), lo = -own, hi = own, under = 0, over = 0, close = 0; const H = F / this.aspect;
    // Near the lens the whip goes with one car only: the others lose their say while it comes closer.
    const calm = smooth(12, 62, flat);
    for (let j = 0; j < this.sampler.count; j++) {
      if (j === i) continue; const o = this.sampler.pose(j, t, this.q); if (!(o.flags & 4) || o.flags & 1) continue;
      const gap = Math.hypot(o.x - nx, o.z - nz); if (gap > 48) continue; close = Math.max(close, smooth(34, 12, gap));
      const rx = o.x - cam.x, rz = o.z - cam.z, d = rx * ux + rz * uz; if (d < 5) continue;
      const x = ((rx * -uz + rz * ux) / d) * flat, y = drop * (flat / d - 1), half = size(o.yaw, d);
      const inc = calm * smooth(48, 26, gap) * smooth(F * 1.15, F * 0.75, Math.abs(x) + half) * smooth(H * 0.75, H * 0.4, Math.abs(y)) * smooth(2.4, 1.7, flat / d);
      lo = Math.min(lo, lerp(-own, x - half, inc)); hi = Math.max(hi, lerp(own, x + half, inc)); under = Math.max(under, y * inc); over = Math.min(over, y * inc);
    }
    // A car on its way into the pits is shown wider (tsn 0435: 35 % of the picture, against 57 % in 0481 for a car that stays out).
    const stop = this.sampler.race.pits.find((p) => p.driver === this.sampler.race.drivers[i].number && t > p.tIn - 4 && t < p.tIn + 1); if (stop) F *= 1 + 0.9 * smooth(stop.tIn - 3.4, stop.tIn - 1.6, t);
    // Tighter while two cars fight.
    F *= 1 - 0.1 * close;
    const wide = clamp(Math.max((hi - lo) * 1.12, (under - over + 2.2) * 1.25 * this.aspect), Math.max(F, own * 2.12), F * 1.3), high = wide / this.aspect;
    const aim = clamp((lo + hi) / 2, -0.17 * wide, 0.17 * wide), sink = clamp((under + over) / 2, -0.16 * high, 0.16 * high);
    // The operator is good, not perfect: the aim drifts slightly, and in the whip as the car passes it runs a little ahead of the car or behind it.
    const wob = wide * 0.02, cross = fx * -uz + fz * ux, rate = (Math.abs(cross) * c.speed) / 3.6 / flat, slip = (hash(lap, k, 7) * 2 - 1) * 0.07 * wide * smooth(0.5, 2.5, rate) * Math.sign(cross), aside = aim + slip;
    out.look.set(nx - uz * aside + noise(t * 0.9, k) * wob, c.y + 0.6 - sink + noise(t * 1.1, k + 9) * wob * 0.6, nz + ux * aside + noise(t * 0.8, k + 5) * wob);
    out.fov = clamp(2 * THREE.MathUtils.radToDeg(Math.atan(high * 0.5 / Math.hypot(flat, drop))), 0.42, cam.widest); if (flat > 60) out.near = 1;
    if (cam.sphere && s > 2040 && s < 2300) {
      // The cars go round the corner, the lens opens and turns a little towards the Sphere, until it stands whole over the road (tsn 0462 and 0520: 61 and 64 degrees).
      const half = Math.tan(THREE.MathUtils.degToRad(out.fov / 2)), open = smooth(2040, 2060, s), way = Math.atan2(ux, uz), side = Math.atan(0.28 * half * this.aspect);
      const a = way + clamp(wrapAngle(Math.atan2(SPHERE[0] - cam.x, SPHERE[2] - cam.z) - way), -side, side) * open, l = Math.hypot(flat, drop), rise = -drop / flat + 0.3 * half * open;
      out.look.set(cam.x + Math.sin(a) * l, cam.y + rise * l, cam.z + Math.cos(a) * l);
    }
    return out;
  }
}
