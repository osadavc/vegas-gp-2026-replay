import { motion } from 'motion/react';
import { useLayoutEffect, useRef, type ComponentType } from 'react';
import { EASE, IconButton } from '../bits';
import { usePhone, useUi, type Tab } from '../state';
import { Compare } from './Compare';
import { Laps } from './Laps';
import { Moments } from './Moments';
import { Positions } from './Positions';
import { Result } from './Result';
import { Track } from './Track';
import { Tyres } from './Tyres';

const TABS: { id: Tab; name: string; body: ComponentType }[] = [
  { id: 'moments', name: 'Moments', body: Moments },
  { id: 'positions', name: 'Positions', body: Positions },
  { id: 'compare', name: 'Compare', body: Compare },
  { id: 'laps', name: 'Laps', body: Laps },
  { id: 'tyres', name: 'Tyres', body: Tyres },
  { id: 'track', name: 'Track', body: Track },
  { id: 'result', name: 'Result', body: Result },
];

export default function Drawer() {
  const tab = useUi((s) => s.tab), set = useUi((s) => s.set), phone = usePhone();
  const current = TABS.find((t) => t.id === tab) ?? TABS[0], Body = current.body;
  const list = useRef<HTMLDivElement>(null), body = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => { body.current?.scrollTo(0, 0); list.current?.querySelector('[aria-selected=true]')?.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }, [tab]);
  const away = phone ? 'translateY(100%)' : 'translateX(calc(100% + 1rem))';
  return (
    <motion.aside aria-label="Race data" initial={{ transform: away }} animate={{ transform: 'translate(0%, 0%)' }} exit={{ transform: away, transition: { duration: 0.2, ease: EASE } }} transition={{ duration: 0.35, ease: [0.32, 0.72, 0, 1] }}
      className={`panel pointer-events-auto absolute z-20 flex flex-col overflow-hidden ${phone ? 'inset-x-0 top-[6.375rem] bottom-0 z-40 ' : 'top-4 right-4 bottom-[5.25rem] w-[min(40rem,calc(100vw-18rem))]'}`}>
      <header className="flex items-center gap-1 border-b border-line pr-2 pl-2">
        <div ref={list} role="tablist" aria-label="Race data" className="scroller flex min-w-0 flex-1" style={{ scrollbarWidth: 'none' }}
          onKeyDown={(e) => {
            const by = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
            if (!by) return;
            e.preventDefault();
            const next = TABS[(TABS.indexOf(current) + by + TABS.length) % TABS.length].id;
            set({ tab: next }); list.current?.querySelector<HTMLElement>(`#tab-${next}`)?.focus();
          }}>
          {TABS.map((t) => (
            <button key={t.id} id={`tab-${t.id}`} type="button" role="tab" aria-selected={t.id === current.id} aria-controls="race-data" tabIndex={t.id === current.id ? 0 : -1} onClick={() => set({ tab: t.id })}
              className={`press h-11 shrink-0 px-3 text-[0.8125rem] font-bold uppercase -outline-offset-2! ${t.id === current.id ? 'shadow-[inset_0_-0.1875rem_var(--lead)]' : 'hover-wash text-soft'}`}>{t.name}</button>
          ))}
        </div>
        <IconButton icon="close" label="Close race data" onClick={() => set({ drawer: false })} />
      </header>
      <div ref={body} id="race-data" role="tabpanel" aria-labelledby={`tab-${current.id}`} tabIndex={-1} className="scroller min-h-0 flex-1 px-5 pt-4 pb-5"><Body /></div>
    </motion.aside>
  );
}
