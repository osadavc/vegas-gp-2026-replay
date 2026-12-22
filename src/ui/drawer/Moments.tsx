import { useEffect, useMemo, useRef, useState } from 'react';
import { useReplay } from '../../store';
import { calmCaps, clockText, seconds } from '../format';
import { LEAD_IN, useFacts, useNow } from '../state';

const FILTERS = [
  { id: 'highlights', name: 'Highlights', about: 'The moments that shaped the race.' },
  { id: 'passes', name: 'Passes', about: 'Every pass on the track and every change of leader. When and where is measured; which side a car passes on in the picture is mostly estimated.' },
  { id: 'pits', name: 'Pit stops', about: 'Each visit to the pits for new tyres.' },
  { id: 'officials', name: 'Officials', about: 'Messages race control sent to the teams, word for word.' },
  { id: 'radio', name: 'Radio', about: 'When a driver’s radio message was broadcast. The data does not say what was said.' },
] as const;

interface Item { key: string; t: number; lap: number | null; title: string; detail?: string; colors: string[] }

export function Moments() {
  const facts = useFacts(), { race, moments, byNumber, leaderLapAt } = facts;
  const [filter, setFilter] = useState<(typeof FILTERS)[number]['id']>('highlights');
  const now = useNow(), seek = useReplay((s) => s.seek), setFocus = useReplay((s) => s.setFocus);
  const items = useMemo<Item[]>(() => {
    const color = (n: number) => byNumber.get(n)?.color ?? 'var(--faint)';
    if (filter === 'officials') return race.raceControl.filter((m) => m.t >= race.tStart && m.t <= race.tEnd).map((m, i) => ({ key: `rc${i}`, t: m.t, lap: m.lap, title: calmCaps(m.message), colors: m.driver ? [color(m.driver)] : [] }));
    if (filter === 'pits') return race.pits.toSorted((a, b) => a.tIn - b.tIn).map((p, i) => ({ key: `p${i}`, t: p.tIn, lap: p.lap, title: `${byNumber.get(p.driver)?.lastName} stops`, detail: p.stopSeconds != null ? `${seconds(p.stopSeconds)} seconds standing still` : undefined, colors: [color(p.driver)] }));
    const list = filter === 'highlights' ? moments : race.events.filter((e) => (filter === 'radio' ? e.kind === 'radio' : e.kind === 'overtake' || e.kind === 'lead'));
    return list.map((e) => ({ key: e.id, t: e.t, lap: e.lap, title: e.title, detail: e.detail, colors: e.drivers.slice(0, 2).map(color) }));
  }, [filter, race, moments, byNumber]);
  const current = items.findLastIndex((i) => i.t - LEAD_IN <= now + 0.05);
  const box = useRef<HTMLOListElement>(null);
  useEffect(() => {
    // Open each list where the race is now.
    const scroller = box.current?.closest('.scroller'), item = box.current?.children[Math.max(0, current - 2)] as HTMLElement | undefined;
    if (scroller) scroller.scrollTop = item && current > 3 ? item.offsetTop - box.current!.offsetTop : 0;
  }, [items]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <>
      <div className="sticky -top-4 z-10 -mx-1 bg-panel px-1 pt-4 pb-3">
        <div role="radiogroup" aria-label="Show" className="flex flex-wrap gap-1.5">
          {FILTERS.map((f) => <button key={f.id} type="button" role="radio" aria-checked={f.id === filter} onClick={() => setFilter(f.id)} className={`press h-8 px-3 text-[0.8125rem] font-semibold ${f.id === filter ? 'bg-ink text-night' : 'bg-wash text-ink'}`}>{f.name}</button>)}
        </div>
        <p className="mt-2.5 text-[0.8125rem] text-soft">{FILTERS.find((f) => f.id === filter)!.about}</p>
      </div>
      {items.length === 0 && <p className="py-10 text-center text-soft">Nothing of this kind in the race.</p>}
      <ol ref={box} className="-mx-2">
        {items.map((it, i) => (
          <li key={it.key} className="scroll-mt-24">
            <button type="button" aria-current={i === current} onClick={() => { seek(it.t - LEAD_IN); }} className={`num hover-wash flex w-full gap-3 px-3 py-2.5 text-left ${i === current ? 'bg-wash' : ''}`}>
              <span className="w-12 shrink-0 text-right text-[0.8125rem] leading-5 text-soft">{clockText(it.t)}</span>
              <span className="mt-0.5 flex h-4 w-2.5 shrink-0 gap-0.5">{it.colors.map((c, k) => <span key={k} className="w-1 " style={{ background: c }} />)}</span>
              <span className="min-w-0 flex-1 leading-5"><span className={`block ${filter === 'officials' ? '' : 'font-semibold'}`}>{it.title}</span>{it.detail && <span className="block text-[0.8125rem] text-soft">{it.detail}</span>}</span>
              <span className="text-[0.8125rem] leading-5 text-faint">Lap {it.lap ?? leaderLapAt(it.t)}</span>
            </button>
          </li>
        ))}
      </ol>
    </>
  );
}
