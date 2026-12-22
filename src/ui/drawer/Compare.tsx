import { useEffect, useMemo, useState } from 'react';
import { useReplay } from '../../store';
import type { ChannelName, DriverMeta, LapRow } from '../../types';
import { lapTime, seconds } from '../format';
import { Icon } from '../icons';
import { useFacts, useNow } from '../state';
import { Figure, line, Plot, Table, type Reading } from './Plot';
import { CompareBar, range, RIVAL, useCompared } from './parts';

const CELLS = 480;
type Trace = Record<'time' | 'speed' | 'throttle' | 'brake' | 'gear' | 'rpm', Float32Array>;

/** One lap resampled onto even steps of distance, so two cars can be compared at the same place on the track. */
function useTrace(row: LapRow | null): Trace | null {
  const { telemetry, track, index } = useFacts();
  return useMemo(() => {
    if (!row || row.tEnd == null) return null;
    const i = index.get(row.driver)!, out = Object.fromEntries(['time', 'speed', 'throttle', 'brake', 'gear', 'rpm'].map((k) => [k, new Float32Array(CELLS + 1).fill(NaN)])) as Trace;
    const base = (row.lap - 1) * track.length, dt = 0.05;
    let cell = 0;
    for (let t = row.tStart; t <= row.tEnd + 1 && cell <= CELLS; t += dt) {
      const s = telemetry.value(i, 'dist', t) - base;
      while (cell <= CELLS && s >= (cell / CELLS) * track.length) {
        out.time[cell] = t - row.tStart;
        for (const k of ['speed', 'throttle', 'brake', 'gear', 'rpm'] as const) out[k][cell] = telemetry.value(i, k as ChannelName, t);
        cell++;
      }
    }
    return out;
  }, [row, telemetry, track, index]);
}

export function Compare() {
  const facts = useFacts(), { race, track, laps, bestLap } = facts, { me, rival } = useCompared();
  const now = useNow(), seek = useReplay((s) => s.seek);
  const [mode, setMode] = useState<'now' | 'best' | number>('now');
  const [cursor, setCursor] = useState<number | null>(null);
  const complete = (n: number, lap: number) => laps.get(n)!.find((r) => r.lap === lap && r.tEnd != null) ?? null;
  const live = facts.lapRowAt(me.number, now)?.lap ?? 1;
  const lap = mode === 'now' ? live : mode === 'best' ? null : mode;
  const a = lap == null ? bestLap(me.number) : complete(me.number, lap), b = lap == null ? bestLap(rival.number) : complete(rival.number, lap);
  const A = useTrace(a), B = useTrace(b);
  useEffect(() => setCursor(null), [me.number, rival.number]);

  const delta = useMemo(() => (A && B ? Float32Array.from(A.time, (v, k) => v - B.time[k]) : null), [A, B]);
  const reach = delta ? Math.max(0.2, Math.ceil(delta.reduce((m, v) => (Number.isFinite(v) ? Math.max(m, Math.abs(v)) : m), 0) * 5) / 5) : 1;
  const km = track.length / 1000, corners = track.corners.filter((c) => !c.letter);
  const cellAt = (x: number) => Math.min(CELLS, Math.max(0, Math.round((x / km) * CELLS)));
  const place = (x: number) => { const near = corners.reduce((m, c) => (Math.abs(c.s / 1000 - x) < Math.abs(m.s / 1000 - x) ? c : m), corners[0]); return `${x.toFixed(2)} km${near && Math.abs(near.s / 1000 - x) < 0.12 ? `, turn ${near.number}` : ''}`; };
  const nowX = a && now >= a.tStart && a.tEnd != null && now <= a.tEnd ? (facts.telemetry.value(facts.index.get(me.number)!, 'dist', now) - (a.lap - 1) * track.length) / 1000 : undefined;
  const pick = (x: number) => { if (a && A) seek(a.tStart + A.time[cellAt(x)]); };
  const points = (v: Float32Array): [number, number][] => Array.from(v, (y, k) => [(k / CELLS) * km, y]);
  const ticks = corners.filter((c, i) => i === 0 || c.s - corners[i - 1].s > 180).map((c) => c.s / 1000);

  const trace = (key: Exclude<keyof Trace, 'time'>, height: number, y: [number, number], yTicks: number[], format: (v: number) => string, last = false) => {
    const read = (x: number): Reading => { const k = cellAt(x); return { x: (k / CELLS) * km, title: place(x), rows: [{ d: me, T: A, c: me.color }, { d: rival, T: B, c: RIVAL }].flatMap(({ d, T, c }) => (T && Number.isFinite(T[key][k]) ? [{ name: d.lastName, color: c, value: format(T[key][k]) }] : [])) }; };
    return (
      <Plot label={key} height={last ? height + 1.25 : height} bottom={last ? 1.75 : 0.5} x={[0, km]} y={y} yTicks={yTicks} xTicks={ticks} xText={(v) => String(corners.find((c) => c.s / 1000 === v)?.number ?? '')} step={km / CELLS * 4} now={nowX} cursor={cursor} onCursor={setCursor} onPick={pick} read={read}>
        {(X, Y) => <g fill="none" strokeWidth="2" strokeLinejoin="round">{B && <path d={line(points(B[key]), X, Y)} stroke={RIVAL} opacity="0.85" />}{A && <path d={line(points(A[key]), X, Y)} stroke={me.color} strokeWidth="2.5" />}</g>}
      </Plot>
    );
  };
  const step = 'btn btn-icon press hover-wash text-soft disabled:opacity-30';
  return (
    <>
      <CompareBar>
        <div className="flex items-center bg-wash">
          <button type="button" className={step} aria-label="Previous lap" disabled={(lap ?? live) <= 1} onClick={() => setMode((lap ?? live) - 1)}><Icon name="left" /></button>
          <span className="num min-w-14 text-center font-semibold">{lap == null ? 'Best laps' : `Lap ${lap}`}</span>
          <button type="button" className={step} aria-label="Next lap" disabled={(lap ?? live) >= race.laps} onClick={() => setMode((lap ?? live) + 1)}><Icon name="right" /></button>
        </div>
      </CompareBar>
      <div className="mb-5 flex gap-1.5">
        {([['now', 'Lap on screen'], ['best', 'Best lap of each']] as const).map(([v, name]) => <button key={v} type="button" aria-pressed={mode === v} onClick={() => setMode(v)} className={`press h-8 px-3 text-[0.8125rem] font-semibold ${mode === v ? 'bg-ink text-night' : 'bg-wash'}`}>{name}</button>)}
      </div>

      <dl className="mb-6 grid grid-cols-2 gap-3">
        <Side driver={me} row={a} color={me.color} other={b} /><Side driver={rival} row={b} color={RIVAL} other={a} />
      </dl>

      {!A && !B ? <p className="py-10 text-center text-soft">There is no complete timed lap here for either driver.</p> : <>
        {delta && (
          <Figure title="Time won and lost" hint="Both cars are compared at the same place on the track. When the line rises, the driver in colour is losing time." note={<>Below the middle, {me.lastName} is ahead on the lap. Above it, {rival.lastName} is. Worked out from car positions, so read it as an estimate.</>}
            table={() => <Table caption="Time difference at each corner" rows={corners} rowKey={(c) => c.number} columns={[{ key: 'c', head: 'Turn', cell: (c) => c.number }, { key: 'd', head: `${me.lastName} against ${rival.lastName}`, align: 'right', cell: (c) => signed(delta[cellAt(c.s / 1000)]) }, { key: 's', head: `${me.lastName} km/h`, align: 'right', cell: (c) => Math.round(A!.speed[cellAt(c.s / 1000)]) || '–' }, { key: 'r', head: `${rival.lastName} km/h`, align: 'right', cell: (c) => Math.round(B!.speed[cellAt(c.s / 1000)]) || '–' }]} />}>
            <Plot label="Time difference along the lap" height={8} bottom={0.5} left={2.75} x={[0, km]} y={[reach, -reach]} yTicks={[reach, 0, -reach]} yText={(v) => (v ? signed(v, 1) : '0')} xTicks={[]} step={km / CELLS * 4} now={nowX} cursor={cursor} onCursor={setCursor} onPick={pick}
              read={(x) => { const v = delta[cellAt(x)]; return Number.isFinite(v) ? { x, title: place(x), rows: [{ name: v > 0 ? `${rival.lastName} ahead` : `${me.lastName} ahead`, color: v > 0 ? RIVAL : me.color, value: `${Math.abs(v).toFixed(2)} s` }] } : null; }}>
              {(X, Y) => <path d={line(points(delta), X, Y)} fill="none" stroke={me.color} strokeWidth="2.5" strokeLinejoin="round" />}
            </Plot>
          </Figure>
        )}
        <Figure title="Speed" note="In km/h along one lap, from the start line. Pick any point to watch it.">{trace('speed', 12, [360, 40], [100, 200, 300], (v) => `${Math.round(v)} km/h`)}</Figure>
        <Figure title="Gas pedal" note="How far down the pedal is, in percent.">{trace('throttle', 5, [104, 0], [0, 100], (v) => `${Math.round(v)}%`)}</Figure>
        <Figure title="Brake pedal" note="The feed only says whether the brake is on or off.">{trace('brake', 4, [104, 0], [], (v) => (v > 50 ? 'On' : 'Off'))}</Figure>
        <Figure title="Gear">{trace('gear', 6, [8.4, 0.6], [2, 4, 6, 8], (v) => (v ? `Gear ${Math.round(v)}` : 'Neutral'))}</Figure>
        <Figure title="Engine speed" note="In turns per minute. The numbers along the bottom are the corners.">{trace('rpm', 7, [13500, 4000], [6000, 9000, 12000], (v) => `${Math.round(v).toLocaleString('en')} rpm`, true)}</Figure>
      </>}
    </>
  );
}

const signed = (v: number, digits = 2) => (Number.isFinite(v) ? `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toFixed(digits)} s` : '–');

function Side({ driver, row, color, other }: { driver: DriverMeta; row: LapRow | null; color: string; other: LapRow | null }) {
  return (
    <div className="num bg-wash p-3.5">
      <dt className="flex items-center gap-2 text-[0.8125rem] text-soft"><span className="h-[3px] w-3.5 " style={{ background: color }} />{driver.lastName}{row && `, lap ${row.lap}`}</dt>
      <dd className="mt-0.5 text-2xl font-bold tracking-tight">{row ? lapTime(row.time) : 'No time'}</dd>
      <dd className="mt-2 grid grid-cols-3 gap-2 text-[0.8125rem]">
        {(['s1', 's2', 's3'] as const).map((k, i) => <span key={k}><span className="block text-xs text-soft">Part {i + 1}</span><span className={row?.[k] != null && other?.[k] != null && row[k] < other[k] ? 'font-bold text-(--good)' : ''}>{seconds(row?.[k], 3)}</span></span>)}
      </dd>
    </div>
  );
}
