import type { ChannelName, ChannelSpec, RaceMeta, TrackData } from '../types';

export interface CarPose { x: number; y: number; z: number; yaw: number; speed: number; steer: number; flags: number }

/** Signatures are fixed by the lead (engine and UI code against them); the race-data agent implements them. */
export interface Telemetry {
  /** Index of a driver number in race.drivers. */
  index(driver: number): number;
  /** Smoothly interpolated pose; writes into `out` and returns it (no allocation). `speed` is km/h, `steer` is the front-wheel
   *  angle in radians, + = left (the same sign as rotation about +Y). */
  pose(driverIndex: number, t: number, out: CarPose): CarPose;
  /** Interpolated value of one channel (nearest for gear, position and flags). */
  value(driverIndex: number, channel: ChannelName, t: number): number;
  /** Raw typed array for charts. */
  series(driverIndex: number, channel: ChannelName): { data: ArrayLike<number>; hz: number; scale: number; tStart: number };
}

type Arr = Float32Array | Uint16Array | Int16Array | Uint8Array;
interface Channel { spec: ChannelSpec; data: Arr[] }

const VIEWS = { f32: Float32Array, u16: Uint16Array, i16: Int16Array, u8: Uint8Array } as const;
/** Held at the nearest sample instead of blended. */
const STEPPED = new Set<ChannelName>(['gear', 'position', 'flags']);
/** Smooth motion: cubic interpolation. The rest is linear. */
const CUBIC = new Set<ChannelName>(['x', 'y', 'z', 'dist', 'd']);
const TAU = Math.PI * 2;
const WHEELBASE = 3.4;

const wrap = (a: number) => a - TAU * Math.round(a / TAU);

/** Cubic through p1..p2 with central-difference slopes, as offsets from p1 so large f32 values keep their precision. */
const hermite = (e0: number, e2: number, e3: number, u: number) => {
  const m1 = (e2 - e0) * 0.5, m2 = e3 * 0.5;
  return u * (m1 + u * (3 * e2 - 2 * m1 - m2 + u * (m1 + m2 - 2 * e2)));
};
function cubic(a: Arr, i: number, u: number, scale: number): number {
  const n = a.length - 1, p1 = a[i], e2 = a[i + 1] - p1;
  return (p1 + hermite(i > 0 ? a[i - 1] - p1 : 0, e2, i + 2 <= n ? a[i + 2] - p1 : e2, u)) * scale;
}

export function createTelemetry(race: RaceMeta, buffer: ArrayBuffer): Telemetry {
  const { tStart, drivers } = race;
  const channels = new Map<ChannelName, Channel>();
  for (const spec of race.channels) {
    const View = VIEWS[spec.type];
    channels.set(spec.name, { spec, data: drivers.map((_, i) => new View(buffer, spec.offset + i * spec.stride, spec.count)) });
  }
  const get = (name: ChannelName): Channel => {
    const c = channels.get(name);
    if (!c) throw new Error(`race.json has no channel "${name}"`);
    return c;
  };
  const indexOf = new Map(drivers.map((d, i) => [d.number, i]));
  const X = get('x'), Y = get('y'), Z = get('z'), YAW = get('yaw'), SPEED = get('speed'), FLAGS = get('flags');
  const hz = X.spec.hz, last = X.spec.count - 1, yawScale = YAW.spec.scale;
  const sampleOf = (c: Channel, t: number) => Math.min(c.spec.count - 1, Math.max(0, (t - tStart) * c.spec.hz));

  /** Yaw at sample position f, continuous around the nearest sample. */
  const yawAt = (a: Arr, f: number): number => {
    const i = Math.min(last - 1, Math.floor(f)), p1 = a[i] * yawScale;
    const e0 = i > 0 ? wrap(a[i - 1] * yawScale - p1) : 0, e2 = wrap(a[i + 1] * yawScale - p1);
    const e3 = i + 2 <= last ? e2 + wrap((a[i + 2] - a[i + 1]) * yawScale) : e2;
    return p1 + hermite(e0, e2, e3, f - i);
  };
  const linear = (c: Channel, k: number, t: number): number => {
    const a = c.data[k], f = sampleOf(c, t), i = Math.min(c.spec.count - 2, Math.floor(f));
    return (a[i] + (a[i + 1] - a[i]) * (f - i)) * c.spec.scale;
  };
  const held = (c: Channel, k: number, t: number): number => c.data[k][Math.round(sampleOf(c, t))] * c.spec.scale;

  return {
    index: (driver) => indexOf.get(driver) ?? -1,
    pose(k, t, out) {
      const f = sampleOf(X, t), i = Math.min(last - 1, Math.floor(f)), u = f - i, yaw = YAW.data[k];
      out.x = cubic(X.data[k], i, u, X.spec.scale);
      out.y = cubic(Y.data[k], i, u, Y.spec.scale);
      out.z = cubic(Z.data[k], i, u, Z.spec.scale);
      out.yaw = wrap(yawAt(yaw, f));
      out.speed = linear(SPEED, k, t);
      // Front-wheel angle from the curvature of the path: yaw rate over 0.4 s divided by speed, fading out at a standstill.
      const v = out.speed / 3.6, a = Math.max(0, f - 2), b = Math.min(last, f + 2);
      const rate = b > a ? (wrap(yawAt(yaw, b) - yawAt(yaw, a)) * hz) / (b - a) : 0;
      out.steer = Math.max(-0.42, Math.min(0.42, Math.atan(((rate * v) / (v * v + 4)) * WHEELBASE)));
      out.flags = held(FLAGS, k, t);
      return out;
    },
    value(k, name, t) {
      const c = get(name);
      if (STEPPED.has(name)) return held(c, k, t);
      if (name === 'yaw') return wrap(yawAt(c.data[k], sampleOf(c, t)));
      if (!CUBIC.has(name)) return linear(c, k, t);
      const f = sampleOf(c, t), i = Math.min(c.spec.count - 2, Math.floor(f));
      return cubic(c.data[k], i, f - i, c.spec.scale);
    },
    series(k, name) {
      const c = get(name);
      return { data: c.data[k], hz: c.spec.hz, scale: c.spec.scale, tStart };
    },
  };
}

async function fetchOk(url: string): Promise<Response> {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`Could not load ${url} (${r.status})`);
  return r;
}

/** Reads a body into one buffer, reporting the received fraction of the expected size. */
async function readBuffer(r: Response, expected: number, onFraction: (f: number) => void): Promise<ArrayBuffer> {
  if (!r.body) return r.arrayBuffer();
  const reader = r.body.getReader(), parts: Uint8Array[] = [];
  let size = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); size += value.byteLength; onFraction(Math.min(1, size / expected));
  }
  const out = new Uint8Array(size);
  let at = 0;
  for (const p of parts) { out.set(p, at); at += p.byteLength; }
  return out.buffer;
}

/** The bytes as they arrived, for the sound engine. */
export const raw: { telemetry: ArrayBuffer | null } = { telemetry: null };

export async function loadRace(onProgress: (fraction: number, label: string) => void): Promise<{ race: RaceMeta; track: TrackData; telemetry: Telemetry }> {
  const base = `${import.meta.env.BASE_URL}data/`;
  onProgress(0, 'Loading the race');
  const json = (name: string) => fetchOk(base + name).then((r) => r.json());
  const [race, track] = (await Promise.all([json('race.json'), json('track.json')])) as [RaceMeta, TrackData];
  onProgress(0.05, 'Loading every car');
  const expected = Math.max(...race.channels.map((c) => c.offset + c.stride * race.drivers.length));
  const buffer = await readBuffer(await fetchOk(`${base}telemetry.bin`), expected, (f) => onProgress(0.05 + 0.95 * f, 'Loading every car'));
  if (buffer.byteLength < expected) throw new Error('telemetry.bin does not match race.json; rebuild with data/scripts/race/build.py');
  raw.telemetry = buffer;
  const telemetry = createTelemetry(race, buffer);
  onProgress(1, 'Cars ready');
  return { race, track, telemetry };
}
