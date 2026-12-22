import { Fragment, useId, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { Hint, IconButton } from '../bits';

export type Scale = (v: number) => number;
export interface Reading { x: number; title: string; rows: { name: string; color: string; value: string }[] }

/** SVG path through [x, y] pairs; null starts a new piece. */
export function line(points: ([number, number] | null)[], X: Scale, Y: Scale) {
  let d = '', pen = false;
  for (const p of points) { if (!p || !Number.isFinite(p[1])) { pen = false; continue; } d += `${pen ? 'L' : 'M'}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`; pen = true; }
  return d;
}

/** One chart: grid, axes, a line for "now", and a crosshair that works with mouse, touch and arrow keys. Click or Enter jumps the race there. */
export function Plot({ label, height, x, y, xTicks, yTicks, xText = String, yText = String, left = 2.5, right = 0.5, bottom = 1.5, now, bands = [], step = 1, read, onPick, cursor, onCursor, onHover, children }: {
  label: string; height: number; x: [number, number]; y: [number, number]; xTicks: number[]; yTicks: number[]; xText?: (v: number) => string; yText?: (v: number) => string;
  left?: number; right?: number; bottom?: number; now?: number; bands?: { from: number; to: number }[]; step?: number;
  read: (x: number) => Reading | null; onPick?: (x: number, y: number) => void;
  cursor?: number | null; onCursor?: (x: number | null) => void; onHover?: (at: { x: number; y: number } | null) => void; children: (X: Scale, Y: Scale) => ReactNode;
}) {
  const box = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ w: 560, rem: 16 });
  const [own, setOwn] = useState<{ x: number; y: number } | null>(null);
  useLayoutEffect(() => {
    const ro = new ResizeObserver(([e]) => setSize({ w: e.contentRect.width, rem: parseFloat(getComputedStyle(document.documentElement).fontSize) }));
    ro.observe(box.current!);
    return () => ro.disconnect();
  }, []);
  const { w, rem } = size, H = height * rem, L = left * rem, R = w - right * rem, B = H - bottom * rem, T = 0.5 * rem;
  const X: Scale = (v) => L + ((v - x[0]) / (x[1] - x[0])) * (R - L);
  const Y: Scale = (v) => T + ((v - y[0]) / (y[1] - y[0])) * (B - T);
  const cx = onCursor ? cursor ?? null : own?.x ?? null;
  const reading = cx == null ? null : read(cx);
  const move = (next: { x: number; y: number } | null) => { setOwn(next); onCursor?.(next?.x ?? null); onHover?.(next); };
  const locate = (e: React.PointerEvent | React.MouseEvent) => {
    const r = box.current!.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top;
    return { x: Math.min(x[1], Math.max(x[0], x[0] + ((px - L) / (R - L)) * (x[1] - x[0]))), y: y[0] + ((py - T) / (B - T)) * (y[1] - y[0]) };
  };
  const [spoken, setSpoken] = useState(false);
  const active = own != null; // only the plot under the pointer shows the tooltip when several share a cursor
  return (
    <div ref={box} data-own-arrows tabIndex={0} role="group" aria-label={`${label}. Use the arrow keys to read values${onPick ? ', Enter to go there' : ''}.`} className="relative cursor-crosshair touch-pan-y " style={{ height: H }}
      onPointerMove={(e) => move(locate(e))} onPointerDown={(e) => move(locate(e))} onPointerLeave={() => move(null)} onBlur={() => move(null)}
      onClick={(e) => { const p = locate(e); onPick?.(p.x, p.y); }}
      onKeyDown={(e) => {
        const by = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (by) { e.preventDefault(); setSpoken(true); move({ x: Math.min(x[1], Math.max(x[0], (cx ?? now ?? x[0]) + by * step * (e.shiftKey ? 5 : 1))), y: own?.y ?? y[0] }); }
        if (e.key === 'Enter' && cx != null) onPick?.(cx, own?.y ?? y[0]);
      }}>
      <svg width={w} height={H} aria-hidden="true" className="num block overflow-visible">
        {bands.map((b) => <rect key={b.from} x={X(b.from)} width={Math.max(0, X(b.to) - X(b.from))} y={T} height={B - T} rx="4" fill="var(--caution)" opacity="0.12" />)}
        {yTicks.map((v) => <g key={v}><line x1={L} x2={R} y1={Y(v)} y2={Y(v)} stroke="var(--line)" /><text x={L - 0.5 * rem} y={Y(v)} dy="0.35em" textAnchor="end" fontSize={0.6875 * rem} fill="var(--soft)">{yText(v)}</text></g>)}
        {bottom > 0 && xTicks.map((v) => <text key={v} x={X(v)} y={H - 0.25 * rem} textAnchor="middle" fontSize={0.6875 * rem} fill="var(--soft)">{xText(v)}</text>)}
        {now != null && now >= x[0] && now <= x[1] && <line x1={X(now)} x2={X(now)} y1={T} y2={B} stroke="var(--accent)" strokeWidth="2" strokeLinecap="round" />}
        {children(X, Y)}
        {reading && <line x1={X(reading.x)} x2={X(reading.x)} y1={T} y2={B} stroke="var(--ink)" strokeWidth="1" opacity="0.6" />}
      </svg>
      {spoken && <p className="sr-only" aria-live="polite">{reading && [reading.title, ...reading.rows.map((r) => `${r.name} ${r.value}`)].join(', ')}</p>}
      {reading && active && (
        <div className="pointer-events-none absolute top-1 left-0 z-20 bg-raised px-3 py-2 text-[0.8125rem] whitespace-nowrap shadow-xl"
          style={X(reading.x) > w * 0.55 ? { left: 'auto', right: w - X(reading.x) + 0.625 * rem } : { left: X(reading.x) + 0.625 * rem }}>
          <p className="num text-xs text-soft">{reading.title}</p>
          {reading.rows.map((r) => <p key={r.name} className="num mt-0.5 flex items-center gap-2"><span className="h-[3px] w-3 " style={{ background: r.color }} /><span className="font-bold">{r.value}</span><span className="text-soft">{r.name}</span></p>)}
        </div>
      )}
    </div>
  );
}

/** Title, one-line explanation, optional legend, and the same numbers as a table on request. */
export function Figure({ title, hint, note, legend, table, children }: { title: string; hint?: ReactNode; note?: ReactNode; legend?: { name: string; color: string }[]; table?: () => ReactNode; children: ReactNode }) {
  const [asTable, setAsTable] = useState(false);
  const id = useId();
  return (
    <section aria-labelledby={id} className="mb-8 last:mb-2">
      <div className="flex min-h-9 items-center gap-2">
        <h3 id={id} className="text-base font-bold">{title}</h3>{hint && <Hint term={title.toLowerCase()}>{hint}</Hint>}
        <span className="flex-1" />
        {table && <IconButton icon="table" label={asTable ? 'Show as a chart' : 'Show as a table'} pressed={asTable} onClick={() => setAsTable(!asTable)} className="text-soft" />}
      </div>
      {note && <p className="-mt-0.5 mb-2 max-w-[60ch] text-[0.8125rem] leading-snug text-soft">{note}</p>}
      {legend && !asTable && <ul className="mb-1.5 flex flex-wrap gap-x-4 gap-y-1 text-[0.8125rem]">{legend.map((l) => <li key={l.name} className="flex items-center gap-1.5"><span className="h-[3px] w-3.5 " style={{ background: l.color }} />{l.name}</li>)}</ul>}
      {asTable ? <div className="scroller max-h-96">{table!()}</div> : children}
    </section>
  );
}

export interface Column<T> { key: string; head: string; cell: (row: T) => ReactNode; align?: 'right'; sort?: (row: T) => number; strong?: (row: T) => boolean }

/** Plain table with a sticky header. Columns with `sort` can be clicked. */
export function Table<T>({ caption, columns, rows, rowKey, isOn, onPick, sort, onSort, extra }: { caption: string; columns: Column<T>[]; rows: T[]; rowKey: (row: T) => string | number; isOn?: (row: T) => boolean; onPick?: (row: T) => void; sort?: string; onSort?: (key: string) => void; extra?: (row: T) => ReactNode }) {
  return (
    <table className="num w-full border-separate border-spacing-0 text-[0.8125rem]">
      <caption className="sr-only">{caption}</caption>
      <thead><tr>{columns.map((c) => (
        <th key={c.key} scope="col" aria-sort={sort === c.key ? 'ascending' : undefined} className={`sticky top-0 z-10 bg-panel px-1.5 py-1.5 text-xs font-medium whitespace-nowrap text-soft first:pl-2 last:pr-2 ${c.align === 'right' ? 'text-right' : 'text-left'}`}>
          {c.sort && onSort ? <button type="button" onClick={() => onSort(c.key)} className={`hover:text-ink ${sort === c.key ? 'font-bold text-ink' : ''}`}>{c.head}</button> : c.head}
        </th>
      ))}</tr></thead>
      <tbody>{rows.map((row) => {
        const on = isOn?.(row), more = extra?.(row);
        return (
          <Fragment key={rowKey(row)}>
          <tr onClick={onPick && (() => onPick(row))} className={`group ${onPick ? 'cursor-pointer' : ''}`}>
            {columns.map((c, i) => {
              const strong = c.strong?.(row);
              return <td key={c.key} className={`h-8 border-t border-line px-1.5 py-1 align-middle leading-5 whitespace-nowrap first:pl-2 last:pr-2 ${on ? 'bg-wash' : onPick ? 'group-hover:bg-wash' : ''} ${c.align === 'right' ? 'text-right' : ''} ${strong ? 'font-bold text-(--best)' : ''}`}>
                {i === 0 && onPick ? <button type="button" className="align-middle text-left" onClick={(e) => { e.stopPropagation(); onPick(row); }}>{c.cell(row)}</button> : c.cell(row)}
              </td>;
            })}
          </tr>
          {more && <tr><td /><td colSpan={columns.length - 1} className="px-1.5 pb-2 text-xs leading-4 text-soft"><div className="sticky left-12 max-[759px]:w-[calc(100vw-7rem)]">{more}</div></td></tr>}
          </Fragment>
        );
      })}</tbody>
    </table>
  );
}
