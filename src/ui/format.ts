import { formatTime } from '../data';

/** Plain-language formatting shared by every panel. */

export const pad2 = (n: number) => String(n).padStart(2, '0');

/** 41:07 or 1:12:30; before the start it counts down as -0:12. */
export function clockText(t: number) {
  const sign = t < -0.5 ? '-' : '';
  const s = Math.floor(Math.abs(t) + (t < 0 ? 0.5 : 0));
  const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
  return sign + (h ? `${h}:${pad2(m)}:${pad2(s % 60)}` : `${m}:${pad2(s % 60)}`);
}

export function clockSpoken(t: number) {
  if (t < 0) return `${Math.round(-t)} seconds before the start`;
  const h = Math.floor(t / 3600), m = Math.floor(t / 60) % 60, s = Math.floor(t % 60);
  return [h && `${h} hour${h > 1 ? 's' : ''}`, m && `${m} minutes`, `${s} seconds`].filter(Boolean).join(' ');
}

/** 1:36.842 */
export const lapTime = formatTime;

export const seconds = (s: number | null | undefined, digits = 1) => (s == null || !Number.isFinite(s) ? '–' : s.toFixed(digits));

export function ordinal(n: number) {
  const v = n % 100;
  return n + (v > 10 && v < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] ?? 'th');
}

export const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;

export function longDate(iso: string) {
  const [y, m, d] = iso.slice(0, 10).split('-').map(Number);
  return new Intl.DateTimeFormat('en-GB', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(Date.UTC(y, m - 1, d));
}

/** Race control writes in capitals; this keeps the words and makes them readable. */
export function calmCaps(text: string) {
  const lower = text.toLowerCase()
    .replace(/\bfia\b/g, 'FIA').replace(/\bf1\b/g, 'F1').replace(/\(([a-z]{3})\)/g, (_, c: string) => `(${c.toUpperCase()})`)
    .replace(/\b(turn|lap|car|cars) (\d+)/g, (_, w: string, n: string) => `${w} ${n}`);
  return lower.charAt(0).toUpperCase() + lower.slice(1);
}

export const RATES = [0.25, 0.5, 1, 2, 4, 8, 16] as const;
export const rateText = (r: number) => (r === 0.25 ? '¼×' : r === 0.5 ? '½×' : `${r}×`);
