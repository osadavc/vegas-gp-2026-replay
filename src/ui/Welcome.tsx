import { motion } from 'motion/react';
import { useMemo, useRef, useEffect } from 'react';
import { useReplay } from '../store';
import { SeriesMark } from './badges';
import { EASE } from './bits';
import { longDate } from './format';
import { Icon } from './icons';
import { OUTLINE } from './outline';
import { useUi } from './state';

/** Loading screen and introduction in one: the track draws itself as things load, then the race appears behind the words. */
export function Welcome({ error }: { error: string | null }) {
  const { race, ready, loadProgress, loadLabel, play, seek } = useReplay();
  const set = useUi((s) => s.set);
  const go = (t?: number) => { if (t != null) seek(t); set({ intro: false }); play(); };
  const main = useRef<HTMLButtonElement>(null);
  useEffect(() => { if (ready) main.current?.focus({ focusVisible: false } as FocusOptions); }, [ready]);
  const facts = useMemo(() => {
    if (!race) return null;
    const second = race.drivers.find((d) => d.finishPosition === 2), finish = race.events.find((e) => e.kind === 'finish')?.t;
    return { started: new Set(race.lapRows.map((r) => r.driver)).size, margin: second && parseFloat(second.gapToWinner.replace('+', '')), finish };
  }, [race]);
  const lastLaps = race?.leaderLapStart.at(-5);
  const done = ready ? 1 : Math.min(0.99, loadProgress);

  return (
    <motion.div exit={{ opacity: 0 }} transition={{ duration: 0.35, ease: EASE }} className="absolute inset-0 z-50 overflow-hidden" role="dialog" aria-modal="true" aria-label="Las Vegas Grand Prix replay">
      <div className="absolute inset-0 bg-night transition-opacity duration-1000 ease-(--ease-out)" style={{ opacity: ready ? 0 : 1 }} />
      <div className="absolute inset-0 bg-linear-to-r from-night/92 via-night/70 to-transparent max-[759px]:bg-linear-to-t" />
      <svg viewBox={`-30 -30 ${OUTLINE.width + 60} ${OUTLINE.height + 60}`} aria-hidden="true" className="absolute top-1/2 right-[7vw] h-[62vh] -translate-y-1/2 transition-opacity duration-700 max-[759px]:top-[6vh] max-[759px]:right-1/2 max-[759px]:h-[38vh] max-[759px]:translate-x-1/2 max-[759px]:translate-y-0" style={{ opacity: ready ? 0 : 1 }}>
        <path d={OUTLINE.d} fill="none" stroke="var(--wash)" strokeWidth="22" strokeLinejoin="round" />
        <path d={OUTLINE.d} pathLength={1} fill="none" stroke="var(--lead)" strokeWidth="22" strokeLinejoin="round" strokeLinecap="round" strokeDasharray="1 1" style={{ strokeDashoffset: 1 - done, transition: 'stroke-dashoffset 500ms var(--ease-out)' }} />
      </svg>
      <div className="absolute inset-y-0 left-[7vw] flex max-w-[36rem] flex-col justify-center max-[759px]:inset-x-6 max-[759px]:left-6 max-[759px]:justify-end max-[759px]:pb-14">
        <SeriesMark className="mb-7 h-9 self-start" />
        <h1 className="text-[clamp(2.75rem,5.6vw,5.5rem)] leading-[0.94] font-[850] tracking-[-0.02em] uppercase">Las Vegas<br />Grand Prix</h1>
        {race && <p className="mt-6 flex h-9 items-stretch self-start bg-panel text-[0.9375rem] font-bold uppercase"><span aria-hidden="true" className="chequers w-9" /><span className="self-center px-3.5 whitespace-nowrap">{longDate(race.dateLocal)}</span></p>}
        <p className="mt-5 max-w-[30rem] text-lg leading-relaxed text-pretty text-soft">
          {race && facts
            ? <>{facts.started} cars race {race.laps} laps through the city at night.{facts.finish && facts.margin ? <> After {Math.floor(facts.finish / 3600)} hour {Math.floor(facts.finish / 60) % 60} minutes, first and second are {facts.margin.toFixed(1)} seconds apart.</> : null}</>
            : 'The whole race, rebuilt from its timing data.'}
        </p>
        <div className="mt-8 flex min-h-14 items-center">
          {error ? (
            <div role="alert"><p className="font-semibold">{error}</p><button type="button" onClick={() => location.reload()} className="btn press mt-2 bg-raised">Try again</button></div>
          ) : ready ? (
            <motion.div initial={{ opacity: 0, transform: 'translateY(8px)' }} animate={{ opacity: 1, transform: 'translateY(0px)' }} transition={{ duration: 0.4, ease: EASE }} className="flex flex-wrap items-center gap-2">
              <button ref={main} type="button" onClick={() => go()} className="press flex h-14 items-center gap-3 bg-(--lead) pr-7 pl-6 text-lg font-bold whitespace-nowrap text-white hover:brightness-115"><Icon name="play" solid strokeWidth={1.5} />Watch the race</button>
              {lastLaps != null && <button type="button" onClick={() => go(lastLaps)} className="btn press hover-wash h-14! px-5! text-base">Jump to the last 5 laps</button>}
            </motion.div>
          ) : (
            <div role="progressbar" aria-label="Loading the race" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(done * 100)} className="flex items-baseline gap-3">
              <span className="num text-3xl font-bold">{Math.round(done * 100)}%</span><span className="text-base text-soft">{loadLabel}</span>
            </div>
          )}
        </div>
        <p className="mt-6 max-w-[30rem] text-soft transition-opacity duration-500 max-[759px]:hidden" style={{ opacity: ready ? 1 : 0 }}>Pick any name to ride with that driver. Drag the bar at the bottom to go to any moment. Its colour shows who was leading.</p>
      </div>
    </motion.div>
  );
}
