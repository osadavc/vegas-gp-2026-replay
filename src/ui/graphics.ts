import { useMemo } from 'react';
import { useReplay } from '../store';
import type { BroadcastItem } from '../types';
import type { Facts, Moment } from './facts';
import { useFacts, useNow } from './state';

/** One graphic over the picture, like the ones a television director calls up. */
export interface Graphic {
  id: string; from: number; to: number; kind: Moment['kind'] | 'laps' | 'final' | 'control' | 'green';
  text: string;
  /** What stands in the square at the front; an icon when left out. */
  cell?: string;
  detail?: string;
  /** The time of one pit stop. */
  stop?: boolean;
  /** Drivers whose names are written in their team's colour; the first one is what it is about. */
  drivers: number[];
}
/** The running order is showing a fight for a place between two or three cars, or the places won and lost. */
export type TowerMode = { place: number; cars: number } | 'gained' | null;
interface Span { from: number; to: number }

/** What a newcomer needs to know about some of race control's messages. */
const PLAIN: [when: RegExp, detail: string][] = [
  [/^overtake enabled/i, 'A driver within one second of the car ahead may use extra electric power to pass.'],
  [/^lapped cars/i, 'A car that is a lap behind may drive past and join the back of the queue.'],
];
/** First notes and closed cases change nothing for the viewer. They stay in the race data, under Officials. */
const MINOR = /noted$|no further action$|^overtake disabled/i;
const carsIn = (message: string) => [...message.matchAll(/(\d+) \([A-Z]{3}\)/g)].map((m) => Number(m[1]));
/** Messages about the same incident end with the same time of day. */
const codeOf = (message: string) => message.match(/\((\d\d:\d\d:\d\d)\)\s*$/)?.[1];

/** Which one gets the screen when two want it. The start, the finish and the big accidents come before everything. */
const RANK: Partial<Record<Graphic['kind'], number>> = { final: 92, control: 90, yellow: 90, safetyCar: 90, green: 90, penalty: 85, retirement: 82, lead: 80, overtake: 70, incident: 70, fastestLap: 60, pit: 55, laps: 50 };

/** Announcements that say the same as a moment of the race. */
const SAME: Partial<Record<Moment['kind'], BroadcastItem['kind'][]>> = { safetyCar: ['flag', 'raceControl'], penalty: ['penalty'], pit: ['pitStop'], fastestLap: ['fastestLap'], finish: ['flag'] };

const overlaps = (a: Span, b: Span) => a.from < b.to && b.from < a.to;

type Wish = Omit<Graphic, 'from' | 'to'> & { t: number; rank: number; length?: number; until?: number };

/** Everything worth a graphic: the moments of the race in plain words, and the announcements television adds to them. */
function candidates(facts: Facts): Wish[] {
  const { race, moments } = facts, spoken = moments.filter((m) => m.kind !== 'lead');
  const list = spoken.map((m): Wish => {
    const kind = m.kind === 'safetyCar' && race.trackStatus.some((s) => s.status === 'green' && Math.abs(s.t - m.t) < 2) ? 'green' : m.kind;
    return { id: m.id, kind, text: m.title, detail: m.detail, drivers: m.drivers, t: m.t, rank: m.importance === 1 ? 100 : kind === 'pit' ? 81 : RANK[kind] ?? 70 };
  });
  for (const b of race.broadcast ?? []) {
    // A pit stop is announced when the car leaves, long after the moment that tells about it.
    const near = (m: Moment) => b.t - m.t > -6 && b.t - m.t < (b.kind === 'pitStop' ? 40 : 6);
    if (spoken.some((m) => SAME[m.kind]?.includes(b.kind) && near(m) && (!b.drivers.length || !m.drivers.length || b.drivers.some((d) => m.drivers.includes(d))))) continue;
    const wish = announced(facts, b);
    if (wish) list.push({ id: b.id, drivers: b.drivers, t: b.t, rank: RANK[wish.kind] ?? 70, length: b.tEnd - b.t, ...wish });
  }
  return list.sort((a, b) => b.rank - a.rank || a.t - b.t);
}

/** The wording and look of one announcement, or nothing when it would only be noise. */
function announced({ race, byNumber, statusSpans, telemetry, index, leaders }: Facts, b: BroadcastItem): (Partial<Wish> & Pick<Wish, 'kind' | 'text'>) | null {
  const name = byNumber.get(b.drivers[0])?.lastName ?? '';
  switch (b.kind) {
    case 'newLeader': {
      const before = race.broadcast!.filter((x) => x.kind === 'newLeader' && x.t < b.t), known = leaders[0].driver === b.drivers[0] || before.some((x) => x.drivers[0] === b.drivers[0]);
      return { kind: 'lead', cell: '1', text: `${name} ${known ? 'leads again' : 'new race leader'}`, until: race.broadcast!.find((x) => x.kind === 'newLeader' && x.t > b.t)?.t };
    }
    case 'fastestLap': return { kind: 'fastestLap', text: `${name} fastest lap ${b.detail?.match(/[\d:.]+$/)?.[0] ?? ''}` };
    case 'penalty': return /served/i.test(b.title) ? null : { kind: 'penalty', text: `${name} ${b.title.toLowerCase()}`, detail: b.detail?.match(/: (.*[a-z]{4}.*)/)?.[1] };
    case 'pitStop': {
      // Only the cars at the front; the followed car's own stop is on its name strip.
      const pit = race.pits.find((x) => x.driver === b.drivers[0] && x.tIn < b.t && b.t < x.tOut + 5);
      return pit && telemetry.value(index.get(pit.driver)!, 'position', pit.tIn) <= 3 ? { kind: 'pit', text: b.title.replace(/ ([\d.]+) s$/, ' stops for $1 seconds'), detail: b.detail?.replace(' s ', ' seconds '), stop: true } : null;
    }
    case 'lapsToGo': { const [, count, text] = b.title.match(/^(\d+)\s+(.*)/) ?? []; return { kind: 'laps', cell: count, text: text ?? b.title }; }
    case 'finalLap': return { kind: 'final', text: b.title };
    case 'raceControl': return MINOR.test(b.title) ? null : { kind: 'control', text: b.title, detail: b.detail ?? PLAIN.find(([when]) => when.test(b.title))?.[1] };
    case 'flag': {
      if (/safety car/i.test(b.title)) return { kind: 'safetyCar', text: b.title, detail: b.detail };
      if (!/yellow/i.test(b.title)) return null;
      // Behind the safety car everybody is slow already, and a flag that is no longer shown is no news.
      const slow = statusSpans.find((x) => x.from <= b.t + 1 && b.t < x.to);
      return slow?.status === 'safetyCar' ? null : { kind: 'yellow', text: b.title, detail: b.detail, until: slow?.status === 'yellow' ? slow.to : b.tEnd };
    }
    default: return null;
  }
}

/** Gives every graphic its time on screen, one at a time. `pace` keeps them readable when the race plays fast. */
function schedule(facts: Facts, pace: number): Graphic[] {
  const placed: Graphic[] = [], rest = 0.5 * pace;
  for (const { t, rank, length: asked, until = Infinity, ...g } of candidates(facts)) {
    // Long enough to read, however fast the race plays.
    const length = Math.max(asked ?? 0, 4.5 + (g.detail?.length ?? 0) / 19) * pace, latest = t + (rank >= 80 ? 12 : rank >= 55 ? 8 : 4) * pace;
    for (let from = t; from <= latest;) {
      const to = Math.min(until, from + length), hit = placed.find((p) => overlaps({ from: from - rest, to: to + rest }, p));
      const end = hit ? hit.from - rest : to; // leave a little early for a bigger moment
      if (end - from >= Math.max(2.5 * pace, hit ? length * 0.65 : 0)) { placed.push({ ...g, from, to: end }); break; }
      if (!hit) break;
      from = hit.to + rest;
    }
  }
  return placed.sort((a, b) => a.from - b.from);
}

/**
 * When the running order shows a fight for a place, or the places won and lost, instead of the usual gaps. The first cars are
 * close on almost every lap, so their fight is shown when the lead changes hands and in the last laps.
 */
function towerPlan({ race, statusSpans }: Facts, pace: number) {
  const items = race.broadcast ?? [], late = race.leaderLapStart[race.laps - 3];
  const slow = statusSpans.filter((s) => s.status !== 'green' && s.status !== 'chequered');
  const battle = items.filter((b) => b.kind === 'battle' && b.tEnd - b.t >= 8 * pace && (b.place !== 1 || b.tEnd > late || items.some((x) => x.kind === 'newLeader' && x.t > b.t - 5 && x.t < b.tEnd + 5)))
    .map((b) => ({ from: b.t, to: b.tEnd, place: b.place ?? 1, cars: Math.min(3, Math.max(2, b.drivers.length)) }));
  const gained: Span[] = [];
  for (let lap = 5; lap < race.laps - 3; lap += 8) for (let k = lap; k < lap + 4; k++) {
    const from = race.leaderLapStart[k - 1] + 2, span = { from, to: from + 12 * pace };
    if (![...battle, ...slow].some((b) => overlaps(b, span))) { gained.push(span); break; }
  }
  return { battle, gained };
}

/** How fast the race is playing, for things that must stay up long enough to read. */
const usePace = () => useReplay((s) => Math.max(1, s.rate));
const inside = <T extends Span>(list: T[], t: number) => list.findLast((s) => s.from <= t && t < s.to);

export function useGraphic() {
  const facts = useFacts(), pace = usePace(), now = useNow(), focus = useReplay((s) => s.focus);
  const plan = useMemo(() => schedule(facts, pace), [facts, pace]), g = inside(plan, now);
  return g?.stop && g.drivers[0] === focus ? undefined : g;
}

export function useTowerMode(): TowerMode {
  const facts = useFacts(), pace = usePace(), now = useNow();
  const plan = useMemo(() => towerPlan(facts, pace), [facts, pace]);
  return inside(plan.battle, now) ?? (inside(plan.gained, now) ? 'gained' : null);
}

export interface Flag extends Span { driver: number; kind: 'penalty' | 'watch'; seconds?: number; about: string }

/** Cars with a penalty still to serve, or an incident the stewards are looking at. */
export function flagsOf({ race, byNumber, allHome }: Facts): Flag[] {
  const flags: Flag[] = [];
  for (const d of race.drivers) for (const p of d.penalties) {
    const stop = race.pits.find((x) => x.driver === d.number && x.tIn > p.t);
    flags.push({ driver: d.number, kind: 'penalty', seconds: p.seconds, from: p.t, to: stop?.tOut ?? allHome, about: stop ? `${p.seconds} second penalty to serve at his next stop` : `${p.seconds} second penalty, added to his time after the finish` });
  }
  for (const m of race.raceControl) {
    if (!/UNDER INVESTIGATION/.test(m.message)) continue;
    const code = codeOf(m.message), end = race.raceControl.find((x) => x.t > m.t && codeOf(x.message) === code)?.t ?? allHome, cars = [...new Set(carsIn(m.message))];
    for (const driver of cars) flags.push({ driver, kind: 'watch', from: m.t, to: end, about: `The stewards are looking at an incident between ${cars.map((c) => byNumber.get(c)?.lastName).join(' and ')}` });
  }
  return flags;
}
