import { useMemo, useRef, type ReactNode } from 'react';
import { useReplay } from '../store';
import type { DriverMeta, PitRow } from '../types';
import { TeamMark } from './badges';
import { readable, textColor, Tyre } from './bits';
import { TurnSign } from './Banner';
import { COMPOUND, type Standing } from './facts';
import { lapTime, plural, seconds } from './format';
import { flagsOf } from './graphics';
import { Icon } from './icons';
import { stepCar, useClockFrame, useFacts, useNow, useOnboard, usePhone, useStandings } from './state';

const MAX_RPM = 15000;
const onTrack = (s: Standing) => s.state !== 'out' && s.state !== 'notStarted';

/** The followed car in one line, like the name strip on television: place, name, number, and what the driver is doing. */
export function FocusCard() {
  const facts = useFacts(), standings = useStandings(), now = useNow(), phone = usePhone(), onboard = useOnboard();
  const focus = useReplay((s) => s.focus);
  const flags = useMemo(() => flagsOf(facts), [facts]);
  const at = standings.findIndex((s) => s.driver.number === focus), me = standings[at];
  if (!me) return null;
  const { driver } = me, running = onTrack(me);
  const pit = facts.race.pits.find((p) => p.driver === focus && now >= p.tIn && now < p.tOut + 5);
  const penalty = flags.find((f) => f.driver === focus && f.kind === 'penalty' && now >= f.from && now < f.to);
  const place = <span className={`num grid shrink-0 place-items-center font-bold ${me.place === 1 && running ? 'bg-(--lead) text-white' : 'bg-night'}`}>{running ? me.place : 'Out'}</span>;
  const guest = onboard === null || onboard === me.index ? undefined : facts.race.drivers.find((d) => facts.index.get(d.number) === onboard);
  if (phone) return (
    <div className="relative mx-3">
      {guest && <OnBoard driver={guest} className="bottom-[calc(100%+0.5rem)]" />}
      <section aria-label="Followed car" className="panel pointer-events-auto flex h-14 items-stretch overflow-hidden *:first:w-12 *:first:text-xl">
        {place}
        <div className="flex min-w-0 flex-1 flex-col justify-center pl-3"><h2 className="truncate text-[1.0625rem] leading-tight font-extrabold uppercase" style={{ color: textColor(driver.color) }}>{driver.lastName}</h2><p className="truncate text-xs leading-tight text-soft">{guest ? 'Following' : driver.teamName}</p></div>
        <div className="flex items-center"><PhoneSpeed index={me.index} /><Step by={-1} /><Step by={1} /></div>
      </section>
    </div>
  );
  return (
    <section aria-label="Followed car" className="group pointer-events-auto relative">
      <TurnSign index={guest ? onboard! : me.index} />
      {guest && <OnBoard driver={guest} className={`transition-transform duration-150 ease-(--ease-out) group-focus-within:-translate-y-[2.75rem] group-hover:-translate-y-[2.75rem] [@media(hover:none)]:-translate-y-[2.75rem] ${penalty ? 'bottom-[calc(100%+2.25rem)]' : 'bottom-[calc(100%+0.5rem)]'}`} />}
      {penalty && <p title={penalty.about} className="num absolute bottom-full left-0 flex h-7 items-center bg-(--lead) px-3 text-[0.8125rem] font-bold text-white uppercase">{penalty.seconds} second penalty{/at his next stop/.test(penalty.about) && ' to serve'}</p>}
      <div className="absolute inset-x-0 bottom-full flex h-11 translate-y-1 items-stretch bg-raised opacity-0 transition-[opacity,transform] duration-150 ease-(--ease-out) group-focus-within:translate-y-0 group-focus-within:opacity-100 group-hover:translate-y-0 group-hover:opacity-100 [@media(hover:none)]:translate-y-0 [@media(hover:none)]:opacity-100">
        <Neighbour by={-1} standing={running ? standings[at - 1] : undefined} gap={me.interval} />
        <dl className="num flex flex-1 items-center justify-center gap-5 border-x border-line px-3 text-[0.8125rem] leading-tight whitespace-nowrap [&_dd]:font-semibold [&_dt]:text-[0.75rem] [&_dt]:text-soft">
          <div><dt>Last lap</dt><dd>{lapTime(facts.lastLap(focus, now)?.time)}</dd></div>
          <div><dt>Best lap</dt><dd>{lapTime(facts.bestLap(focus, now)?.time)}</dd></div>
        </dl>
        <Neighbour by={1} standing={running && standings[at + 1] && onTrack(standings[at + 1]) ? standings[at + 1] : undefined} gap={standings[at + 1]?.interval ?? null} />
      </div>
      <div className="panel flex h-[4.125rem] items-stretch overflow-hidden *:first:w-12 *:first:text-[1.75rem]">
        {place}
        <div className="relative flex w-[15.5rem] items-center justify-between gap-2 pr-3 pl-3" style={{ background: `linear-gradient(90deg, transparent 45%, color-mix(in srgb, ${driver.color} 34%, transparent))` }}>
          <div className="min-w-0 leading-none">
            <p className="text-[0.8125rem] whitespace-nowrap text-soft">{guest && 'Following '}{driver.firstName}</p>
            <h2 className="mt-px truncate text-[1.375rem] leading-[1.1] font-extrabold uppercase" style={{ color: textColor(driver.color) }}>{driver.lastName}</h2>
            <p className="mt-0.5 flex h-3.5 items-center gap-1.5 text-[0.71875rem] font-semibold whitespace-nowrap uppercase">{driver.teamName}<TeamMark team={driver.team} scale={0.7} /></p>
          </div>
          <span aria-label={`Car number ${driver.number}`} className="num text-[2.375rem] leading-none font-black tracking-tight" style={{ color: textColor(driver.color) }}>{driver.number}</span>
        </div>
        {pit ? <PitClock pit={pit} /> : running && me.state !== 'finished' ? <Controls index={me.index} color={driver.color} tyre={me.compound && <TyreAge standing={me} />} /> : null}
      </div>
    </section>
  );
}

/** Names the car we ride in when it is not the followed one. A tag of its own, clear of the strip, because it belongs to the picture. */
function OnBoard({ driver, className }: { driver: DriverMeta; className: string }) {
  return (
    <p key={driver.number} className={`panel num absolute left-0 flex h-8 items-center gap-2 pr-3 text-[0.9375rem] leading-none whitespace-nowrap ${className}`}>
      <span className="grid h-full w-8 place-items-center" style={{ background: driver.color, color: readable(driver.color) }}><Icon name="tv" size="1rem" /></span>
      <span className="text-[0.8125rem] font-semibold">On board:</span>
      <strong className="font-extrabold uppercase" style={{ color: textColor(driver.color) }}>{driver.lastName} {driver.number}</strong>
    </p>
  );
}

function TyreAge({ standing: { compound, tyreAge } }: { standing: Standing }) {
  return (
    <div className="flex w-[5.75rem] items-center gap-2 border-l border-line pl-3" title={`${COMPOUND[compound!].name} tyres. ${COMPOUND[compound!].about}.`}>
      <Tyre compound={compound} size="1.625rem" />
      <p className="num text-[0.8125rem] leading-tight font-semibold">{COMPOUND[compound!].name}<span className="block text-[0.75rem] font-normal text-soft">{tyreAge == null ? '' : tyreAge ? plural(tyreAge, 'lap') : 'New'}</span></p>
    </div>
  );
}

/** Gear, speed, pedals and engine speed. Drawn every frame without React. */
function Controls({ index, color, tyre }: { index: number; color: string; tyre: ReactNode }) {
  const { telemetry } = useFacts();
  const speed = useRef<HTMLSpanElement>(null), gear = useRef<HTMLSpanElement>(null), revs = useRef<HTMLSpanElement>(null), gas = useRef<HTMLSpanElement>(null), brake = useRef<HTMLSpanElement>(null);
  const shown = useRef({ speed: -1, gear: -1 });
  useClockFrame((t) => {
    const v = Math.round(telemetry.value(index, 'speed', t)), g = telemetry.value(index, 'gear', t);
    if (v !== shown.current.speed) { shown.current.speed = v; speed.current!.textContent = String(v); }
    if (g !== shown.current.gear) { shown.current.gear = g; gear.current!.textContent = g ? String(g) : 'N'; }
    revs.current!.style.transform = `scaleX(${Math.min(1, telemetry.value(index, 'rpm', t) / MAX_RPM)})`;
    gas.current!.style.transform = `scaleX(${Math.min(1, telemetry.value(index, 'throttle', t) / 100)})`;
    brake.current!.style.transform = `scaleX(${Math.min(1, telemetry.value(index, 'brake', t) / 100)})`;
  }, [index, telemetry]);
  return (
    <div className="relative flex items-stretch pr-3">
      <span title="Engine speed" className="absolute inset-x-0 top-0 h-[0.3125rem] overflow-hidden bg-wash"><span ref={revs} className="block h-full origin-left" style={{ background: textColor(color), transform: 'scaleX(0)' }} /></span>
      <p className="num grid w-[5.25rem] content-center justify-items-center pt-1 leading-none"><span ref={speed} className="text-[1.75rem] leading-none font-bold tracking-tight" /><span className="mt-1 text-[0.75rem] text-soft">km/h</span></p>
      <p className="num grid w-9 content-center justify-items-center pt-1 leading-none"><span ref={gear} className="text-[1.75rem] leading-none font-bold" /><span className="mt-1 text-[0.75rem] text-soft">Gear</span></p>
      <div className="grid w-[8rem] content-center gap-2 pt-1 pr-4 pl-4 text-[0.75rem] leading-none text-soft"><Pedal ref={gas} name="Gas" color="var(--good)" /><Pedal ref={brake} name="Brake" color="var(--bad)" /></div>
      {tyre}
    </div>
  );
}

function Pedal({ ref, name, color }: { ref: React.Ref<HTMLSpanElement>; name: string; color: string }) {
  return <p className="flex items-center gap-2"><span className="w-8">{name}</span><span className="h-2 flex-1 overflow-hidden bg-wash"><span ref={ref} className="block h-full origin-left" style={{ background: color, transform: 'scaleX(0)' }} /></span></p>;
}

/** In the pits the speed says little, so the clocks take its place: the whole visit, and the part standing still. */
function PitClock({ pit }: { pit: PitRow }) {
  const facts = useFacts(), still = useMemo(() => facts.stopClock(pit), [facts, pit]);
  const lane = useRef<HTMLSpanElement>(null), stop = useRef<HTMLSpanElement>(null), now = useNow();
  const done = still != null && now > still.to;
  useClockFrame((t) => {
    lane.current!.textContent = seconds(t >= pit.tOut ? pit.laneSeconds : Math.max(0, t - pit.tIn));
    if (stop.current && still) stop.current.textContent = t < still.from ? '–' : seconds(t > still.to ? pit.stopSeconds ?? still.to - still.from : t - still.from);
  }, [pit, still]);
  return (
    <dl className="num flex items-stretch text-[1.75rem] leading-none font-bold [&_dt]:text-[0.8125rem] [&_dt]:leading-tight [&_dt]:font-semibold">
      <div className="flex w-[9rem] items-center justify-between gap-3 px-4" title="Time since the car drove into the pit lane"><dt>In pit</dt><dd><span ref={lane} /></dd></div>
      {still && <div className={`flex w-[9.5rem] items-center justify-between gap-3 border-l border-line px-4 transition-colors duration-200 ${done ? 'text-(--good)' : ''}`} title="Time standing still while the wheels are changed"><dt>Stop<br />time</dt><dd><span ref={stop} /></dd></div>}
    </dl>
  );
}

function Step({ by }: { by: 1 | -1 }) {
  const facts = useFacts();
  return <button type="button" className="btn btn-icon press shrink-0 text-soft" aria-label={by < 0 ? 'Follow the car in front' : 'Follow the car behind'} onClick={() => stepCar(facts, by)}><Icon name={by < 0 ? 'left' : 'right'} /></button>;
}

/** The car in front or behind, which is also the button that switches to it. */
function Neighbour({ by, standing, gap }: { by: 1 | -1; standing?: Standing; gap: number | null }) {
  const facts = useFacts(), side = by < 0 ? 'ahead' : 'behind';
  return (
    <button type="button" onClick={() => stepCar(facts, by)} title={by < 0 ? 'Follow the car in front (up arrow)' : 'Follow the car behind (down arrow)'}
      className={`hover-wash flex w-[9.5rem] min-w-0 items-center gap-1.5 px-2 leading-tight -outline-offset-2! ${by < 0 ? 'text-left' : 'flex-row-reverse text-right'}`}>
      <Icon name={by < 0 ? 'left' : 'right'} className="shrink-0 text-soft" />
      <span className="min-w-0">
        <span className="block truncate text-[0.8125rem] font-semibold">{standing?.driver.lastName ?? 'Nobody'}</span>
        <span className="num block text-[0.75rem] text-soft">{standing && gap != null ? `${seconds(gap)} s ${side}` : side}</span>
      </span>
    </button>
  );
}

function PhoneSpeed({ index }: { index: number }) {
  const { telemetry } = useFacts();
  const speed = useRef<HTMLSpanElement>(null);
  useClockFrame((t) => { speed.current!.textContent = String(Math.round(telemetry.value(index, 'speed', t))); }, [index, telemetry]);
  return <p className="num pr-1 text-right leading-none"><span ref={speed} className="text-2xl font-bold tracking-tight" /><br /><span className="text-xs text-soft">km/h</span></p>;
}
