/** Everything the audio thread needs to know about the race, in one message. No browser objects here: the offline renderer (data/scripts/audio/render.ts) uses it too. */
import type { ChannelName, RaceMeta, TeamId } from '../types';
import { cycles, noise, type EngineSpec } from './tables';

export interface DriveInfo { hz: number; tStart: number; count: number; cars: number[]; perCar: Record<string, { ratio: number[]; changes: number[] }> }

/** Not measured, so borrowed from cars with the same engine: Williams runs a Mercedes engine, Cadillac a Ferrari one, Racing Bulls the same as Red Bull. Aston Martin's Honda is alone: it gets the average car. */
const BORROW: Partial<Record<TeamId, TeamId[]>> = { williams: ['mercedes', 'mclaren', 'alpine'], cadillac: ['ferrari', 'haas'], racingbulls: ['redbull'], astonmartin: [] };
/** Faint whine tied to road speed (gearbox, electric motor): Hz per km/h and level, measured inside. */
const WHINE: [number, number][] = [[2.35, 0.012], [4.9, 0.01], [6.7, 0.008]];

export function fillTeams(spec: EngineSpec) {
  for (const [team, from] of Object.entries(BORROW)) {
    const have = from.map((f) => spec.team[f]).filter(Boolean);
    if (!spec.team[team] && have.length) spec.team[team] = have[0].map((_, k) => have.reduce((s, h) => s + h[k], 0) / have.length);
  }
  return spec;
}

export function insideMessage(spec: EngineSpec, race: RaceMeta, car: number) {
  return { kind: 'inside', car, table: cycles(spec, 'inside', race.drivers[car].team), whine: WHINE };
}

export function raceMessage(race: RaceMeta, telemetry: ArrayBuffer, spec: EngineSpec, drive: DriveInfo, driveBytes: ArrayBuffer, rate: number) {
  const VIEW = { f32: Float32Array, u16: Uint16Array, i16: Int16Array, u8: Uint8Array } as const;
  const channel = (name: ChannelName) => { const c = race.channels.find((q) => q.name === name)!; return { c, data: race.drivers.map((_, i) => new VIEW[c.type](telemetry, c.offset + i * c.stride, c.count)) }; };
  const X = channel('x'), Y = channel('y'), Z = channel('z'), YAW = channel('yaw'), SPEED = channel('speed');
  const nCars = drive.cars.length, at = race.drivers.map((d) => drive.cars.indexOf(d.number)), n = drive.count;
  const wheel = at.map((k) => new Uint16Array(driveBytes, k * n * 2, n)), throttle = at.map((k) => new Uint8Array(driveBytes, nCars * n * 2 + k * n, n)), brake = at.map((k) => new Uint8Array(driveBytes, nCars * n * 3 + k * n, n));
  const per = race.drivers.map((d) => drive.perCar[d.number]), changeT = per.map((p) => Float64Array.from({ length: p.changes.length / 2 }, (_, i) => p.changes[i * 2])), changeG = per.map((p) => Uint8Array.from({ length: p.changes.length / 2 }, (_, i) => p.changes[i * 2 + 1]));
  const teams = [...new Set(race.drivers.map((d) => d.team))], tables = teams.map((t) => cycles(spec, 'outside', t, 0.5));
  // Metal on the road and sliding tyres, from the moments found in the video and the data: start, end, strength.
  const effects = race.drivers.map((d) => (race.effects ?? []).filter((e) => e.driver === d.number && (e.kind === 'sparks' || e.kind === 'lockup' || e.kind === 'smoke')).sort((a, b) => a.t - b.t).flatMap((e) => [e.t, e.tEnd, (e.strength ?? 0.4) * (e.kind === 'sparks' ? 0.35 : 0.8)]));
  const spread = (f: (hz: number) => number) => spec.bands.map(f);
  return {
    kind: 'race', tStart: race.tStart, hz: X.c.hz, count: X.c.count, X: X.data, Y: Y.data.map((a) => Float32Array.from(a, (v) => v * Y.c.scale)), Z: Z.data, YAW: YAW.data, yawScale: YAW.c.scale, SPEED: SPEED.data, speedHz: SPEED.c.hz, speedScale: SPEED.c.scale,
    driveStart: drive.tStart, driveHz: drive.hz, wheel, throttle, brake, ratio: per.map((p) => p.ratio), changeT, changeG, nodes: spec.rpm, tables, team: race.drivers.map((d) => teams.indexOf(d.team)), effects, rushGain: 0.7,
    noise: {
      exhaust: noise(spec.bands, spec.exhaustNoise, rate, 11), rush: noise(spec.bands, spec.rush, rate, 12, true),
      scrape: noise(spec.bands, spread((f) => (f < 700 ? -30 : -6 * Math.abs(Math.log2(f / 3200)))), rate, 13, true),
      windLow: noise(spec.bands, spec.wind[0], rate, 14), windHigh: noise(spec.bands, spec.wind[4], rate, 15),
    },
  };
}
