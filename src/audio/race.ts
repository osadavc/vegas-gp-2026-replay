/** Everything the audio thread needs to know about the race, in one message. No browser objects here: the offline renderer (data/scripts/audio/render.ts) uses it too. */
import type { ChannelName, RaceMeta, TeamId, TrackData } from '../types';
import { noise, type EngineSpec, type MotorBank } from './tables';

export interface DriveInfo {
  hz: number;
  tStart: number;
  count: number;
  cars: number[];
  perCar: Record<string, { ratio: number[]; changes: number[] }>;
}

// In the absence of a clean onboard mic, borrow one from a related car.
// Honda has no match here. Exterior timbres are estimates from the practice starts.
const MIC: Partial<Record<TeamId, string>> = {
  williams: 'mercedes',
  cadillac: 'ferrari',
  racingbulls: 'redbull',
  astonmartin: 'alpine',
};
const EXTERIOR: Record<TeamId, number> = {
  redbull: 0,
  racingbulls: 0,
  mercedes: 1,
  mclaren: 1,
  williams: 1,
  alpine: 1,
  ferrari: 2,
  cadillac: 2,
  haas: 2,
  audi: 3,
  astonmartin: 4,
};

// Signed distance from the centre line to each kerb. Zero means plain asphalt.
// Keep this per track sample, not per car or per audio block.
function trackAcoustics(track: TrackData) {
  const edge = new Float32Array(track.count);
  for (const k of track.kerbs) {
    for (let i = Math.ceil(k.from / track.step); i * track.step <= k.to && i < edge.length; i++) {
      edge[i] = k.side === 'L' ? track.widthLeft[i] : -track.widthRight[i];
    }
  }
  return {
    edge, length: track.length, step: track.step,
    left: Float32Array.from(track.wallLeft), right: Float32Array.from(track.wallRight),
  };
}

export function raceMessage(
  race: RaceMeta,
  telemetry: ArrayBuffer,
  spec: EngineSpec,
  drive: DriveInfo,
  driveBytes: ArrayBuffer,
  rate: number,
  bank: MotorBank,
  motors: ArrayBuffer,
  beds = raceNoise(spec, rate),
  track?: TrackData,
) {
  const stride = bank.size * bank.cycles;
  const firstExterior = bank.teams.length * bank.inside.length * 2;
  // The worklet wraps phase with a bit mask. Expand quantized samples once
  // here, outside the real-time callback.
  const input = new Int16Array(motors);
  const pcm = new Float32Array(input.length);
  for (let i = 0; i < pcm.length; i++) pcm[i] = input[i] / 4096;
  const onboard = race.drivers.map(({ team }) => bank.teams.indexOf(MIC[team] ?? team) * bank.inside.length * 2 * stride);
  const exterior = race.drivers.map(({ team }) => (firstExterior + EXTERIOR[team] * bank.outside.length * 2) * stride);
  if (
    stride <= 0 ||
    (stride & (stride - 1)) !== 0 ||
    pcm.length !== (firstExterior + 2 * bank.exteriors * bank.outside.length) * stride ||
    onboard.some((i) => i < 0) ||
    exterior.some((i) => !Number.isFinite(i) || i >= pcm.length)
  ) {
    throw new Error('Incompatible motor bank');
  }
  const VIEW = { f32: Float32Array, u16: Uint16Array, i16: Int16Array, u8: Uint8Array } as const;
  const channel = (name: ChannelName) => {
    const c = race.channels.find((q) => q.name === name)!;
    return { c, data: race.drivers.map((_, i) => new VIEW[c.type](telemetry, c.offset + i * c.stride, c.count)) };
  };
  const X = channel('x'),
    Y = channel('y'),
    Z = channel('z'),
    YAW = channel('yaw'),
    SPEED = channel('speed');
  const nCars = drive.cars.length,
    at = race.drivers.map((d) => drive.cars.indexOf(d.number)),
    n = drive.count;
  if (at.includes(-1) || driveBytes.byteLength !== 4 * nCars * n) throw new Error('Incompatible telemetry for sound');
  const wheel = at.map((k) => new Uint16Array(driveBytes, k * n * 2, n)),
    throttle = at.map((k) => new Uint8Array(driveBytes, nCars * n * 2 + k * n, n)),
    brake = at.map((k) => new Uint8Array(driveBytes, nCars * n * 3 + k * n, n));
  const per = race.drivers.map((d) => drive.perCar[d.number]),
    changeT = per.map((p) => Float64Array.from({ length: p.changes.length / 2 }, (_, i) => p.changes[i * 2])),
    changeG = per.map((p) => Uint8Array.from({ length: p.changes.length / 2 }, (_, i) => p.changes[i * 2 + 1]));
  // Independent lists so dust or sparks can never mask a simultaneous lock-up.
  const events = (kind: 'sparks' | 'dust' | 'slide') => race.drivers.map((d) =>
    (race.effects ?? [])
      .filter((e) => e.driver === d.number && (kind === 'slide' ? e.kind === 'lockup' || e.kind === 'smoke' : e.kind === kind))
      .sort((a, b) => a.t - b.t)
      .flatMap((e) => [e.t, e.tEnd, e.strength ?? 0.4]),
  );
  const offset = channel('d');
  return {
    kind: 'race',
    tStart: race.tStart,
    hz: X.c.hz,
    count: X.c.count,
    X: X.data,
    Y: Y.data.map((a) => {
      const y = new Float32Array(a.length);
      for (let i = 0; i < a.length; i++) y[i] = a[i] * Y.c.scale;
      return y;
    }),
    Z: Z.data,
    YAW: YAW.data,
    yawScale: YAW.c.scale,
    SPEED: SPEED.data,
    speedHz: SPEED.c.hz,
    speedScale: SPEED.c.scale,
    driveStart: drive.tStart,
    driveHz: drive.hz,
    wheel,
    throttle,
    brake,
    ratio: per.map((p) => p.ratio),
    changeT,
    changeG,
    bank,
    pcm,
    onboard,
    exterior,
    sparks: events('sparks'),
    slides: events('slide'),
    dust: events('dust'),
    track: track && trackAcoustics(track),
    distance: channel('dist').data,
    offset: offset.data,
    offsetScale: offset.c.scale,
    noise: beds,
  };
}

/** The browser prepares these in a worker while the motor recordings load. */
export function raceNoise(spec: EngineSpec, rate: number) {
  const spread = (f: (hz: number) => number) => spec.bands.map(f);
  return {
    exhaust: noise(spec.bands, spec.exhaustNoise, rate, 11),
    rush: noise(
      spec.bands,
      spec.rush.map((v, i) => v + Math.min(8, Math.max(0, 5 * Math.log2(spec.bands[i] / 1500)))),
      rate,
      12,
      true,
    ),
    scrape: noise(
      spec.bands,
      spread((f) => (f < 700 ? -30 : -6 * Math.abs(Math.log2(f / 3200)))),
      rate,
      13,
      true,
    ),
    slide: noise(
      spec.bands,
      spread((f) => Math.max(-22 * Math.abs(Math.log2(f / 525)), -7 - 12 * Math.abs(Math.log2(f / 1920)))),
      rate,
      17,
      true,
    ),
    rumble: noise(
      spec.bands,
      spread((f) => -12 * Math.abs(Math.log2(f / 53))),
      rate,
      16,
      true,
    ),
    windLow: noise(spec.bands, spec.wind[0], rate, 14),
    windHigh: noise(spec.bands, spec.wind[4], rate, 15),
  };
}
