import { memo, useEffect, useMemo, useRef, useState } from 'react';
import { fastestLap } from '../data';
import { smallPicture } from '../onboard';
import { useReplay } from '../store';
import type { DriverMeta } from '../types';
import { SeriesMark, TeamMark } from './badges';
import { Hint, Popover, readable } from './bits';
import { CAMERAS } from './cameras';
import { COMPOUND, STATUS, type Facts, type Standing } from './facts';
import { ordinal, plural, seconds } from './format';
import { flagsOf, useTowerMode, type Flag } from './graphics';
import { Icon } from './icons';
import { useFacts, useNow, usePhone, useStandings, useUi, type Column } from './state';

const slowed = (facts: Facts, now: number) => { const s = STATUS[facts.statusAt(now)]; return s && s.label !== 'Finished' ? s : null; };

/** "LAP 23/50", or what is happening instead of a lap, with a yellow strip while the race is slowed down. */
export function LapHeader() {
  const facts = useFacts(), { race, leaderLapAt, winnerFinish } = facts, now = useNow(), status = slowed(facts, now);
  return (
    <>
      <p className="num border-t border-line py-1 text-center text-[1.125rem] leading-6 whitespace-nowrap">
        {now < 0 ? <b>ON THE GRID</b> : now >= winnerFinish ? <b>RACE OVER</b> : <>LAP <b className="text-[1.25rem]">{leaderLapAt(now)}</b><span className="text-soft">/{race.laps}</span></>}
      </p>
      {status && <p role="status" className="flex h-[1.7rem] items-center justify-center bg-caution text-[0.9375rem] font-extrabold text-[#15151e]"><Hint term={status.label.toLowerCase()} label={status.label}>{status.about}</Hint></p>}
    </>
  );
}

export function gapLabel(s: Standing, mode: 'leader' | 'ahead', started: boolean) {
  if (s.state === 'finished' && s.place === 1) return 'Winner';
  if (s.state === 'notStarted') return 'Did not start';
  if (s.state === 'out') return 'Out';
  if (!started) return '';
  if (s.place === 1) return mode === 'leader' ? 'Leader' : '';
  if (mode === 'leader') return s.lapsDown > 0 ? `+${s.lapsDown} lap${s.lapsDown > 1 ? 's' : ''}` : s.gap == null ? '' : `+${seconds(s.gap)}`;
  return s.interval == null ? '' : `+${seconds(s.interval)}`;
}

export const COLUMNS: Record<Column, { name: string; short: string }> = {
  leader: { name: 'Gap to the leader', short: 'To leader' }, ahead: { name: 'Gap to the car ahead', short: 'To car ahead' },
  gained: { name: 'Places won and lost', short: 'Places' }, tyres: { name: 'Age of the tyres', short: 'Tyre age' },
};

/** Ten cars score points, so ten is where the short list ends. */
const TOP = 10;
/** A fight for a place: a heading, and a big gap between the cars in it. In rows. */
const HEAD = 1, GAP = 1.5;

/** The timing tower from the television picture: every car in order, with a live second picture under the one being followed. */
export function RunningOrder() {
  const standings = useStandings(), facts = useFacts(), now = useNow(), phone = usePhone(), mode = useTowerMode();
  const focus = useReplay((s) => s.focus), setFocus = useReplay((s) => s.setFocus);
  const column = useUi((s) => s.gapMode), all = useUi((s) => s.allCars), picture = useUi((s) => s.onboard), set = useUi((s) => s.set);
  const flags = useMemo(() => flagsOf(facts), [facts]);
  if (phone) return <PhoneOrder standings={standings} focus={focus} />;
  const official = now >= facts.allHome, started = now > 0, status = slowed(facts, now), gained = mode === 'gained' && !status, battle = mode && mode !== 'gained' && !status ? mode : null;
  // The extra lines take the place of cars at the bottom, so nothing else in the tower changes size.
  const gaps = battle ? battle.cars - 1 : 0, top = battle ? battle.place - 1 : 0, extra = battle ? HEAD + gaps * GAP : gained ? HEAD : 0, room = (all ? standings.length : TOP + 1) - Math.ceil(extra);
  const kept = standings.filter((s) => all || s.place <= TOP || s.driver.number === focus);
  const spare = new Set(extra ? kept.filter((s) => s.driver.number !== focus).slice(room - 1) : []);
  const shown = kept.filter((s) => !spare.has(s)), me = shown.findIndex((s) => s.driver.number === focus), mine = shown[me];
  const live = picture && !!mine && mine.state !== 'out' && mine.state !== 'notStarted';
  const rows = [...standings].sort((a, b) => a.index - b.index); // stable DOM order; rows move by transform
  const head = battle || gained ? HEAD : 0, slot = (i: number) => i + head + GAP * Math.min(gaps, Math.max(0, i - top));
  const show: Column = gained ? 'gained' : column, names = !started || (status?.label === 'Safety car' && show === 'leader');
  const purple = now < facts.allHome ? fastestLap(facts.race, now)?.driver : undefined;
  const count = kept.length;
  return (
    <section aria-label="Running order" className="tower pointer-events-auto flex h-full w-(--wide) flex-col" style={{ '--rows': count, '--shot': live ? 'calc(var(--wide) / 2.12)' : '0rem', '--strip': status ? '1.7rem' : '0rem' } as React.CSSProperties}>
      <header className="relative z-4 w-(--slim) bg-panel">
        <div className="grid h-[2.9rem] place-items-center"><SeriesMark className="h-[1.55rem]" /></div>
        <LapHeader />
      </header>
      <ol className="relative w-full" style={{ height: 'calc(var(--row) * var(--rows) + var(--shot))' }}>
        {(battle || gained) && <li className="graphic-in absolute top-0 left-0 grid w-(--slim) place-items-center bg-panel text-[0.9375rem] font-bold uppercase" style={{ height: 'var(--row)' }}>{battle ? `Battle for ${ordinal(battle.place)}` : 'Gained / lost'}</li>}
        {rows.map((s) => {
          const i = shown.indexOf(s), fighting = battle != null && i >= top && i <= top + gaps, away = s.state === 'out' || s.state === 'notStarted';
          const label = s.state === 'pit' ? 'IN PIT' : away ? 'OUT' : fighting ? '' : show === 'tyres' ? (s.tyreAge == null || !started ? '' : s.tyreAge ? plural(s.tyreAge, 'lap') : 'New')
            : show === 'gained' || names ? '' : gapLabel(s, official || show === 'leader' ? 'leader' : 'ahead', started);
          const flag = away ? undefined : flags.find((f) => f.driver === s.driver.number && now >= f.from && now < f.to);
          return (
            <Row key={s.driver.number} driver={s.driver} place={s.place} slot={i < 0 ? slot(shown.length - 1) : slot(i)} below={live && i > me} hidden={i < 0} state={s.state} focused={s.driver.number === focus} bright={fighting} compound={started ? s.compound : null} tyreAge={s.tyreAge}
              label={label} name={fighting || (names && !label)} won={show === 'gained' && started && !away && !fighting && s.driver.gridPosition != null ? s.driver.gridPosition - s.place : null}
              fastest={purple === s.driver.number} flag={flag} onPick={setFocus} />
          );
        })}
        {battle && Array.from({ length: gaps }, (_, k) => top + k + 1).map((i) => shown[i] && (
          <li key={i} className="num graphic-in absolute top-0 left-0 grid w-(--slim) place-items-center bg-panel text-[1.375rem] font-bold" style={{ height: `calc(var(--row) * ${GAP})`, transform: `translateY(calc(var(--row) * ${slot(i) - GAP}${live && me < i ? ' + var(--shot)' : ''}))` }}>
            {shown[i].state === 'pit' || shown[i].interval == null ? '–' : `+${seconds(facts.telemetry.value(shown[i].index, 'interval', Math.floor(now * 2) / 2), 2)}`}
          </li>
        ))}
        {live && <SmallPicture slot={slot(me) + 1} name={mine.driver.lastName} />}
      </ol>
      <footer className="flex h-7 w-(--slim) shrink-0 items-stretch bg-panel text-[0.75rem] font-semibold text-soft">
        {official || !started ? <p className="grid flex-1 place-items-center whitespace-nowrap" title={official ? 'Time penalties are added' : undefined}>{official ? 'Official result' : 'Start order'}</p> : <ColumnPicker />}
        <button type="button" aria-expanded={all} onClick={() => set({ allCars: !all })} className="hover-wash flex flex-1 items-center justify-center gap-1 border-l border-line whitespace-nowrap -outline-offset-2!">
          {all ? 'Top 10' : `All ${rows.length}`}<Icon name="down" size="0.875rem" className={all ? 'rotate-180' : ''} /></button>
      </footer>
      <PlacesAnnouncer facts={facts} standings={standings} focus={focus} />
    </section>
  );
}

/** What the column beside the names shows. */
function ColumnPicker() {
  const column = useUi((s) => s.gapMode), set = useUi((s) => s.set);
  return (
    <div className="flex flex-1 *:flex-1">
      <Popover label={`Showing: ${COLUMNS[column].name}`} align="left" className="w-56 text-sm" trigger="flex flex-1 items-center justify-center gap-1 whitespace-nowrap -outline-offset-2!" button={() => <><Icon name="swap" size="0.8125rem" />{COLUMNS[column].short}</>}>
        {(close) => <div role="radiogroup" aria-label="Beside the names">{(Object.keys(COLUMNS) as Column[]).map((c) => <button key={c} type="button" role="radio" aria-checked={c === column} onClick={() => { set({ gapMode: c }); close(); }} className={`press flex h-9 w-full items-center px-2.5 text-left ${c === column ? 'bg-ink text-night' : 'hover-wash text-ink'}`}>{COLUMNS[c].name}</button>)}</div>}
      </Popover>
    </div>
  );
}

/** The followed car's onboard picture. While the big picture is already on board it shows the television shot; a click swaps the two. */
function SmallPicture({ slot, name }: { slot: number; name: string }) {
  const camera = useReplay((s) => s.camera), setCamera = useReplay((s) => s.setCamera), set = useUi((s) => s.set);
  const canvas = useRef<HTMLCanvasElement>(null);
  const inside = CAMERAS.find((c) => c.mode === camera)?.group === 'On board';
  useEffect(() => {
    const out = canvas.current!;
    smallPicture.canvas = out;
    const observer = new ResizeObserver(([entry]) => {
      smallPicture.width = entry.contentRect.width;
      smallPicture.invalidate?.();
    });
    observer.observe(out);
    return () => { observer.disconnect(); smallPicture.canvas = null; smallPicture.width = 0; };
  }, []);
  return (
    <li className="group absolute inset-x-0 top-0 z-3 bg-black transition-transform duration-500 ease-(--ease-in-out)" style={{ height: 'var(--shot)', transform: `translateY(calc(var(--row) * ${slot}))` }}>
      <button type="button" onClick={() => setCamera(inside ? 'tv' : 'tcam')} aria-label={inside ? 'Switch the big picture to the TV cameras' : `Switch the big picture to ${name}'s car`} title={inside ? 'Click for the TV cameras' : 'Click to ride along'} className="block h-full w-full -outline-offset-2!">
        <canvas ref={canvas} className="block h-full w-full" />
      </button>
      <button type="button" onClick={() => set({ onboard: false })} aria-label="Hide the small picture" className="absolute top-1 right-1 grid h-6 w-6 place-items-center bg-night/80 opacity-0 transition-opacity duration-150 group-hover:opacity-100 focus-visible:opacity-100"><Icon name="close" size="0.875rem" /></button>
    </li>
  );
}

const Row = memo(function Row({ driver, place, slot, below, hidden, state, focused, bright, compound, tyreAge, label, name, won, fastest, flag, onPick }: {
  driver: DriverMeta; place: number; slot: number; below: boolean; hidden: boolean; state: Standing['state']; focused: boolean; bright: boolean; compound: Standing['compound']; tyreAge: number | null; label: string; name: boolean; won: number | null; fastest: boolean; flag?: Flag; onPick: (n: number) => void;
}) {
  const gone = state === 'out' || state === 'notStarted', white = focused || bright;
  const change = useRecentChange(place, gone);
  const tyres = compound && `${COMPOUND[compound].name} tyres, ${tyreAge ? `used for ${tyreAge} lap${tyreAge > 1 ? 's' : ''}` : 'new'}`;
  const cell = place === 1 && !gone ? 'bg-(--lead) text-white' : white ? 'bg-ink text-[#15151e]' : 'bg-night', full = name || focused;
  return (
    <li inert={hidden} className="absolute top-0 left-0 transition-[transform,opacity,width] duration-500 ease-(--ease-in-out)" style={{ height: 'var(--row)', width: focused ? 'var(--wide)' : 'var(--slim)', opacity: hidden ? 0 : 1, zIndex: focused || change > 0 ? 2 : 1, transform: `translateY(calc(var(--row) * ${slot}${below ? ' + var(--shot)' : ''}))` }}>
      <button type="button" disabled={state === 'notStarted'} onClick={() => onPick(driver.number)} aria-pressed={focused}
        aria-label={`${gone ? '' : `${place}. `}${driver.firstName} ${driver.lastName}, ${driver.teamName}. ${label}${won ? `${won > 0 ? 'Won' : 'Lost'} ${plural(Math.abs(won), 'place')}` : ''}${fastest ? '. Has the fastest lap' : ''}${flag ? `. ${flag.about}` : ''}${state === 'notStarted' ? '' : '. Follow this car'}`}
        className={`num flex h-full w-full items-stretch text-left -outline-offset-2! ${white ? 'bg-ink text-[#15151e]' : 'bg-panel hover:bg-raised'} ${state === 'notStarted' ? 'cursor-default' : ''} ${gone && !focused ? 'text-faint' : ''}`}>
        <span className={`grid w-[2.1rem] shrink-0 place-items-center text-[0.9375rem] font-semibold ${cell}`}>
          {gone ? '' : change ? <Arrow up={change > 0} className={`h-[0.6875rem] ${place === 1 ? '' : white ? (change > 0 ? 'text-(--up)' : 'text-(--down)') : change > 0 ? 'text-(--good)' : 'text-[#ff5a4f]'}`} /> : place}
        </span>
        <span className="grid w-[2.3rem] shrink-0 place-items-center" style={white ? { background: driver.color } : { opacity: gone ? 0.45 : 1 }}><TeamMark team={driver.team} color={white ? readable(driver.color) : undefined} /></span>
        <span className={`flex min-w-0 flex-1 items-center overflow-hidden pl-1.5 font-bold ${focused ? 'text-[1.0625rem] uppercase' : full ? 'text-[0.96875rem] tracking-[-0.015em] uppercase [font-stretch:100%]' : 'text-[1.0625rem]'}`}>{full ? driver.lastName : driver.code}</span>
        {won != null ? <span className={`flex w-12 shrink-0 items-center gap-1.5 text-[0.9375rem] font-semibold ${won ? '' : white ? 'opacity-60' : 'text-faint'}`}>{won ? <Arrow up={won > 0} className={`h-2.5 w-3 ${won > 0 ? (white ? 'text-(--up)' : 'text-(--good)') : white ? 'text-(--down)' : 'text-[#ff5a4f]'}`} /> : <span className="w-3 text-center">–</span>}{Math.abs(won)}</span>
          : <span className={`flex items-center pr-1.5 text-[0.9375rem] whitespace-nowrap ${state === 'pit' ? 'text-[0.8125rem] font-bold' : 'font-medium'}`}>{focused && (label === 'Leader' || label === 'Winner') ? '' : label}</span>}
        <span className={`grid w-[1.6rem] shrink-0 place-items-center text-[0.875rem] font-bold ${white ? 'bg-night' : ''}`} title={tyres || undefined} style={{ color: compound && !gone ? COMPOUND[compound].color : 'transparent' }}>{compound && !gone ? COMPOUND[compound].letter : ''}{tyres && !gone && <span className="sr-only">{tyres}</span>}</span>
      </button>
      {!hidden && !gone && (fastest || flag) && (
        <span className="absolute inset-y-0 left-full flex items-center">
          {flag && <span title={flag.about} className={`graphic-in grid h-full max-h-6 w-5 place-items-center text-[0.9375rem] font-black ${flag.kind === 'penalty' ? 'bg-(--lead) text-white' : 'bg-caution text-[#15151e]'}`}>!</span>}
          {fastest && <span title={`${driver.lastName} has the fastest lap so far`} className="graphic-in grid h-full max-h-6 w-5 place-items-center bg-(--fastest) text-white"><Icon name="timer" size="0.875rem" strokeWidth={2.75} /></span>}
        </span>
      )}
    </li>
  );
});

function Arrow({ up, className }: { up: boolean; className: string }) {
  return <svg viewBox="0 0 12 9" aria-hidden="true" className={className} fill="currentColor"><path d={up ? 'M6 0 12 9H0z' : 'M6 9 0 0h12z'} /></svg>;
}

/** +1 or -1 for a few seconds after a car gains or loses a place. */
function useRecentChange(place: number, off: boolean) {
  const [change, setChange] = useState(0);
  const before = useRef(place);
  useEffect(() => {
    if (before.current === place) return;
    setChange(off ? 0 : Math.sign(before.current - place));
    before.current = place;
    const id = setTimeout(() => setChange(0), 3500);
    return () => clearTimeout(id);
  }, [place, off]);
  return change;
}

/** Tells screen readers when the followed car changes place, without reading out the whole list. */
function PlacesAnnouncer({ facts, standings, focus }: { facts: Facts; standings: Standing[]; focus: number }) {
  const place = standings.find((s) => s.driver.number === focus)?.place;
  return <p className="sr-only" aria-live="polite">{facts.byNumber.get(focus)?.lastName} is in place {place}</p>;
}

/** On a phone the order becomes one row to swipe through. */
function PhoneOrder({ standings, focus }: { standings: Standing[]; focus: number }) {
  const setFocus = useReplay((s) => s.setFocus), now = useNow(), list = useRef<HTMLOListElement>(null);
  const place = standings.findIndex((s) => s.driver.number === focus);
  useEffect(() => { const box = list.current, item = box?.children[place] as HTMLElement | undefined; if (box && item) box.scrollTo({ left: item.offsetLeft - box.clientWidth / 2 + item.clientWidth / 2, behavior: 'smooth' }); }, [place]);
  return (
    <section aria-label="Running order" className="pointer-events-auto min-w-0">
      <div className="panel mx-3 flex items-stretch overflow-hidden *:h-auto! *:flex-1 *:border-0"><LapHeader /></div>
      <ol ref={list} className="scroller mt-1.5 flex gap-px px-3" style={{ scrollbarWidth: 'none' }}>
        {standings.filter((s) => s.state !== 'notStarted').map((s) => {
          const on = s.driver.number === focus, out = s.state === 'out';
          return (
            <li key={s.driver.number} className="shrink-0">
              <button type="button" aria-pressed={on} aria-label={`${s.place}. ${s.driver.lastName}`} onClick={() => setFocus(s.driver.number)}
                className={`num flex h-11 items-stretch pr-2.5 text-[0.9375rem] font-bold -outline-offset-2! ${on ? 'bg-ink text-[#15151e]' : 'bg-panel'} ${out ? 'text-faint' : ''}`}>
                <span className={`mr-2 grid w-8 place-items-center font-semibold ${s.place === 1 ? 'bg-(--lead) text-white' : on ? '' : 'bg-night'}`}>{out ? '' : s.place}</span>
                <span className="flex items-center gap-2"><span className="h-4 w-1" style={{ background: s.driver.color }} />{s.driver.code}<span className={`text-[0.8125rem] font-medium ${on ? '' : 'text-soft'}`}>{s.state === 'pit' ? 'Pits' : gapLabel(s, 'leader', now > 0)}</span></span>
              </button>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
