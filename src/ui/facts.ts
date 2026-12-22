import { bestLap, lapAt, lapRowAt, lastLap, stintAt, trackStatusAt, type Telemetry } from '../data';
import { FLAG_PIT, type Compound, type DriverMeta, type LapRow, type PitRow, type RaceEvent, type RaceMeta, type TrackData, type TrackStatus } from '../types';

/** A moment worth a mark on the timeline and a caption over the picture. */
export type Moment = RaceEvent;

export interface Standing {
  driver: DriverMeta; index: number; place: number;
  state: 'racing' | 'pit' | 'out' | 'notStarted' | 'finished';
  /** Seconds behind the leader and behind the car in front; null when unknown. */
  gap: number | null; interval: number | null; lapsDown: number;
  compound: Compound | null; tyreAge: number | null;
}

/** Everything the interface works out from the race files, computed once and then looked up by time. */
export function makeFacts(race: RaceMeta, track: TrackData, telemetry: Telemetry) {
  const byNumber = new Map(race.drivers.map((d) => [d.number, d]));
  const index = new Map(race.drivers.map((d) => [d.number, telemetry.index(d.number)]));
  const laps = new Map<number, LapRow[]>(race.drivers.map((d) => [d.number, []]));
  for (const row of race.lapRows) laps.get(row.driver)?.push(row);
  for (const rows of laps.values()) rows.sort((a, b) => a.lap - b.lap);

  /** When each car dropped out; -Infinity for a car that never started. */
  const outAt = new Map<number, number>();
  for (const d of race.drivers) {
    const i = index.get(d.number)!;
    if (!laps.get(d.number)!.length) { outAt.set(d.number, -Infinity); continue; }
    const event = race.events.find((e) => e.kind === 'retirement' && e.drivers[0] === d.number);
    if (event) { outAt.set(d.number, event.t); continue; }
    if (/finish/i.test(d.status)) continue;
    const speed = telemetry.series(i, 'speed');
    let last = speed.data.length - 1;
    while (last > 0 && speed.data[last] * speed.scale < 5) last--;
    outAt.set(d.number, speed.tStart + last / speed.hz); // the last moment it moved
  }

  const finishAt = new Map(race.drivers.map((d) => {
    const last = laps.get(d.number)!.at(-1);
    return [d.number, last && last.tEnd != null && !outAt.has(d.number) ? last.tEnd : Infinity];
  }));
  const winnerFinish = Math.min(...[...laps.values()].flatMap((rows) => rows.filter((r) => r.lap === race.laps && r.tEnd != null).map((r) => r.tEnd!)), race.tEnd);

  const allHome = Math.max(...[...finishAt.values()].filter(Number.isFinite), winnerFinish);
  const lapsDone = (driver: number) => laps.get(driver)!.filter((r) => r.tEnd != null).length;

  /** Several panels ask for the same instant, so the last answer is kept. */
  let kept: { t: number; list: Standing[] } | null = null;
  const standingsAt = (t: number): Standing[] => {
    if (kept?.t !== t) kept = { t, list: orderAt(t) };
    return kept.list;
  };
  const orderAt = (t: number): Standing[] => {
    const list = race.drivers.map((driver): Standing => {
      const i = index.get(driver.number)!;
      const tyre = stintAt(race, driver.number, t);
      const out = outAt.get(driver.number);
      const finite = (v: number) => (Number.isFinite(v) ? v : null);
      // Until a car reaches the leader's grid spot the data counts from the formation lap: longer than the race itself, so no real gap yet.
      const known = (finite(telemetry.value(i, 'gap', t)) ?? 0) <= Math.max(t, 0) + 5;
      return {
        driver, index: i, place: telemetry.value(i, 'position', t),
        state: out === -Infinity ? 'notStarted' : out != null && t >= out ? 'out' : t >= finishAt.get(driver.number)! ? 'finished'
          : telemetry.value(i, 'flags', t) & FLAG_PIT ? 'pit' : 'racing',
        gap: known ? finite(telemetry.value(i, 'gap', t)) : null, interval: known ? finite(telemetry.value(i, 'interval', t)) : null, lapsDown: 0,
        compound: tyre?.stint.compound ?? null, tyreAge: tyre?.age ?? null,
      };
    });
    const rank = (s: Standing) => (s.state === 'notStarted' ? 1000 : s.state === 'out' ? 500 - (outAt.get(s.driver.number)! / 1e5) : 0) + s.place;
    list.sort((a, b) => rank(a) - rank(b));
    list.forEach((s, k) => { s.place = k + 1; });
    if (t >= allHome) {
      // Everyone is home: show the official result, which includes time penalties.
      const home = list.filter((s) => s.driver.finishPosition != null).sort((a, b) => a.driver.finishPosition! - b.driver.finishPosition!);
      const behind = (x?: Standing) => (!x ? NaN : x.driver.finishPosition === 1 ? 0 : /lap/i.test(x.driver.gapToWinner) ? NaN : parseFloat(x.driver.gapToWinner.replace('+', '')));
      const finite = (v: number) => (Number.isFinite(v) ? v : null);
      return [...home, ...list.filter((s) => s.driver.finishPosition == null)].map((s, k, all): Standing => (
        s.driver.finishPosition == null ? { ...s, place: k + 1 }
          : { ...s, place: k + 1, state: 'finished', gap: finite(behind(s)), interval: finite(behind(s) - behind(all[k - 1])), lapsDown: Math.max(0, race.laps - lapsDone(s.driver.number)) }));
    }
    const lead = telemetry.value(list[0].index, 'dist', t);
    for (const s of list) if (s.state !== 'out' && s.state !== 'notStarted' && t > 60) s.lapsDown = Math.max(0, Math.floor((lead - telemetry.value(s.index, 'dist', t)) / track.length));
    return list;
  };

  const leaderLapAt = (t: number) => lapAt(race, t);
  /** Short local yellow flags, which the track status leaves out: from the first sector that shows one until all are clear. */
  const yellows: { from: number; to: number }[] = [], waving = new Set<string>();
  for (const m of race.raceControl) {
    const sector = m.category === 'Flag' ? m.message.match(/SECTOR (\d+)/)?.[1] : undefined;
    if (!sector || m.t > race.tEnd) continue;
    const before = waving.size;
    if (/^(DOUBLE )?YELLOW/.test(m.message)) waving.add(sector); else waving.delete(sector);
    if (!before && waving.size) yellows.push({ from: m.t, to: race.tEnd }); else if (before && !waving.size) yellows.at(-1)!.to = m.t;
  }
  const statusAt = (t: number): TrackStatus => { const s = trackStatusAt(race, t); return s === 'green' && yellows.some((y) => y.from <= t && t < y.to) ? 'yellow' : s; };
  const statusSpans = race.trackStatus.map((s, i) => ({ status: s.status, from: Math.max(s.t, race.tStart), to: race.trackStatus[i + 1]?.t ?? race.tEnd }));

  /** Who was in front, as spans of time, from every change of lead in the race: during a lap as well as at the line. */
  const first = race.drivers.find((d) => telemetry.value(index.get(d.number)!, 'position', 0) === 1)!.number;
  const leaders = [{ driver: first, from: 0 }, ...race.events.filter((e) => e.kind === 'lead').sort((a, b) => a.t - b.t).map((e) => ({ driver: e.drivers[0], from: e.t }))]
    .map((l, i, all) => ({ ...l, to: all[i + 1]?.from ?? race.tEnd }));

  const moments: Moment[] = race.events.filter((e) => e.importance <= 2 && e.t <= race.tEnd).sort((a, b) => a.t - b.t);

  /** The part of a pit visit in which the car really stands still, read from its speed. */
  const stopClock = (pit: PitRow) => {
    const speed = telemetry.series(index.get(pit.driver)!, 'speed'), at = (i: number) => speed.tStart + i / speed.hz;
    const still: number[] = [];
    for (let i = Math.ceil((pit.tIn - speed.tStart) * speed.hz); at(i) < pit.tOut; i++) if (speed.data[i] * speed.scale < 2) still.push(i);
    return still.length ? { from: at(still[0]), to: at(still.at(-1)!) } : null;
  };

  /** Order across the finish line, before time penalties were added, and how much was added afterwards. */
  const lineOrder = [...laps].flatMap(([driver, rows]) => { const last = rows.at(-1); return last?.lap === race.laps && last.tEnd != null ? [{ driver, t: last.tEnd }] : []; }).sort((a, b) => a.t - b.t);
  const acrossLine = new Map(lineOrder.map(({ driver, t }, k) => {
    const official = parseFloat(byNumber.get(driver)!.gapToWinner.replace('+', '')), added = k ? official - (t - lineOrder[0].t) : 0;
    return [driver, { place: k + 1, added: added > 0.5 ? Math.round(added) : 0 }];
  }));

  /** Seconds behind the first car across the line on each lap, from the official lap times. */
  const lineTimes = new Map<number, number>();
  for (const r of race.lapRows) if (r.tEnd != null) lineTimes.set(r.lap, Math.min(lineTimes.get(r.lap) ?? Infinity, r.tEnd));
  const gapAtLap = (r: LapRow) => (r.tEnd == null ? null : r.tEnd - lineTimes.get(r.lap)!);

  return {
    race, track, telemetry, byNumber, index, laps, outAt, allHome, winnerFinish, statusSpans, leaders, moments, acrossLine, lapsDone, standingsAt, leaderLapAt, gapAtLap,
    statusAt, stopClock, lapRowAt: (driver: number, t: number) => lapRowAt(race, driver, t),
    lastLap: (driver: number, t: number) => lastLap(race, driver, t), bestLap: (driver: number, t = Infinity) => bestLap(race, driver, t),
  };
}
export type Facts = ReturnType<typeof makeFacts>;

export const COMPOUND = {
  SOFT: { name: 'Soft', letter: 'S', color: 'var(--tyre-soft)', about: 'Grips best, wears out fastest' },
  MEDIUM: { name: 'Medium', letter: 'M', color: 'var(--tyre-medium)', about: 'A balance of grip and life' },
  HARD: { name: 'Hard', letter: 'H', color: 'var(--tyre-hard)', about: 'Lasts longest, grips least' },
  INTERMEDIATE: { name: 'Intermediate', letter: 'I', color: 'var(--tyre-inter)', about: 'For a damp track' },
  WET: { name: 'Wet', letter: 'W', color: 'var(--tyre-wet)', about: 'For heavy rain' },
} satisfies Record<Compound, { name: string; letter: string; color: string; about: string }>;

export const STATUS: Record<TrackStatus, { label: string; about: string } | null> = {
  green: null,
  yellow: { label: 'Yellow flag', about: 'Danger on part of the track. Drivers slow down there and may not overtake.' },
  safetyCar: { label: 'Safety car', about: 'A road car leads the field slowly while the track is cleared. Nobody may overtake, so the gaps close up.' },
  vsc: { label: 'Virtual safety car', about: 'Every car must keep to a slow set pace while the track is cleared.' },
  red: { label: 'Red flag', about: 'The race is stopped.' },
  chequered: { label: 'Finished', about: 'The chequered flag ends the race.' },
};
