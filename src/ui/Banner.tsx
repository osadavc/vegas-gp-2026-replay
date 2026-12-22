import { AnimatePresence, motion } from 'motion/react';
import { useReplay } from '../store';
import type { DriverMeta } from '../types';
import { EASE, textColor } from './bits';
import { useGraphic, type Graphic } from './graphics';
import { Icon, type IconName } from './icons';
import { useFacts, useNow } from './state';

const LOOK: Record<Graphic['kind'], { icon?: IconName; cell: string; bar?: string }> = {
  start: { icon: 'flag', cell: 'bg-(--up) text-white' }, green: { icon: 'flag', cell: 'bg-(--up) text-white' }, finish: { cell: 'chequers' },
  lead: { cell: 'bg-(--lead) text-white' }, laps: { cell: 'bg-(--lead) text-white' }, final: { cell: 'chequers', bar: 'linear-gradient(90deg, var(--panel) 35%, var(--lead))' },
  safetyCar: { icon: 'safety', cell: 'bg-caution text-[#15151e]' }, yellow: { icon: 'warning', cell: 'bg-caution text-[#15151e]' }, incident: { icon: 'warning', cell: 'bg-caution text-[#15151e]' },
  penalty: { icon: 'warning', cell: 'bg-(--lead) text-white' }, retirement: { icon: 'stop', cell: 'bg-raised' }, pit: { icon: 'pit', cell: 'bg-ink text-[#15151e]' },
  overtake: { icon: 'up', cell: 'bg-(--up) text-white' }, radio: { icon: 'radio', cell: 'bg-raised' },
  fastestLap: { icon: 'timer', cell: 'bg-(--fastest) text-white' }, control: { icon: 'flag', cell: 'bg-[#1c4f8f] text-white', bar: '#12305a' },
};

/** Writes the drivers' names in their team's colour, as on television. */
function Named({ text, drivers }: { text: string; drivers: DriverMeta[] }) {
  if (!drivers.length) return text;
  const parts = text.split(new RegExp(`(${drivers.map((d) => d.lastName).join('|')})`));
  return parts.map((p, i) => { const d = drivers.find((x) => x.lastName === p); return d ? <span key={i} style={{ color: textColor(d.color) }}>{p}</span> : p; });
}

/** The graphic of the moment, at the top of the picture. */
export function Banner() {
  const g = useGraphic(), { byNumber } = useFacts();
  const look = g && LOOK[g.kind], drivers = (g?.drivers ?? []).map((n) => byNumber.get(n)!).slice(0, 3);
  const bar = g?.kind === 'lead' ? `linear-gradient(90deg, var(--panel) 55%, color-mix(in srgb, ${drivers[0].color} 45%, var(--panel)))` : look?.bar ?? 'var(--panel)';
  return (
    <div aria-live="polite" className="pointer-events-none grid justify-items-center">
      <AnimatePresence initial={false}>
        {g && look && (
          <motion.div key={g.id} initial={{ opacity: 0, clipPath: 'inset(0% 50% 0% 50%)' }} animate={{ opacity: 1, clipPath: 'inset(0% 0% 0% 0%)' }} exit={{ opacity: 0, transition: { duration: 0.18 } }} transition={{ duration: 0.38, ease: EASE }}
            className={`col-start-1 row-start-1 max-w-full ${g.detail ? 'min-w-[min(27rem,100%)]' : ''}`}>
            <p className="flex min-h-[2.375rem] items-stretch text-[1.0625rem] leading-tight font-bold uppercase" style={{ background: bar }}>
              <span className={`num grid w-[2.375rem] shrink-0 place-items-center text-[1.25rem] ${look.cell}`}>{g.cell ?? (look.icon && <Icon name={look.icon} size="1.25rem" />)}</span>
              <span className={`self-center py-1.5 pr-5 pl-3.5 ${g.kind === 'control' ? 'font-medium' : ''}`}>{g.kind === 'control' && <b>Race control: </b>}<Named text={g.text} drivers={drivers} /></span>
            </p>
            {g.detail && <p className="w-0 min-w-full bg-night/95 px-3.5 py-2 text-[0.875rem] leading-snug text-pretty text-soft">{g.detail}</p>}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

/** The corner the followed car is driving through, in plain white like the television picture. */
export function TurnSign({ index: i }: { index: number }) {
  const { track, telemetry } = useFacts(), now = useNow(), camera = useReplay((s) => s.camera);
  const s = telemetry.value(i, 'dist', now) % track.length;
  const corner = now > 0 && (camera === 'tv' || camera === 'heli') && telemetry.value(i, 'speed', now) > 5 ? track.corners.find((c) => s > c.s - 70 && s < c.s + 35) : undefined;
  return (
    <AnimatePresence initial={false}>
      {corner && <motion.p key={corner.number} initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0, transition: { duration: 0.12 } }} transition={{ duration: 0.2 }}
        className="num absolute right-1 bottom-[calc(100%+0.75rem)] flex items-baseline gap-1.5 text-[0.875rem] leading-none font-bold whitespace-nowrap text-white uppercase [text-shadow:0_1px_3px_rgb(0_0_0/.75),0_0_14px_rgb(0_0_0/.5)]">Turn<span className="text-[1.625rem] font-extrabold">{corner.number}</span></motion.p>}
    </AnimatePresence>
  );
}
