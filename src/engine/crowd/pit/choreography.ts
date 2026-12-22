/**
 * Who stands where and when. Positions are metres in the frame of the standing car: f forward, l to its left (the garage side), h = heading
 * (0 = looking the way the car points, +90 degrees = towards the garage). Every person is a list of stays; between two stays they walk or run.
 * Roles and order follow 2026 race footage (tsn_extended, radio_rewind); exact positions are estimated from it.
 */
import type { CarPose, Telemetry } from '../../../data/telemetry';
import type { Compound, RaceMeta, TeamId, TrackData } from '../../../types';
import { hash, idle, loop as loopRow, ramp, wrap, HABITS, type ClipName, type Clips, type Habit } from '../staff/acts';
import type { Frame, Stop } from './schedule';
import { untangle } from './untangle';

export type Role = 'gun' | 'off' | 'on' | 'jackFront' | 'jackRear' | 'wing' | 'steady' | 'control' | 'spareJack' | 'engineer';
export interface Stay { t0: number; t1: number; x: number; y: number; z: number; yaw: number; clip: ClipName; /** the way here is walked with a wheel in the hands */ carry: boolean; /** waiting: what the person does changes now and then */ habit?: Habit; /** waiting for a car: the heading up the pit lane, where it will come from */ lane?: number;
  /** the way here swings this far to the left, metres, so that people walk round each other */ bow?: number; /** a wheel changes hands at a fixed time here: do not move this in time */ tied?: boolean; /** turn this way round (+1 left, -1 right) on the way here, to keep a wheel clear of others */ spin?: number; /** this wheel is put away on arrival */ ends?: LooseWheel }
export interface Actor { role: Role; slot: number; stays: Stay[]; phase: number; seed: number; /** folding chair in the garage front */ chair: Frame | null; /** where the person is now; filled by the renderer each frame */ pose: ActorPose }
/** A wheel that is not on a car: in somebody's hands, on the hub for the hand-over, or lying on the ground. */
export interface WheelPhase { t: number; hand?: Actor; at?: { x: number; y: number; z: number; yaw: number; tilt: number } }
export interface LooseWheel { compound: Compound; rear: boolean; phases: WheelPhase[]; end: number }
export interface Crew { team: TeamId; box: Frame; actors: Actor[]; wheels: LooseWheel[]; stops: Stop[]; busy: [number, number][] }

export const HUB = { f: [1.7, 1.7, -1.7, -1.7], side: [1, -1, 1, -1], l: [.77, .77, .735, .735], r: [.3525, .3525, .355, .355] } as const;
export const LIFT = .11;
/** The crew stands ready this long before the car stops (race footage: Ferrari, 11 s before Leclerc, everybody in place). */
const READY = 15.5;
/** Stops of one team closer together than this share one outing of the crew. */
const TOGETHER = 55;
const DEG = Math.PI / 180;

export const place = (q: Frame, f: number, l: number, h: number) => { const s = Math.sin(q.yaw), c = Math.cos(q.yaw); return { x: q.x + f * s + l * c, y: q.y, z: q.z + f * c - l * s, yaw: q.yaw + h }; };
const towards = (f: number, l: number, f1: number, l1: number) => Math.atan2(l1 - l, f1 - f);

class Plan {
  constructor(readonly a: Actor, private readonly rise: (leave: number) => void = () => {}) {}
  get last() { return this.a.stays[this.a.stays.length - 1]; }
  /** Be at this place from t0 to t1. A stay that runs into this one is cut early enough to get here at a brisk walk. */
  stay(t0: number, t1: number, q: Frame, f: number, l: number, h: number, clip: ClipName, carry = false) {
    const p = this.last, to = place(q, f, l, h); const need = p ? Math.max(.06, Math.hypot(to.x - p.x, to.z - p.z) / 2.4) : 0; if (p && p.t1 > t0 - need) p.t1 = Math.max(p.t0, t0 - need); const s = Math.max(t0, p ? p.t1 + .05 : t0);
    this.a.stays.push({ t0: s, t1: Math.max(s, t1), ...to, clip, carry }); return this;
  }
  /** The last stay is a wait for the car: change of poses, eyes up the pit lane. */
  wait(q: Frame, f: number, l: number, habit?: Habit) { this.last.lane = q.yaw + towards(f, l, -34, -4.6); if (habit) this.last.habit = habit; return this; }
  /** Walk so that the place is reached at the given time. */
  arrive(at: number, pace: number, q: Frame, f: number, l: number, h: number, clip: ClipName, until: number, carry = false) { const p = this.last, to = place(q, f, l, h); return this.walk(at - Math.max(.35, Math.hypot(to.x - p.x, to.z - p.z) / pace), pace, q, f, l, h, clip, until, carry); }
  /** Walk to a place at the given pace and return the arrival time. */
  walk(leave: number, pace: number, q: Frame, f: number, l: number, h: number, clip: ClipName, until: number, carry = false) {
    this.rise(leave); const p = this.last; const to = place(q, f, l, h); const start = Math.max(p.t0, leave); p.t1 = start; const arrive = start + Math.max(.35, Math.hypot(to.x - p.x, to.z - p.z) / pace);
    this.a.stays.push({ t0: arrive, t1: Math.max(arrive, until), ...to, clip, carry }); return arrive;
  }
}

/** Where each person of a crew works, in the order they are created: f along the car, side (+1 garage, -1 track, 0 middle). Decides their spot in the garage. */
const WORK: [number, number][] = [[1.7, 1], [1.1, 1], [2.3, 1], [1.7, -1], [1.1, -1], [2.3, -1], [-1.7, 1], [-1.1, 1], [-2.3, 1], [-1.7, -1], [-1.1, -1], [-2.3, -1], [3.75, 0], [-3, 1], [3.3, 1], [3.3, -1], [-.2, 1], [-.2, -1], [4.4, 1], [5.2, 1], [-4.8, 1]];
/** Rank along the garage, so that the ways to and from the car run side by side and do not cross. */
const RANK = WORK.map((w, i) => WORK.filter((v, j) => v[0] < w[0] || (v[0] === w[0] && (v[1] < w[1] || (v[1] === w[1] && j < i)))).length);

/** Other teams' cars that come close to this box while the crew is out. */
export interface Pass { /** time, f, l */ way: [number, number, number][] }
function passing(crew: Crew, race: RaceMeta, telemetry: Telemetry): Pass[] {
  const p: CarPose = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 }, b = crew.box, s = Math.sin(b.yaw), c = Math.cos(b.yaw); const out: Pass[] = [];
  for (const [t0, t1] of crew.busy) race.drivers.forEach((d, i) => {
    if (d.team === crew.team) return; const way: [number, number, number][] = [];
    for (let t = t0; t < t1; t += .1) { telemetry.pose(i, t, p); if (Math.abs(p.x - b.x) + Math.abs(p.z - b.z) > 24) continue; const f = (p.x - b.x) * s + (p.z - b.z) * c, l = (p.x - b.x) * c - (p.z - b.z) * s; if (Math.abs(f) < 9 && l > -4.3) way.push([t, f, l]); }
    if (way.length) out.push({ way });
  });
  return out.sort((x, y) => x.way[0][0] - y.way[0][0]);
}
/** People step in towards the empty box when somebody else's car squeezes past, and back again afterwards. */
function stepAside(crew: Crew, cars: Pass[]) {
  const b = crew.box, s = Math.sin(b.yaw), c = Math.cos(b.yaw), local = (x: number, z: number) => [(x - b.x) * s + (z - b.z) * c, (x - b.x) * c - (z - b.z) * s];
  for (const { way } of cars) {
    for (const a of crew.actors) for (let k = 1; k < a.stays.length; k++) {
      const y = a.stays[k], [f, l] = local(y.x, y.z); let a0 = Infinity, a1 = -Infinity, edge = -Infinity;
      for (const w of way) if (Math.abs(w[1] - f) < 3.6 && w[2] + 1.3 > l && w[2] - 1.4 < l && w[0] > y.t0 - .3 && w[0] < y.t1 + .3) { a0 = Math.min(a0, w[0]); a1 = Math.max(a1, w[0]); edge = Math.max(edge, w[2] + 1.0); }
      const n = a.stays[k + 1]; if (n && a1 + .9 > y.t1 && Math.hypot(n.x - y.x, n.z - y.z) < .3 && n.t1 > a1 + 1.5) { y.t1 = a1 + 1; n.t0 = a1 + 1.1; }
      if (a0 === Infinity || a0 - .9 < y.t0 || a1 + .9 > y.t1) continue; const held = y.clip === 'grab' && y.carry, to = edge + .5 + .16 * (crew.actors.indexOf(a) % 7) - l;
      a.stays.splice(k, 1, { ...y, t1: a0 - .8 }, { ...y, t0: a0 - .1, t1: a1 + .1, x: y.x + to * c, z: y.z - to * s, clip: held ? 'grab' : 'standB' }, { ...y, t0: a1 + .8 }); k += 2;
    }
  }
}

export function buildCrews(track: TrackData, stops: Stop[], race: RaceMeta, telemetry: Telemetry): Crew[] {
  return track.pit.boxes.map((b, bi) => {
    const box: Frame = { x: b.x, y: b.y, z: b.z, yaw: b.yaw }; const mine = stops.filter((s) => s.team === b.team); const sessions: Stop[][] = [];
    for (const s of mine) { const g = sessions[sessions.length - 1]; if (g && s.from - g[g.length - 1].to < TOGETHER) g.push(s); else sessions.push([s]); }
    const crew: Crew = { team: b.team, box, actors: [], wheels: [], stops: mine, busy: sessions.map((g) => [g[0].from - 40, g[g.length - 1].to + 26]) }; const cars = passing(crew, race, telemetry);
    let n = 0; const make = (role: Role, slot = 0) => {
      const k = n++, seed = bi * 31 + k; const a: Actor = { role, slot, stays: [], phase: hash(seed * 3.7), seed, chair: null, pose: actorPose() }; const r = hash(seed * 9.1);
      // Waiting between stops: on folding chairs and standing in the garage front, looking out; some talk to the person beside them.
      const rank = RANK[k] ?? 0, side = WORK[k]?.[1] ?? 0, row = rank % 3, outside = role === 'engineer' || role === 'control', sits = !outside && row !== 2 && (row === 0 || r < .55);
      const f = role === 'engineer' ? 6.3 : role === 'control' ? -5.7 : (rank - 10) * .60 + (hash(seed * 4.7) - .5) * .2, l = role === 'engineer' ? 6.15 : role === 'control' ? 6.3 : (row === 0 ? 7.95 : row === 1 ? 8.75 : 9.65) + hash(seed * 5.3) * .25;
      const h = -90 * DEG + (row === 2 ? (rank % 2 ? 1 : -1) * (.25 + .6 * r) : (r - .5) * .5) + (role === 'engineer' ? .5 : 0), habit: Habit = outside ? 'outside' : sits ? 'sit' : 'stand', clip = HABITS[habit][0];
      if (sits) { const c = place(box, f + .20 * Math.cos(h) * -1, l - .20 * Math.sin(h), h); a.chair = { x: c.x, y: c.y, z: c.z, yaw: c.yaw }; }
      a.stays.push({ t0: -1e9, t1: 1e9, ...place(box, f, l, h), clip, carry: false, habit }); crew.actors.push(a);
      /** Sitting people get up a little before they leave, and stand for a moment before they sit down again. */
      const rise = (leave: number) => { if (!sits) return; const p = a.stays[a.stays.length - 1], up = Math.max(p.t0 + 2, leave - 3.5 - 6 * hash(seed * 6.1)); if (!p.habit || up > leave - .9) return; p.t1 = up; a.stays.push({ t0: up + .95, t1: leave, ...place(box, f + .22 * Math.cos(h), l + .22 * Math.sin(h), h), clip: 'standB', carry: false }); };
      const plan = new Plan(a, rise);
      return { a, r, side, plan, goHome: (leave: number, pace: number, carry = false) => {
        if (!sits) { const t = plan.walk(leave, pace, box, f, l, h, clip, 1e9, carry); plan.last.habit = habit; return t; }
        const t = plan.walk(leave, pace, box, f + .22 * Math.cos(h), l + .22 * Math.sin(h), h, 'standB', 0, carry); plan.last.t1 = t + 1 + 3 * r; a.stays.push({ t0: t + 2 + 3 * r, t1: 1e9, ...place(box, f, l, h), clip, carry: false, habit }); return t;
      } };
    };
    type Man = ReturnType<typeof make>;
    const guns: Man[] = [], offs: Man[] = [], ons: Man[] = []; for (let c = 0; c < 4; c++) { guns.push(make('gun', c)); offs.push(make('off', c)); ons.push(make('on', c)); }
    const jackF = make('jackFront'), jackR = make('jackRear'), wings = [make('wing', 0), make('wing', 1)], steadies = [make('steady', 0), make('steady', 1)], control = make('control'), spareF = make('spareJack', 0), spareR = make('spareJack', 1); make('engineer');

    for (const g of sessions) {
      const first = g[0], end = g[g.length - 1].to; let home0 = end + 2.4; for (const w of cars) { const a = w.way[0][0], b = w.way[w.way.length - 1][0]; if (a < home0 + 6 && b > home0 - .5) home0 = b + .4; } // let passing cars go first
      /* The far side is there first and comes back last. */ const there = (m: Man) => first.from - READY - 2.2 * m.r - 1.1 * (1 - m.side), back = (m: Man) => home0 + 1.2 * m.r + 1.3 * (1 - m.side);
      for (let c = 0; c < 4; c++) {
        const f0 = HUB.f[c], sd = HUB.side[c], face = -90 * sd * DEG, away = 90 * sd * DEG; const dOff = c < 2 ? -1 : 1; const gun = guns[c], off = offs[c], on = ons[c];
        const offF = f0 + dOff * .62, onF = f0 - dOff * .62; const slot = offF, stashF = onF, lie = 2.52;
        const hub = (s: Stop, t: number) => { const p = place(s.frame, f0, sd * HUB.l[c], face); return { ...p, y: s.frame.y + HUB.r[c] + LIFT * (t > s.up[1] ? 1 : 0), tilt: 0 }; };

        // Wheel gun
        /** Turned half towards the pit entry and a step back from the box while nothing is there yet. */
        const ajar = (m: Man, f: number, l: number, h: number) => h + wrap(towards(f, l, -34, -4.6) - h) * (.35 + .4 * m.r), kneel = (m: Man) => 5 + 3 * m.r;
        const gf = f0 + (gun.r - .5) * .3, gl = sd * (2.1 + .25 * gun.r); gun.plan.arrive(there(gun), 1.7, first.frame, gf, gl, ajar(gun, gf, gl, face), 'standB', first.from - kneel(gun) - 1); gun.plan.wait(first.frame, gf, gl, 'armed');
        // Second wheel set is brought out by the wheel-off man before the first car comes; one set waits, the next is in the hands of the wheel-on man.
        const sets = g.map((s) => ({ s, fresh: { compound: s.after, rear: c > 1, phases: [], end: s.corners[c].on } as LooseWheel, old: { compound: s.before, rear: c > 1, phases: [], end: 0 } as LooseWheel }));
        const set = on.plan.arrive(there(on), 1.5, first.frame, onF, sd * 1.95, face, 'grab', 0, true), low = first.from - 4 - 2.5 * on.r; on.plan.last.tied = true; sets[0].fresh.phases.push({ t: on.a.stays[on.a.stays.length - 2].t1, hand: on.a });
        /** A long wait with a new wheel: it stands on the ground against the legs. A few keep both hands on it all the time. */
        const upright = (wheel: LooseWheel, q: Frame, t0: number, t1: number) => {
          const p = on.plan.last; p.t1 = t1 - .9; if (on.r < .3 || t1 - t0 < 5) return; p.t1 = t0 + .7;
          on.plan.stay(t0 + 1.6, t1 - .9, q, onF, sd * 1.95, face, 'standB').wait(q, onF, sd * 1.95, 'armed'); wheel.phases.push({ t: t0 + .6, at: { ...place(q, onF, sd * (1.95 - REACH), face), y: q.y + HUB.r[c] + .005, tilt: 0 } }, { t: t1 + .1, hand: on.a });
        };
        upright(sets[0].fresh, first.frame, set, low);
        if (g.length > 1) {
          const down = off.plan.arrive(there(off) - 3, 1.6, first.frame, stashF, sd * (lie - .42), away, 'grab', 0, true); off.plan.last.t1 = down + .8; off.plan.last.tied = true;
          sets[1].fresh.phases.push({ t: off.a.stays[off.a.stays.length - 2].t1, hand: off.a }, { t: down + .4, at: { ...place(first.frame, stashF, sd * lie, away), y: first.frame.y + .19, tilt: 1 } });
          off.plan.walk(down + .8, 1.5, first.frame, offF, sd * 1.95, ajar(off, offF, sd * 1.95, face), 'standB', first.from - 4);
        } else off.plan.arrive(there(off), 1.7, first.frame, offF, sd * (2.0 + .3 * off.r), ajar(off, offF, sd * 2, face), 'standB', first.from - 4);
        off.plan.wait(first.frame, offF, sd * 2, 'ready');

        sets.forEach(({ s, fresh, old }, k) => {
          const q = s.frame, K = s.corners[c], next = g[k + 1], before = k ? g[k - 1].to : -Infinity; const until = next ? next.work : end + 60;
          gun.plan.stay(Math.max(s.from - kneel(gun), before + 2.1), s.work + .02, q, f0, sd * 1.75, face, 'gunBack').stay(s.work + .1, K.off - .04, q, f0, sd * 1.69, face, 'gun').stay(K.off + .08, K.on - .06, q, f0, sd * 1.78, face, 'gunBack')
            .stay(K.on + .04, K.done - .02, q, f0, sd * 1.69, face, 'gun').stay(K.done + .12, s.to + .9, q, f0, sd * 1.75, face, 'gunDone').stay(s.to + 1.3, until, q, f0, sd * 1.75, face, 'gunBack');
          if (next && next.from - s.to > 18) { gun.plan.last.t1 = s.to + 2; gun.plan.stay(s.to + 3, next.from - kneel(gun) - 1, next.frame, gf, gl, ajar(gun, gf, gl, face), 'standB').wait(next.frame, gf, gl, 'armed'); }

          const pullF = f0 + dOff * .5, pushF = f0 - dOff * .5, l1 = 1.27;
          off.plan.stay(Math.max(s.from - 3 - off.r, before + 2), s.work + .06, q, offF, sd * 1.95, face, 'grab').stay(s.work + .28, K.off + .04, q, pullF, sd * l1, towards(pullF, sd * l1, f0, sd * .85), 'grab')
            .stay(K.off + .85, K.off + 1.3, q, slot, sd * (lie - .42), away, 'grab', true); off.plan.last.spin = sd * dOff; off.plan.stay(K.off + 2, until, q, slot, sd * 1.95, face, 'standB'); if (next && next.from - s.to > 9) off.plan.wait(q, slot, sd * 1.95, 'ready');
          old.phases.push({ t: K.off, at: hub(s, K.off) }, { t: K.off + .01, hand: off.a }, { t: K.off + 1.02, at: { ...place(q, slot, sd * lie, away), y: q.y + .19 + .38 * k, tilt: 1 } });

          if (!k) on.plan.stay(low, K.off - .02, q, onF, sd * 1.95, face, 'grab'); on.plan.stay(K.off + .34, K.on + .08, q, pushF, sd * l1, towards(pushF, sd * l1, f0, sd * .85), 'grab', true).stay(K.on + .55, Math.min(until, s.to + .5), q, onF, sd * 1.95, face, 'standB');
          fresh.phases.push({ t: K.on - .2, at: hub(s, K.on) });
          if (next) { // fetch the second set
            on.plan.stay(s.to + 1.1, s.to + 1.5, q, stashF, sd * (lie - .42), away, 'grab'); sets[k + 1].fresh.phases.push({ t: s.to + 1.25, hand: on.a });
            const t0 = Math.min(next.corners[c].off - .2, s.to + 2.3), again = next.from - 4 - 2.5 * on.r; on.plan.stay(t0, next.corners[c].off - .02, next.frame, onF, sd * 1.95, face, 'grab', true); on.plan.last.tied = true;
            if (again - t0 > 6) { upright(sets[k + 1].fresh, next.frame, t0, again); on.plan.stay(again, next.corners[c].off - .02, next.frame, onF, sd * 1.95, face, 'grab'); }
          }
        });
        // Tidy up: the old wheels go back to the garage in somebody's arms.
        gun.goHome(back(gun), 1.7);
        sets.forEach(({ s, old }, k) => {
          const m = k === sets.length - 1 ? off : on, t = back(m) + (m === on ? 2.2 : 0); const at = m.plan.walk(t, 1.5, s.frame, slot, sd * (lie - .42), away, 'grab', 0); m.plan.last.t1 = at + .7; m.plan.last.tied = true;
          old.phases.push({ t: at + .4, hand: m.a }); old.end = m.goHome(at + .7, 1.4, true); for (const y of m.a.stays) if (Math.abs(y.t0 - old.end) < .01) y.ends = old;
        });
        if (sets.length === 1) on.goHome(back(on), 1.6);
        crew.wheels.push(...sets.flatMap((x) => [x.fresh, x.old]));
      }

      const F = first.frame, H = 180 * DEG;
      jackF.plan.arrive(there(jackF), 1.6, F, 3.75, 0, H, 'jackUp', first.work); jackF.plan.wait(F, 3.75, 0); jackR.plan.arrive(there(jackR), 1.6, F, -3.0, 1.75, -130 * DEG, 'jackUp', first.from - 3); jackR.plan.wait(F, -3, 1.75);
      wings.forEach((w, i) => { const l = i ? -2.1 : 2.1; w.plan.arrive(there(w), 1.7, F, 3.3, l, (i ? 1 : -1) * (100 + 45 * w.r) * DEG, 'standB', first.from - 4.5); w.plan.wait(F, 3.3, l, 'ready'); });
      steadies.forEach((w, i) => { const l = i ? -2.15 : 2.15; w.plan.arrive(there(w), 1.7, F, -.2, l, (i ? 1 : -1) * (100 + 45 * w.r) * DEG, 'standB', first.from - 2.5); w.plan.wait(F, -.2, l, 'ready'); });
      control.plan.arrive(there(control), 1.6, F, 4.4, 2.7, -150 * DEG, 'standB', end); control.plan.wait(F, 4.4, 2.7, 'ready'); spareF.plan.arrive(there(spareF), 1.6, F, 5.2, 2.1, -140 * DEG, 'jackUp', end); spareF.plan.wait(F, 5.2, 2.1); spareR.plan.arrive(there(spareR), 1.6, F, -4.8, 2.2, -110 * DEG, 'jackUp', end); spareR.plan.wait(F, -4.8, 2.2);
      g.forEach((s, k) => {
        const q = s.frame, next = g[k + 1], w = s.work, before = k ? g[k - 1].to : -Infinity;
        jackF.plan.stay(s.from - (k ? .5 : 1.5), w + .06, q, 3.75, 0, H, 'jackUp').stay(w + .2, s.to - .46, q, 3.75, 0, H, 'jackDown').stay(s.to - .02, next ? Math.max(s.to + 1.4, next.from - 1.7) : end + 60, q, 3.95, 1.65, -145 * DEG, 'jackUp');
        const jh = towards(-2.95, .8, -2.35, 0);
        jackR.plan.stay(Math.max(s.from - 2, before + 1.2), s.from - .15, q, -3.0, 1.75, -90 * DEG, 'jackUp').stay(s.from + .1, w + .04, q, -2.95, .8, jh, 'jackUp').stay(w + .18, s.to - .44, q, -2.95, .8, jh, 'jackDown').stay(s.to - .2, s.to - .02, q, -2.95, .8, jh, 'jackUp').stay(s.to + .32, next ? next.from : end + 60, q, -3.0, 1.75, -90 * DEG, 'jackUp');
        wings.forEach((m, i) => { const sd = i ? -1 : 1, h = towards(2.95, sd * 1.2, 2.5, sd * .55), done = s.wing ? s.to - 1.3 : w + 1.25;
          m.plan.stay(Math.max(s.from - 3.5, before + 2), w + .05, q, 3.3, sd * 1.9, -90 * sd * DEG, 'wing').stay(w + .4, done, q, 2.95, sd * 1.2, h, 'wing').stay(done + .6, next ? next.from : end + 60, q, 3.3, sd * 1.9, -90 * sd * DEG, 'standB'); });
        steadies.forEach((m, i) => { const sd = i ? -1 : 1; m.plan.stay(Math.max(s.from - 1, before + 1.5), w, q, -.2, sd * 1.95, -90 * sd * DEG, 'standB').stay(w + .3, s.to - .5, q, -.2, sd * 1.45, -90 * sd * DEG, 'steady').stay(s.to - .1, next ? next.from : end + 60, q, -.2, sd * 1.95, -90 * sd * DEG, 'standB'); });
      });
      for (const m of [jackF, jackR, ...wings, ...steadies, control, spareF, spareR]) m.goHome(back(m), 1.6);
    }
    stepAside(crew, cars); untangle(crew, cars); return crew;
  });
}

// ---------------------------------------------------------------- evaluation

export interface ActorPose { x: number; y: number; z: number; yaw: number; rowA: number; rowB: number; blend: number; /** height of a held wheel's centre */ hand: number; /** where the eyes are, relative to the heading */ gaze: number }
export const actorPose = (): ActorPose => ({ x: 0, y: 0, z: 0, yaw: 0, rowA: 0, rowB: 0, blend: 0, hand: .8, gaze: 0 });
/** Metres covered in one cycle, from the foot paths in blender/env/crowd/pit_anim.py. */
const STRIDE = { walk: 1.13, run: 2.21, carry: .93 };
/** A held wheel is this far in front of a person. */
export const REACH = .42;
const handOf = (c: ClipName) => (c === 'grab' ? .41 : .80);

export function poseActor(a: Actor, t: number, clips: Clips, out: ActorPose): ActorPose {
  const s = a.stays; let lo = 0, hi = s.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (s[m].t0 <= t) lo = m; else hi = m - 1; }
  const A = s[lo], B = s[lo + 1]; const loop = (c: ClipName) => loopRow(clips, c, t, a.phase); out.gaze = 0;
  if (A.lane !== undefined && t < A.t1) { // most of the time up the pit lane, now and then at the box or at a colleague
    const k = t / (3.2 + 2 * a.phase) + a.phase * 9, n = Math.floor(k), at = (q: number) => (hash(a.seed + q * .61) < .72 ? 1 : .15 + .3 * hash(a.seed + q * .27)), look = at(n - 1) + (at(n) - at(n - 1)) * ramp((k - n) * 6);
    out.gaze = Math.max(-1.2, Math.min(1.2, wrap(A.lane - A.yaw))) * look * ramp(Math.min(t - A.t0, A.t1 - t) / .7);
  }
  if (!B || t <= A.t1) { out.x = A.x; out.y = A.y; out.z = A.z; out.yaw = A.yaw; if (A.habit) { idle(clips, A.habit, a.seed, a.phase, t, A.t0, A.t1, out); out.hand = .8; return out; } out.rowA = out.rowB = loop(A.clip); out.blend = 0; out.hand = handOf(A.clip); return out; }
  const time = B.t0 - A.t1, u = Math.min(1, (t - A.t1) / time), dx = B.x - A.x, dz = B.z - A.z, dist = Math.hypot(dx, dz), e = u + (ramp(u) - u) * .6;
  const bow = B.bow ?? 0, swing = bow ? bow * Math.sin(Math.PI * e) / dist : 0; out.x = A.x + dx * e + dz * swing; out.y = A.y + (B.y - A.y) * e; out.z = A.z + dz * e - dx * swing; let turn = wrap(B.yaw - A.yaw); if (B.spin && turn * B.spin < 0) turn += 2 * Math.PI * B.spin;
  if (dist < .3) { out.yaw = A.yaw + turn * ramp(u); out.rowA = loop(A.clip); out.rowB = loop(B.clip); out.blend = ramp(u); out.hand = handOf(A.clip) + (handOf(B.clip) - handOf(A.clip)) * out.blend; return out; }
  const gait = B.carry ? 'carry' : dist / time > 2.5 ? 'run' : 'walk', g = clips[gait], cycle = (dist * e) / STRIDE[gait] + a.phase, row = g.start + (cycle - Math.floor(cycle)) * g.frames;
  if (dist > 1.3) { const way = Math.atan2(dx, dz) + (bow ? Math.atan(bow * Math.PI * Math.cos(Math.PI * e) / dist) : 0), k = Math.min(.35, time * .3); const w0 = ramp((t - A.t1) / k), w1 = ramp((B.t0 - t) / k); out.yaw = w0 < 1 ? A.yaw + wrap(way - A.yaw) * w0 : B.yaw + wrap(way - B.yaw) * w1; } else out.yaw = A.yaw + turn * ramp(u);
  const b = Math.min(.2, time * .35), i = (t - A.t1) / b, o = (B.t0 - t) / b;
  if (i < o) { out.rowA = loop(A.clip); out.rowB = row; out.blend = ramp(i); out.hand = handOf(A.clip) + (.80 - handOf(A.clip)) * out.blend; } else { out.rowA = loop(B.clip); out.rowB = row; out.blend = ramp(o); out.hand = handOf(B.clip) + (.80 - handOf(B.clip)) * out.blend; }
  return out;
}

export interface WheelPose { x: number; y: number; z: number; yaw: number; tilt: number }
/** Where a loose wheel is, or false when it is not in the picture (on the car or put away). The people of the crew must have been posed for the same t. */
export function poseWheel(w: LooseWheel, t: number, out: WheelPose, tmp: WheelPose): boolean {
  const p = w.phases; if (!p.length || t < p[0].t || t >= w.end) return false; let k = p.length - 1; while (k > 0 && p[k].t > t) k--;
  const read = (q: WheelPhase, o: WheelPose) => { if (q.at) { o.x = q.at.x; o.y = q.at.y; o.z = q.at.z; o.yaw = q.at.yaw; o.tilt = q.at.tilt; } else { const h = q.hand!.pose; o.x = h.x + Math.sin(h.yaw) * REACH; o.y = h.y + h.hand; o.z = h.z + Math.cos(h.yaw) * REACH; o.yaw = h.yaw; o.tilt = 0; } return o; };
  read(p[k], out); const u = (t - p[k].t) / .2;
  if (k > 0 && u < 1) { read(p[k - 1], tmp); const e = 1 - ramp(u); out.x += (tmp.x - out.x) * e; out.y += (tmp.y - out.y) * e; out.z += (tmp.z - out.z) * e; out.yaw += wrap(tmp.yaw - out.yaw) * e; out.tilt += (tmp.tilt - out.tilt) * e; }
  return true;
}
