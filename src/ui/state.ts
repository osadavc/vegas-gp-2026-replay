import { createContext, use, useLayoutEffect, useMemo, useRef, useState, useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';
import { create } from 'zustand';
import { bigPicture } from '../onboard';
import { clock, onPicture, useReplay } from '../store';
import type { Facts } from './facts';

export type Tab = 'moments' | 'positions' | 'compare' | 'laps' | 'tyres' | 'track' | 'result';

export type Column = 'leader' | 'ahead' | 'gained' | 'tyres';

interface UiState {
  intro: boolean; help: boolean; drawer: boolean; tab: Tab;
  /** Second driver in every comparison; null follows whoever is next to the focused car. */
  rival: number | null;
  /** What the running order shows beside the names. */
  gapMode: Column;
  /** The running order shows every car instead of the top ten and the followed one. */
  allCars: boolean;
  /** The small live picture inside the running order. */
  onboard: boolean;
  set(partial: Partial<UiState>): void;
}
export const useUi = create<UiState>((set) => ({ intro: true, help: false, drawer: false, tab: 'moments', rival: null, gapMode: 'leader', allCars: true, onboard: true, set: (p) => set(p) }));

export const FactsContext = createContext<Facts | null>(null);
export const useFacts = () => use(FactsContext)!;

/** Race time for normal components: about ten times a second while playing. */
export const useNow = () => useReplay((s) => s.uiTime);

/** The car whose onboard camera fills the big picture, or null. The name goes in the same frame as the picture, and comes once two frames agree, so it never blinks or stands on the wrong car. */
export function useOnboard() {
  const [shown, setShown] = useState<number | null>(null);
  useLayoutEffect(() => {
    let last: number | null = null, id = 0;
    const look = () => {
      const seen = bigPicture.onboard;
      if (seen === last) return;
      cancelAnimationFrame(id);
      if (last !== null) flushSync(() => setShown(null));
      last = seen;
      if (seen !== null) id = requestAnimationFrame(() => {
        if (bigPicture.onboard === seen) flushSync(() => setShown(seen));
      });
    };
    look();
    const off = onPicture(look);
    return () => { off(); cancelAnimationFrame(id); };
  }, []);
  return shown;
}

/** Draw once per new race time, or when the instrument changes. */
export function useClockFrame(draw: (t: number) => void, deps: unknown[] = []) {
  const latest = useRef(draw);
  latest.current = draw;
  useLayoutEffect(() => {
    let last = clock.t;
    latest.current(last);
    return onPicture(() => {
      if (last !== clock.t) { last = clock.t; latest.current(last); }
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
}

/** The order of the cars right now, recomputed at the interface rate. */
export function useStandings() {
  const facts = useFacts(), now = useNow();
  return useMemo(() => facts.standingsAt(now), [facts, now]);
}

export function useMedia(query: string) {
  const list = useMemo(() => matchMedia(query), [query]);
  return useSyncExternalStore((cb) => { list.addEventListener('change', cb); return () => list.removeEventListener('change', cb); }, () => list.matches);
}
export const usePhone = () => useMedia('(max-width: 759px)');

/** Follow the car one place up or down from the current one. */
export function stepCar(facts: Facts, by: 1 | -1) {
  const { focus, setFocus } = useReplay.getState();
  const cars = facts.standingsAt(clock.t).filter((s) => s.state !== 'notStarted' && s.state !== 'out');
  if (!cars.length) return;
  const at = cars.findIndex((s) => s.driver.number === focus);
  setFocus(cars[at < 0 ? 0 : (at + by + cars.length) % cars.length].driver.number);
}

/** Start a little early, so the moment is seen happening. */
export const LEAD_IN = 4;
export function stepMoment(facts: Facts, by: 1 | -1) {
  const t = clock.t, { seek } = useReplay.getState();
  const stops = facts.moments.map((m) => Math.max(facts.race.tStart, m.t - LEAD_IN));
  const target = by > 0 ? stops.find((s) => s > t + 0.5) : stops.findLast((s) => s < t - 2.5);
  seek(target ?? (by > 0 ? facts.race.tEnd : facts.race.tStart));
}
