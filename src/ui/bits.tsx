import { AnimatePresence, motion } from 'motion/react';
import { useEffect, useId, useRef, useState, type ReactNode, type RefObject } from 'react';
import type { Compound, DriverMeta } from '../types';
import { COMPOUND } from './facts';
import { Icon, type IconName } from './icons';

export const EASE = [0.23, 1, 0.32, 1] as const;

/** Tyre badge: a ring in the colour painted on the real tyre wall, plus its letter. */
export function Tyre({ compound, size = '1.25rem' }: { compound: Compound | null; size?: string }) {
  if (!compound) return <span aria-hidden="true" style={{ width: size }} />;
  const c = COMPOUND[compound];
  return (
    <svg viewBox="0 0 24 24" style={{ width: size, height: size }} role="img" aria-label={`${c.name} tyre`} className="shrink-0">
      <circle cx="12" cy="12" r="11.75" fill="var(--night)" />
      <circle cx="12" cy="12" r="9.25" fill="none" stroke={c.color} strokeWidth="2.75" />
      <text x="12" y="16.1" textAnchor="middle" fontSize="11.5" fontWeight="800" fill="#fff8f2">{c.letter}</text>
    </svg>
  );
}

/** Car number on its team colour. */
export function NumberChip({ driver, className = '' }: { driver: DriverMeta; className?: string }) {
  return (
    <span className={`num inline-grid place-items-center font-extrabold leading-none ${className}`} style={{ background: driver.color, color: readable(driver.color) }}>
      {driver.number}
    </span>
  );
}

const luminance = (rgb: number[]) => { const [r, g, b] = rgb.map((v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
const rgbOf = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

/** A team colour made just light enough to read as text on the dark panels. */
export function textColor(hex: string) {
  let rgb = rgbOf(hex);
  while ((luminance(rgb) + 0.05) / 0.0603 < 4.6) rgb = rgb.map((v) => v + (255 - v) * 0.06);
  return `rgb(${rgb.map(Math.round).join(' ')})`;
}

/** Near-black or white, whichever reads better on `hex`. */
export const readable = (hex: string) => (luminance(rgbOf(hex)) > 0.19 ? '#130f1a' : '#ffffff');

/** Explains a term in plain words. A small round "?", or `label` as the thing to point at. */
export function Hint({ term, label, children }: { term: string; label?: string; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const id = useId(), box = useRef<HTMLSpanElement>(null);
  useDismiss(box, open, () => setOpen(false));
  return (
    <span ref={box} className="relative inline-flex align-middle" onPointerEnter={(e) => e.pointerType === 'mouse' && setOpen(true)} onPointerLeave={(e) => e.pointerType === 'mouse' && setOpen(false)}>
      <button type="button" aria-label={`What is ${term}?`} aria-expanded={open} aria-describedby={open ? id : undefined} onClick={() => setOpen(true)} onBlur={() => setOpen(false)}
        className={label ? 'px-2 font-bold whitespace-nowrap uppercase' : 'relative grid size-4 place-items-center bg-wash text-[0.6875rem] font-bold text-soft before:absolute before:-inset-2'}>{label ?? '?'}</button>
      <AnimatePresence>
        {open && (
          <motion.span id={id} role="tooltip" initial={{ opacity: 0, scale: 0.96 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.14, ease: EASE }}
            className="absolute top-[calc(100%+0.5rem)] left-1/2 z-50 w-56 -translate-x-1/2 bg-raised p-3 text-left text-[0.8125rem] leading-snug font-normal text-ink shadow-xl">{children}</motion.span>
        )}
      </AnimatePresence>
    </span>
  );
}

/** Close on Escape or on a press outside `ref`. */
export function useDismiss(ref: RefObject<HTMLElement | null>, open: boolean, close: () => void) {
  const latest = useRef(close);
  latest.current = close;
  useEffect(() => {
    if (!open) return;
    const down = (e: PointerEvent) => { if (!ref.current?.contains(e.target as Node)) latest.current(); };
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') { e.stopPropagation(); latest.current(); } };
    addEventListener('pointerdown', down, true);
    addEventListener('keydown', key, true);
    return () => { removeEventListener('pointerdown', down, true); removeEventListener('keydown', key, true); };
  }, [open, ref]);
}

/** A button that opens a small panel above itself. */
export function Popover({ label, button, align = 'right', className = '', trigger: look = 'btn press', children }: { label: string; trigger?: string; button: (open: boolean) => ReactNode; align?: 'left' | 'right'; className?: string; children: (close: () => void) => ReactNode }) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null), trigger = useRef<HTMLButtonElement>(null);
  const close = () => { setOpen(false); if (box.current?.contains(document.activeElement)) trigger.current?.focus(); };
  useDismiss(box, open, close);
  return (
    <div ref={box} className="relative flex">
      <button ref={trigger} type="button" aria-haspopup="true" aria-expanded={open} aria-label={label} onClick={() => setOpen(!open)} className={`${look} hover-wash aria-expanded:bg-wash`}>{button(open)}</button>
      <AnimatePresence>
        {open && (
          <motion.div role="group" aria-label={label} initial={{ opacity: 0, transform: 'translateY(6px) scale(0.97)' }} animate={{ opacity: 1, transform: 'translateY(0px) scale(1)' }}
            exit={{ opacity: 0, transform: 'translateY(4px) scale(0.98)', transition: { duration: 0.12 } }} transition={{ duration: 0.2, ease: EASE }}
            style={{ transformOrigin: align === 'right' ? 'bottom right' : 'bottom left' }}
            className={`panel bg-raised! absolute bottom-[calc(100%+0.75rem)] z-40 p-2 ${align === 'right' ? 'right-0' : 'left-0'} ${className}`}>{children(close)}</motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export function IconButton({ icon, label, onClick, solid, className = '', pressed, keys }: { icon: IconName; label: string; onClick: () => void; solid?: boolean; className?: string; pressed?: boolean; keys?: string }) {
  return (
    <button type="button" aria-label={label} title={keys ? `${label} (${keys})` : label} aria-pressed={pressed} aria-keyshortcuts={undefined} onClick={onClick} className={`btn btn-icon press hover-wash aria-pressed:bg-wash ${className}`}>
      <Icon name={icon} solid={solid} />
    </button>
  );
}
