import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { clock, useReplay } from '../store';
import { STATUS, type Moment } from './facts';
import { clockSpoken, clockText, ordinal } from './format';
import { Icon, type IconName } from './icons';
import { LEAD_IN, useClockFrame, useFacts } from './state';

const MARK: Record<Moment['kind'], IconName> = {
  start: 'flag', finish: 'flag', lead: 'swap', overtake: 'swap', pit: 'pit', safetyCar: 'safety', yellow: 'warning',
  penalty: 'penalty', incident: 'warning', retirement: 'stop', fastestLap: 'timer', radio: 'radio',
};

interface Hover { x: number; t: number; moment?: Moment }

/** The whole race as one bar. Its colour is whoever was leading; the marks above are the moments worth seeing. */
export function Timeline() {
  const facts = useFacts(), { race, moments } = facts;
  const focus = useReplay((s) => s.focus), seek = useReplay((s) => s.seek);
  const box = useRef<HTMLDivElement>(null), head = useRef<HTMLDivElement>(null), veil = useRef<HTMLDivElement>(null);
  const [{ width, rem }, setSize] = useState({ width: 1200, rem: 16 });
  const [hover, setHover] = useState<Hover | null>(null);
  const dragging = useReplay((s) => s.scrubbing);
  const span = race.tEnd - race.tStart;
  const at = (t: number) => ((Math.min(race.tEnd, Math.max(race.tStart, t)) - race.tStart) / span) * 100;

  useLayoutEffect(() => {
    const ro = new ResizeObserver(([e]) => setSize({ width: e.contentRect.width, rem: parseFloat(getComputedStyle(document.documentElement).fontSize) }));
    ro.observe(box.current!);
    return () => ro.disconnect();
  }, []);

  useClockFrame((t) => {
    const p = at(t);
    head.current!.style.transform = `translateX(${p}%)`;
    veil.current!.style.transform = `translateX(${p}%)`;
    box.current!.setAttribute('aria-valuenow', String(Math.round(t)));
    box.current!.setAttribute('aria-valuetext', `Lap ${facts.leaderLapAt(t)}, ${clockSpoken(t)}`);
  }, [facts]);

  /**
   * Each thing is shown once. Leads are the bar's own colours and the safety car is the shaded part, so signs are left for
   * the biggest moments and the followed driver's own; the rest are dots. All of them answer to the pointer.
   */
  const marks = useMemo(() => {
    const px = (m: Moment) => (at(m.t) / 100) * width;
    const own: Moment[] = race.pits.filter((p) => p.driver === focus && !moments.some((m) => m.kind === 'pit' && m.drivers.length === 1 && m.drivers[0] === focus && Math.abs(m.t - p.tIn) < 5))
      .map((p) => ({ id: `own-${p.tIn}`, t: p.tIn, lap: p.lap, kind: 'pit', title: `${facts.byNumber.get(focus)!.lastName} stops for new tyres`, drivers: [focus], importance: 2 }));
    const all = [...moments, ...own].sort((a, b) => a.t - b.t);
    const onBar = (m: Moment) => m.kind === 'lead' || (m.kind === 'safetyCar' && m.importance === 1);
    const mine = (m: Moment) => m.drivers[0] === focus && (m.drivers.length === 1 || m.kind !== 'pit') && m.kind !== 'overtake';
    const rank = (m: Moment) => (m.kind === 'start' || m.kind === 'finish' ? 0 : m.importance === 1 ? 1 : 2);
    let signs: { m: Moment; x: number }[] = [];
    for (const m of all.filter((x) => !onBar(x) && (x.importance === 1 || mine(x))).sort((a, b) => rank(a) - rank(b))) {
      const next = [...signs.map((s) => s.m), m].sort((a, b) => a.t - b.t), x = spread(next.map(px), 1.4 * rem);
      if (next.every((n, i) => Math.abs(x[i] - px(n)) <= 0.55 * rem)) signs = next.map((n, i) => ({ m: n, x: x[i] }));
    }
    const dots: { m: Moment; x: number }[] = [];
    for (const m of all) {
      const x = px(m);
      if (!onBar(m) && signs.every((s) => s.m !== m && Math.abs(s.x - x) > 0.8 * rem) && x - (dots.at(-1)?.x ?? -99) > 0.4 * rem) dots.push({ m, x });
    }
    return { signs, dots, near: all.map((m) => ({ m, x: signs.find((s) => s.m === m)?.x ?? px(m) })) };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [facts, focus, width, rem]);

  /* Scrubbing: the bar follows the pointer exactly; moving away from it makes the same movement finer. */
  const drag = useRef<{ id: number; x: number; t: number; resume: boolean } | null>(null);
  const timeAt = (clientX: number) => { const r = box.current!.getBoundingClientRect(); return race.tStart + ((clientX - r.left) / r.width) * span; };
  const point = (clientX: number, t = timeAt(clientX)): Hover => {
    const x = Math.min(width, Math.max(0, clientX - box.current!.getBoundingClientRect().left));
    let near: Moment | undefined, best = 0.5 * rem;
    for (const k of marks.near) { const d = Math.abs(k.x - x) + (marks.signs.some((s) => s.m === k.m) ? 0 : 0.1 * rem); if (d < best) { best = d; near = k.m; } }
    return { x, t: Math.min(race.tEnd, Math.max(race.tStart, t)), moment: near };
  };
  useEffect(() => {
    const end = (e?: PointerEvent) => {
      const d = drag.current;
      if (!d || (e && d.id !== e.pointerId)) return;
      drag.current = null;
      seek(d.t);
      if (d.resume) useReplay.getState().play();
      if (e) setHover(null);
    };
    addEventListener('pointerup', end); addEventListener('pointercancel', end);
    return () => { removeEventListener('pointerup', end); removeEventListener('pointercancel', end); end(); };
  }, [seek]);

  const ticks = useMemo(() => race.leaderLapStart.map((t, i) => ({ t, lap: i + 1 })), [race]);
  const every = width < 32 * rem ? 10 : 5;

  return (
    <div className="relative touch-none select-none">
      <div ref={box} role="slider" tabIndex={0} aria-label="Race timeline" aria-valuemin={Math.round(race.tStart)} aria-valuemax={Math.round(race.tEnd)} aria-valuenow={Math.round(race.tStart)}
        className="group relative h-11 cursor-pointer"
        onPointerDown={(e) => {
          if (e.button || drag.current) return;
          e.currentTarget.setPointerCapture(e.pointerId);
          const mark = (e.target as HTMLElement).closest<HTMLElement>('[data-mark]'), t = mark ? Number(mark.dataset.mark) - LEAD_IN : timeAt(e.clientX);
          drag.current = { id: e.pointerId, x: e.clientX, t, resume: clock.playing };
          useReplay.getState().pause(); seek(t, true); setHover(point(e.clientX, t));
        }}
        onPointerMove={(e) => {
          const d = drag.current;
          if (!d) { if (e.pointerType === 'mouse') setHover(point(e.clientX)); return; }
          if (e.pointerId !== d.id || e.clientX === d.x) return;
          const r = box.current!.getBoundingClientRect(), away = Math.max(0, r.top - e.clientY - 40, e.clientY - r.bottom - 40);
          d.t = away ? d.t + ((e.clientX - d.x) / r.width) * span / (1 + away / 30) : timeAt(e.clientX);
          d.t = Math.min(race.tEnd, Math.max(race.tStart, d.t)); d.x = e.clientX;
          seek(d.t, true); setHover({ ...point(e.clientX, d.t), x: (at(d.t) / 100) * r.width });
        }}
        onPointerLeave={() => { if (!drag.current) setHover(null); }}>

        {/* Who was leading */}
        <div className="absolute inset-x-0 top-[1.375rem] h-2 overflow-hidden bg-wash">
          {facts.leaders.map((l) => <div key={l.from} className="absolute inset-y-0" style={{ left: `${at(l.from)}%`, width: `max(2px, calc(${at(l.to) - at(l.from)}% + 0.5px))`, background: facts.byNumber.get(l.driver)!.color }} />)}
          <div ref={veil} className="absolute inset-0 bg-panel/65" />
        </div>
        {hover && <div className="pointer-events-none absolute top-[1.375rem] h-2 w-0.5 bg-ink/80" style={{ left: hover.x - 1 }} />}

        {/* Moments */}
        {marks.dots.map(({ m, x }) => <span key={m.id} data-mark={m.t} className={`absolute top-[0.875rem] left-0 -ml-[0.125rem] h-[0.3125rem] w-1 ${hover?.moment === m ? 'bg-ink' : 'bg-faint'}`} style={{ transform: `translateX(${x}px)` }} />)}
        {marks.signs.map(({ m, x }) => (
          <span key={m.id} data-mark={m.t} className="absolute top-0 left-0 -ml-[0.5625rem] h-[1.375rem] w-[1.125rem]" style={{ transform: `translateX(${x}px)` }}>
            <span className={`block transition-transform duration-150 ease-(--ease-out) ${hover?.moment === m ? '-translate-y-0.5' : ''}`}><MarkBadge moment={m} color={facts.byNumber.get(m.drivers[0])?.color} size="1.125rem" /></span>
          </span>
        ))}

        {/* Laps, and the periods the race was slowed down */}
        {facts.statusSpans.filter((s) => s.status === 'safetyCar' || s.status === 'vsc' || s.status === 'red').map((s) => (
          <span key={s.from} className="absolute bottom-0 grid h-3 place-items-center overflow-hidden bg-caution text-[0.625rem] leading-none font-extrabold whitespace-nowrap text-[#15151e] uppercase" style={{ left: `${at(s.from)}%`, width: `${at(s.to) - at(s.from)}%` }}>{STATUS[s.status]!.label}</span>
        ))}
        {ticks.map(({ t, lap }) => (lap % every === 0 || lap === 1) && (
          <span key={lap} className={`num absolute bottom-0 w-10 -translate-x-1/2 text-center text-[0.6875rem] leading-3 font-medium text-faint ${facts.statusSpans.some((s) => s.status === 'safetyCar' && t > s.from - 70 && t < s.to + 70) ? 'hidden' : ''}`} style={{ left: `${at(t)}%` }}>{lap === 1 ? 'Lap 1' : lap}</span>
        ))}

        {/* Playhead */}
        <div ref={head} className="pointer-events-none absolute inset-x-0 top-[1.375rem] h-2">
          <span className={`absolute top-[-0.4375rem] left-0 h-[0.9375rem] w-1.5 -translate-x-1/2 bg-ink shadow-[0_0_0_2px_var(--panel)] transition-transform duration-150 ease-(--ease-out) ${dragging ? 'scale-x-150' : 'group-hover:scale-x-125'}`} />
        </div>
      </div>
      {hover && <Preview hover={hover} width={width} rem={rem} />}
    </div>
  );
}

/** Moves points apart until they are `room` from each other, each as little as possible. `xs` is sorted. */
function spread(xs: number[], room: number) {
  const blocks: { sum: number; n: number }[] = [];
  xs.forEach((x, i) => {
    let b = { sum: x - i * room, n: 1 };
    while (blocks.length && blocks.at(-1)!.sum / blocks.at(-1)!.n > b.sum / b.n) { const p = blocks.pop()!; b = { sum: p.sum + b.sum, n: p.n + b.n }; }
    blocks.push(b);
  });
  return blocks.flatMap((b) => Array<number>(b.n).fill(b.sum / b.n)).map((y, i) => y + i * room);
}

const tone = (m: Moment) => (m.kind === 'safetyCar' || m.kind === 'yellow' ? 'bg-caution text-[#231a00]' : m.kind === 'start' || m.kind === 'finish' ? 'bg-ink text-night' : m.importance === 1 ? 'bg-(--lead) text-white' : 'bg-raised text-ink');

/** The sign for one kind of moment. */
function MarkBadge({ moment: m, color, size }: { moment: Moment; color?: string; size: string }) {
  const ring = color && (m.kind === 'pit' || m.kind === 'lead' || m.kind === 'overtake');
  return <span className={`grid shrink-0 place-items-center ${tone(m)}`} style={{ width: size, height: size, boxShadow: ring ? `inset 0 -0.125rem 0 ${color}` : undefined }}><Icon name={MARK[m.kind]} size={`calc(${size} * 0.58)`} strokeWidth={2.5} /></span>;
}

/** What was happening at the point under the pointer. */
function Preview({ hover, width, rem }: { hover: Hover; width: number; rem: number }) {
  const facts = useFacts();
  const t = hover.moment ? hover.moment.t + (hover.moment.kind === 'lead' ? 1 : 0) : hover.t;
  const focus = useReplay((s) => s.focus), order = facts.standingsAt(t), first = order[0], me = order.find((s) => s.driver.number === focus);
  const half = 7.5 * rem, over = t >= facts.winnerFinish;
  return (
    <div className="panel bg-raised! pointer-events-none absolute bottom-[calc(100%+0.75rem)] left-0 z-30 w-60 p-3" style={{ transform: `translateX(${Math.min(width - half * 2 + 8, Math.max(-8, hover.x - half))}px)` }}>
      <p className="num flex justify-between text-xs text-soft"><span>{t < 0 ? 'On the grid' : over ? 'After the finish' : `Lap ${facts.leaderLapAt(t)}`}</span><span>{clockText(t)}</span></p>
      {hover.moment && <p className="mt-1 leading-snug font-bold">{hover.moment.title}</p>}
      <p className="mt-1.5 flex items-center gap-2 text-[0.8125rem]"><span className="h-3.5 w-1" style={{ background: first.driver.color }} /><span><span className="font-semibold">{first.driver.lastName}</span> {t < 0 ? 'starts first' : over ? 'wins' : 'leading'}</span></p>
      {me && me !== first && <p className="mt-0.5 flex items-center gap-2 text-[0.8125rem]"><span className="h-3.5 w-1" style={{ background: me.driver.color }} /><span><span className="font-semibold">{me.driver.lastName}</span> {me.state === 'out' ? 'out' : ordinal(me.place)}</span></p>}
    </div>
  );
}
