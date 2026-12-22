/** What people do while nothing special happens: they change what they are doing every few seconds. A pure function of time, so scrubbing works both ways. */

/** Clips of the male skeleton: the crowd's own ones, the pit stop poses and the staff poses (blender/env/crowd/people_anim.py, pit_anim.py, staff_anim.py). */
export const CLIPS = [
  'walk', 'run', 'carry', 'grab', 'gun', 'gunBack', 'gunDone', 'jackUp', 'jackDown', 'wing', 'steady',
  'standA', 'standB', 'standC', 'standDrink', 'behind', 'clap', 'sitA', 'sitB', 'sitC', 'sitPhone', 'leanRail', 'photo', 'point',
  'stoolWork', 'stoolRadio', 'stoolBack', 'talk', 'hips', 'radio', 'tripod', 'shoulder', 'lowLens', 'check', 'flagWave', 'flagRest', 'drive', 'leanWall',
] as const;
export type ClipName = (typeof CLIPS)[number];
export interface ClipRow { start: number; frames: number; seconds: number }
export type Clips = Record<ClipName, ClipRow>;
/** Two rows of the motion texture and how far to blend from the first to the second. */
export interface Rows { rowA: number; rowB: number; blend: number }

export type Habit = 'sit' | 'stand' | 'outside' | 'marshal' | 'official' | 'stool' | 'security' | 'wall' | 'driver' | 'ready' | 'armed';
/** The first clip is the resting one: people are back in it when they start to walk. Repeats make a clip more likely. */
export const HABITS: Record<Habit, ClipName[]> = {
  sit: ['sitA', 'sitC', 'sitA', 'sitB', 'sitC', 'sitB'],
  stand: ['standB', 'talk', 'standA', 'hips', 'standB', 'standC', 'behind', 'talk'],
  outside: ['standA', 'radio', 'standB', 'hips', 'talk', 'radio'],
  marshal: ['standA', 'behind', 'standB', 'hips', 'standA', 'talk', 'radio', 'behind'],
  official: ['standB', 'radio', 'standA', 'talk', 'behind', 'radio'],
  stool: ['stoolWork', 'stoolWork', 'stoolRadio', 'stoolWork', 'stoolBack', 'stoolRadio'],
  security: ['behind', 'standB', 'behind', 'radio', 'standA'],
  wall: ['leanWall', 'leanWall', 'standB', 'leanWall', 'radio'],
  driver: ['drive'],
  /** Round the empty box, waiting for the car: with free hands, and with something in the right hand. */
  ready: ['standB', 'hips', 'standA', 'standB', 'standC', 'hips', 'talk'],
  armed: ['standB', 'standA', 'standB'],
};

export const hash = (n: number) => { const s = Math.sin(n * 78.233 + 1.7) * 43758.5453; return s - Math.floor(s); };
export const ramp = (u: number) => { const k = u < 0 ? 0 : u > 1 ? 1 : u; return k * k * (3 - 2 * k); };
export const wrap = (a: number) => a - 2 * Math.PI * Math.round(a / (2 * Math.PI));

/** Row of a looping clip at time t. */
export function loop(clips: Clips, c: ClipName, t: number, phase: number) { const k = clips[c], u = t / k.seconds + phase; return k.start + (u - Math.floor(u)) * k.frames; }

/** t0 and t1 are the ends of the time spent here: near them the person is in the resting clip, ready to be blended with a walk. */
export function idle(clips: Clips, habit: Habit, seed: number, phase: number, t: number, t0: number, t1: number, out: Rows) {
  const list = HABITS[habit], len = 7 + 9 * hash(seed * 1.31), s = t / len + phase * 23, k = Math.floor(s), n = list.length;
  const now = list[Math.floor(hash(seed + k * .37) * n * .9999)], edge = Math.min(t - t0, t1 - t);
  if (edge < 1.6) { out.rowA = loop(clips, list[0], t, phase); out.rowB = loop(clips, now, t, phase); out.blend = now === list[0] ? 0 : ramp(edge / 1.6); return; }
  const next = list[Math.floor(hash(seed + (k + 1) * .37) * n * .9999)]; out.rowA = loop(clips, now, t, phase); out.rowB = loop(clips, next, t, phase); out.blend = next === now ? 0 : ramp(1 - ((k + 1 - s) * len) / .8);
}

/** Cars as the crowd's mood reads them each frame: stride 6, x, z, sin, cos of the heading, then two weights. */
export interface Cars { data: Float32Array; count: number }
export interface Watch { /** where to look, relative to the heading */ turn: number; /** 0..1, how close the nearest car is */ near: number }
/** Looks at the cars around, closest ones first; drifts back to straight ahead when none is near. */
export function watch(cars: Cars, x: number, z: number, yaw: number, reach: number, out: Watch): Watch {
  let sx = Math.sin(yaw) * .04, sz = Math.cos(yaw) * .04, calm = 1; const c = cars.data, r2 = reach * reach;
  for (let i = 0; i < cars.count; i++) { const o = i * 6, dx = c[o] - x, dz = c[o + 1] - z, d2 = dx * dx + dz * dz; if (d2 > r2 * 9) continue; const d = Math.sqrt(d2) + .5, w = Math.exp(-d / (reach * .22)) / d; sx += dx * w; sz += dz * w; calm *= 1 - Math.exp(-d2 / r2); }
  out.turn = wrap(Math.atan2(sx, sz) - yaw); out.near = 1 - calm; return out;
}
