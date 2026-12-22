/** Pure read-only questions about the race at time `t` (seconds since lights out). No React, no store. */
import type { Compound, DriverMeta, LapRow, PitRow, RaceEvent, RaceMeta, StintRow, TrackStatus } from '../types';
import { FLAG_PIT, FLAG_STOPPED, FLAG_VISIBLE } from '../types';
import type { Telemetry } from './telemetry';

export type CarState = 'racing' | 'pit' | 'finished' | 'out' | 'notStarted';
export interface Standing {
  driver: DriverMeta;
  position: number;
  /** Seconds behind the leader / the car ahead. null when unknown. The leader has 0. */
  gap: number | null; interval: number | null;
  lap: number; state: CarState;
  compound: Compound | null; tyreAge: number | null; stops: number;
}
/** 'race' = best of anyone so far (purple), 'personal' = this driver's best so far (green). */
export type Mark = 'race' | 'personal' | 'normal';
export interface SectorState {
  index: 1 | 2 | 3; time: number | null; mark: Mark | null;
  /** Seconds into the sector while the car is in it. */
  running: number | null;
}

/** Last index whose key is <= t, or -1. Rows must be sorted by key. */
export function lastAtOrBefore<T>(rows: readonly T[], t: number, key: (row: T) => number): number {
  let lo = 0, hi = rows.length;
  while (lo < hi) { const m = (lo + hi) >> 1; if (key(rows[m]) <= t) lo = m + 1; else hi = m; }
  return lo - 1;
}

interface Best { t: number; driver: number; lap: number; time: number }
interface Index { laps: Map<number, LapRow[]>; stints: Map<number, StintRow[]>; pits: Map<number, PitRow[]>; finishAt: Map<number, number>; events: RaceEvent[]; bests: Best[] }
const cache = new WeakMap<RaceMeta, Index>();

function group<T extends { driver: number }>(rows: T[]): Map<number, T[]> {
  const m = new Map<number, T[]>();
  for (const r of rows) { const list = m.get(r.driver); if (list) list.push(r); else m.set(r.driver, [r]); }
  return m;
}
function indexOf(race: RaceMeta): Index {
  const known = cache.get(race);
  if (known) return known;
  const laps = group([...race.lapRows].sort((a, b) => a.lap - b.lap)), finishAt = new Map<number, number>();
  for (const [driver, rows] of laps) { const end = rows.find((r) => r.lap === race.laps)?.tEnd; if (end != null) finishAt.set(driver, end); }
  const bests: Best[] = [];
  const timed = race.lapRows.flatMap((r) => (r.lap > 1 && r.time != null && r.tEnd != null ? [{ t: r.tEnd, driver: r.driver, lap: r.lap, time: r.time }] : []));
  for (const r of timed.sort((a, b) => a.t - b.t)) if (!bests.length || r.time < bests[bests.length - 1].time) bests.push(r);
  const index: Index = {
    laps, finishAt, bests, stints: group([...race.stints].sort((a, b) => a.stint - b.stint)),
    pits: group([...race.pits].sort((a, b) => a.tIn - b.tIn)), events: [...race.events].sort((a, b) => a.t - b.t),
  };
  cache.set(race, index);
  return index;
}

/** Lap the leader is on, 1..laps. 1 before the start. */
export const lapAt = (race: RaceMeta, t: number): number => Math.max(1, lastAtOrBefore(race.leaderLapStart, t, (s) => s) + 1);
/** Leader's time at the start of a lap, for jumping on the timeline. */
export const lapStart = (race: RaceMeta, lap: number): number => race.leaderLapStart[Math.min(race.leaderLapStart.length, Math.max(1, lap)) - 1] ?? 0;

export const lapsOf = (race: RaceMeta, driver: number): readonly LapRow[] => indexOf(race).laps.get(driver) ?? [];
export const stintsOf = (race: RaceMeta, driver: number): readonly StintRow[] => indexOf(race).stints.get(driver) ?? [];
export const pitsOf = (race: RaceMeta, driver: number): readonly PitRow[] => indexOf(race).pits.get(driver) ?? [];

/** The lap this driver is on at t; the last one after the flag or a retirement. null for a car that never started. */
export function lapRowAt(race: RaceMeta, driver: number, t: number): LapRow | null {
  const rows = lapsOf(race, driver);
  return rows[Math.max(0, lastAtOrBefore(rows, t, (r) => r.tStart))] ?? null;
}
export function lastLap(race: RaceMeta, driver: number, t: number): LapRow | null {
  const rows = lapsOf(race, driver);
  return rows[lastAtOrBefore(rows, t, (r) => r.tEnd ?? Infinity)] ?? null;
}
/** Best completed lap so far. Lap 1 (standing start) does not count. */
export function bestLap(race: RaceMeta, driver: number, t: number): LapRow | null {
  let best: LapRow | null = null, time = Infinity;
  for (const r of lapsOf(race, driver)) {
    if (r.tEnd == null || r.tEnd > t) break;
    if (r.lap > 1 && r.time != null && r.time < time) { best = r; time = r.time; }
  }
  return best;
}
/** Fastest lap of the race so far, by anyone. `t` is when it was completed. */
export function fastestLap(race: RaceMeta, t: number): Best | null {
  const { bests } = indexOf(race);
  return bests[lastAtOrBefore(bests, t, (r) => r.t)] ?? null;
}
/** How good a lap was at the moment it was completed. */
export function lapMark(race: RaceMeta, row: LapRow): Mark | null {
  if (row.time == null || row.tEnd == null || row.lap === 1) return null;
  if (row.time <= (fastestLap(race, row.tEnd)?.time ?? Infinity)) return 'race';
  return row.time <= (bestLap(race, row.driver, row.tEnd)?.time ?? Infinity) ? 'personal' : 'normal';
}

const sectorEnd = (r: LapRow, i: 1 | 2 | 3): number | null => {
  if (i === 3) return r.tEnd;
  if (r.s1 == null) return null;
  return i === 1 ? r.tStart + r.s1 : r.s2 == null ? null : r.tStart + r.s1 + r.s2;
};
function sectorMark(race: RaceMeta, driver: number, i: 1 | 2 | 3, time: number, at: number): Mark {
  let own = Infinity, all = Infinity;
  for (const r of race.lapRows) {
    const v = r[`s${i}`], end = sectorEnd(r, i);
    if (v == null || end == null || r.lap === 1 || end > at) continue;
    if (v < all) all = v;
    if (r.driver === driver && v < own) own = v;
  }
  return time <= all ? 'race' : time <= own ? 'personal' : 'normal';
}
/** The three sectors of the current lap, with the running one counting up. */
export function sectorsAt(race: RaceMeta, driver: number, t: number): SectorState[] {
  const row = lapRowAt(race, driver, t);
  let from: number | null = row?.tStart ?? null;
  return ([1, 2, 3] as const).map((index) => {
    const time = row?.[`s${index}`] ?? null, end = row ? sectorEnd(row, index) : null, start = from;
    from = end;
    if (time != null && end != null && end <= t) return { index, time, mark: sectorMark(race, driver, index, time, end), running: null };
    return { index, time: null, mark: null, running: start != null && start <= t && (end != null || t - start < 300) ? t - start : null };
  });
}

/** Tyres on the car at t (they change in the pit box, not at the lap line) and their age in laps. */
export function stintAt(race: RaceMeta, driver: number, t: number): { stint: StintRow; age: number } | null {
  const rows = stintsOf(race, driver), pits = pitsOf(race, driver);
  if (!rows.length) return null;
  const changed = rows.map((s, i) => { const p = i ? pits.find((q) => q.lap === s.lapStart - 1) : undefined; return p ? (p.tIn + p.tOut) / 2 : s.tStart; });
  const i = Math.max(0, lastAtOrBefore(changed, t, (c) => c)), stint = rows[i], lap = lapRowAt(race, driver, t)?.lap ?? 1;
  return { stint, age: stint.ageAtStart + Math.max(0, Math.min(lap, stint.lapEnd) - stint.lapStart) };
}

export function stateAt(race: RaceMeta, tel: Telemetry, driver: number, t: number): CarState {
  const laps = lapsOf(race, driver), end = indexOf(race).finishAt.get(driver);
  if (!laps.length) return 'out';
  if (end != null && t >= end) return 'finished';
  const flags = tel.value(tel.index(driver), 'flags', t), stopping = pitsOf(race, driver);
  if (!(flags & FLAG_VISIBLE)) return 'out';
  if (end == null && flags & FLAG_STOPPED && t > laps[laps.length - 1].tStart + 5 && !stopping.some((p) => t >= p.tIn && t <= p.tOut)) return 'out';
  // A car that begins the race from the pit lane stands there after lights out.
  if (flags & FLAG_PIT) return flags & FLAG_STOPPED && laps[0].lap === 1 && t < (laps[0].tEnd ?? 0) ? 'notStarted' : 'pit';
  return 'racing';
}

const finite = (v: number) => (Number.isFinite(v) ? v : null);
/** Every driver in race order at t. Position and gaps come from the measured distances. */
export function standingsAt(race: RaceMeta, tel: Telemetry, t: number): Standing[] {
  return race.drivers.map((driver, k): Standing => {
    const n = driver.number, tyre = stintAt(race, n, t), known = (finite(tel.value(k, 'gap', t)) ?? 0) <= Math.max(t, 0) + 5;   // no real gap before a car reaches the leader's grid spot
    return {
      driver, position: tel.value(k, 'position', t), gap: known ? finite(tel.value(k, 'gap', t)) : null, interval: known ? finite(tel.value(k, 'interval', t)) : null,
      lap: lapRowAt(race, n, t)?.lap ?? 0, state: stateAt(race, tel, n, t),
      compound: tyre?.stint.compound ?? null, tyreAge: tyre?.age ?? null, stops: pitsOf(race, n).filter((p) => p.tIn <= t).length,
    };
  }).sort((a, b) => a.position - b.position);
}
export function neighbours(standings: readonly Standing[], driver: number): { ahead: Standing | null; behind: Standing | null } {
  const i = standings.findIndex((s) => s.driver.number === driver);
  return { ahead: standings[i - 1] ?? null, behind: i < 0 ? null : (standings[i + 1] ?? null) };
}
/** Places won since the start (+ = moved up); null for a car without a grid slot. */
export const placesGained = (s: Standing): number | null => (s.driver.gridPosition == null ? null : s.driver.gridPosition - s.position);

export interface EventFilter { count?: number; importance?: 1 | 2 | 3; driver?: number }
const wanted = (e: RaceEvent, { importance = 3, driver }: EventFilter) => e.importance <= importance && (driver == null || e.drivers.includes(driver));
export const eventsBetween = (race: RaceMeta, from: number, to: number, filter: EventFilter = {}): RaceEvent[] =>
  indexOf(race).events.filter((e) => e.t >= from && e.t <= to && wanted(e, filter));
/** Newest first. */
export function recentEvents(race: RaceMeta, t: number, filter: EventFilter & { within?: number } = {}): RaceEvent[] {
  const { count = 4, within = 60 } = filter, { events } = indexOf(race), out: RaceEvent[] = [];
  for (let i = lastAtOrBefore(events, t, (e) => e.t); i >= 0 && out.length < count && t - events[i].t <= within; i--) if (wanted(events[i], filter)) out.push(events[i]);
  return out;
}
/** Soonest first. */
export function upcomingEvents(race: RaceMeta, t: number, filter: EventFilter = {}): RaceEvent[] {
  const { count = 3 } = filter, { events } = indexOf(race), out: RaceEvent[] = [];
  for (let i = lastAtOrBefore(events, t, (e) => e.t) + 1; i < events.length && out.length < count; i++) if (wanted(events[i], filter)) out.push(events[i]);
  return out;
}

export const trackStatusAt = (race: RaceMeta, t: number): TrackStatus => race.trackStatus[lastAtOrBefore(race.trackStatus, t, (s) => s.t)]?.status ?? 'green';
export const weatherAt = (race: RaceMeta, t: number) => race.weather[Math.max(0, lastAtOrBefore(race.weather, t, (w) => w.t))] ?? null;

/** Estimated safety car pose, or null when it is not out. Writes into `out`. */
export function safetyCarAt<T extends { x: number; y: number; z: number; yaw: number }>(race: RaceMeta, t: number, out: T): T | null {
  for (const s of race.safetyCar ?? []) {
    const f = (t - s.tStart) * s.hz, n = s.x.length - 1;
    if (f < 0 || f > n) continue;
    const i = Math.min(n - 1, Math.floor(f)), u = f - i, mix = (a: number[]) => a[i] + (a[i + 1] - a[i]) * u;
    out.x = mix(s.x); out.y = mix(s.y); out.z = mix(s.z); out.yaw = mix(s.yaw);
    return out;
  }
  return null;
}

/** 93.456 -> "1:33.456"; 5259.624 -> "1:27:39.624". */
export function formatTime(seconds: number | null | undefined, digits = 3): string {
  if (seconds == null || !Number.isFinite(seconds)) return '–';
  const f = 10 ** digits, total = Math.round(Math.abs(seconds) * f), rest = (total % (60 * f)) / f, minutes = Math.floor(total / (60 * f));
  const h = Math.floor(minutes / 60), m = minutes % 60;
  const s = minutes ? rest.toFixed(digits).padStart(digits ? digits + 3 : 2, '0') : rest.toFixed(digits);
  return (seconds < 0 ? '-' : '') + (h ? `${h}:${String(m).padStart(2, '0')}:${s}` : minutes ? `${m}:${s}` : s);
}
/** 0.639 -> "+0.639"; 153.24 -> "+2:33.2". */
export const formatGap = (gap: number | null): string => (gap == null ? '–' : gap < 60 ? `+${gap.toFixed(3)}` : `+${formatTime(gap, 1)}`);
