import { useMemo } from 'react';
import { useReplay } from '../../store';
import type { DriverMeta } from '../../types';
import { NumberChip } from '../bits';
import { Icon } from '../icons';
import { useFacts, useStandings, useUi } from '../state';

/** The followed car keeps its team colour; the car it is compared with is always white. */
export const RIVAL = 'var(--ink)';

export function useCompared() {
  const { byNumber } = useFacts(), standings = useStandings();
  const focus = useReplay((s) => s.focus), picked = useUi((s) => s.rival);
  const auto = useMemo(() => {
    const cars = standings.filter((s) => s.state !== 'notStarted'), at = cars.findIndex((s) => s.driver.number === focus);
    return (cars[at - 1] ?? cars[at + 1] ?? standings[0]).driver.number;
  }, [standings, focus]);
  const rival = picked != null && picked !== focus ? picked : auto;
  return { me: byNumber.get(focus)!, rival: byNumber.get(rival)! };
}

export function DriverSelect({ label, driver, color, onChange, exclude }: { label: string; driver: DriverMeta; color?: string; onChange: (n: number) => void; exclude?: number }) {
  const { race, laps } = useFacts();
  return (
    <label className="press hover-wash relative flex h-9 min-w-0 items-center gap-2 bg-wash pr-2.5 pl-1.5 font-semibold focus-within:outline-2 focus-within:outline-accent">
      <span className="sr-only">{label}</span>
      {color ? <span className="num grid h-6 min-w-7 place-items-center px-1.5 text-xs font-extrabold text-night" style={{ background: color }}>{driver.number}</span> : <NumberChip driver={driver} className="h-6 min-w-7 px-1.5 text-xs" />}
      <span className="truncate">{driver.lastName}</span><Icon name="down" size="1rem" className="shrink-0 text-soft" />
      <select value={driver.number} onChange={(e) => onChange(Number(e.target.value))} className="absolute inset-0 cursor-pointer opacity-0">
        {race.drivers.filter((d) => d.number !== exclude && laps.get(d.number)!.length > 0).map((d) => <option key={d.number} value={d.number}>{d.firstName} {d.lastName}, {d.teamName}</option>)}
      </select>
    </label>
  );
}

/** The one row of controls above the charts: whose numbers, and compared with whom. */
export function CompareBar({ children }: { children?: React.ReactNode }) {
  const { me, rival } = useCompared(), setFocus = useReplay((s) => s.setFocus), set = useUi((s) => s.set);
  return (
    <div className="mb-4 flex flex-wrap items-center gap-2">
      <DriverSelect label="Driver" driver={me} onChange={setFocus} /><span className="text-soft">against</span>
      <DriverSelect label="Compare with" driver={rival} color="#fff8f2" exclude={me.number} onChange={(n) => set({ rival: n })} />
      <span className="flex-1" />{children}
    </div>
  );
}

export function DriverName({ driver }: { driver: DriverMeta }) {
  return <span className="inline-flex h-5 items-center gap-2 align-middle font-semibold"><span className="h-3.5 w-1 " style={{ background: driver.color }} />{driver.lastName}</span>;
}

export const range = (from: number, to: number, step = 1) => Array.from({ length: Math.floor((to - from) / step + 1e-9) + 1 }, (_, i) => from + i * step);

/** Safety car periods as lap numbers, for shading lap charts. */
export function useSlowLaps() {
  const { statusSpans, race } = useFacts();
  return useMemo(() => {
    const lapPoint = (t: number) => {
      const i = race.leaderLapStart.findLastIndex((s) => s <= t), a = race.leaderLapStart[i] ?? 0, b = race.leaderLapStart[i + 1] ?? a + 100;
      return Math.min(race.laps, i + 1 + (t - a) / (b - a) - 1); // laps completed
    };
    return statusSpans.filter((s) => s.status === 'safetyCar' || s.status === 'vsc' || s.status === 'red').map((s) => ({ from: lapPoint(s.from), to: lapPoint(s.to) }));
  }, [statusSpans, race]);
}
