import { useId, useMemo, useState } from 'react';
import { useReplay } from '../../store';
import type { LapRow } from '../../types';
import { ordinal, seconds } from '../format';
import { useFacts, useNow } from '../state';
import { Figure, line, Plot, Table } from './Plot';
import { CompareBar, DriverName, range, RIVAL, useCompared, useSlowLaps } from './parts';

/** The whole field on one chart: the followed car in its colour, its rival in white, everyone else quiet. */
function Field({ label, height, value, y, yTicks, yText, format, start }: {
  label: string; height: number; value: (r: LapRow) => number | null; y: [number, number]; yTicks: number[]; yText?: (v: number) => string; format: (v: number) => string; start?: (n: number) => number | null;
}) {
  const facts = useFacts(), { race, laps } = facts, { me, rival } = useCompared(), slow = useSlowLaps();
  const now = useNow(), setFocus = useReplay((s) => s.setFocus), seek = useReplay((s) => s.seek);
  const [near, setNear] = useState<number | null>(null), clip = useId();
  const lines = useMemo(() => race.drivers.map((driver) => {
    const pts: [number, number][] = [];
    const first = start?.(driver.number);
    if (first != null) pts.push([0, first]);
    for (const r of laps.get(driver.number)!) { const v = value(r); if (v != null) pts.push([r.lap, v]); }
    return { driver, pts };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }).filter((l) => l.pts.length), [race, laps]);
  const at = (n: number, lap: number) => lines.find((l) => l.driver.number === n)?.pts.find((p) => p[0] === lap)?.[1] ?? null;
  const pick = (lap: number, v: number) => lines.reduce<{ n: number; d: number } | null>((best, l) => { const p = at(l.driver.number, lap); const d = p == null ? Infinity : Math.abs(p - v); return !best || d < best.d ? { n: l.driver.number, d } : best; }, null)?.n ?? null;
  const row = facts.lapRowAt(me.number, now);
  const progress = row ? row.lap - 1 + (row.tEnd ? Math.min(1, Math.max(0, (now - row.tStart) / (row.tEnd - row.tStart))) : 0) : 0;
  const ends = lines.map((l) => ({ ...l, end: l.pts.at(-1)! })).filter((l) => l.end[0] >= race.laps - 1 && l.end[1] <= y[1] + 0.01);
  return (
    <Plot label={label} height={height} x={[0, race.laps]} y={y} xTicks={range(0, race.laps, 10)} xText={(v) => (v === 0 ? 'Start' : `Lap ${v}`)} yTicks={yTicks} yText={yText} now={progress} bands={slow} right={start ? 3 : 0.75}
      onHover={(p) => setNear(p && pick(Math.round(p.x), p.y))}
      read={(x) => {
        const lap = Math.round(x);
        return { x: lap, title: lap ? `End of lap ${lap}` : 'On the grid', rows: [...new Set([near, me.number, rival.number])].flatMap((k) => { const d = k != null ? facts.byNumber.get(k) : undefined, val = d ? at(d.number, lap) : null; return d && val != null ? [{ name: d.lastName, color: d === rival ? RIVAL : d.color, value: format(val) }] : []; }) };
      }}
      onPick={(x, v) => { const lap = Math.round(x), n = pick(lap, v); if (n) setFocus(n); const r = laps.get(n ?? me.number)?.find((q) => q.lap === Math.min(race.laps, lap + 1)); if (r) seek(r.tStart); }}>
      {(X, Y) => {
        const top = [near, rival.number, me.number];
        return <>
          <clipPath id={clip}><rect x={X(0) - 4} width={X(race.laps) - X(0) + 8} y={Y(y[0]) - 6} height={Y(y[1]) - Y(y[0]) + 8} /></clipPath>
          <g clipPath={`url(#${clip})`} fill="none" strokeLinejoin="round" strokeLinecap="round">
            {[...lines].sort((a, b) => top.indexOf(a.driver.number) - top.indexOf(b.driver.number)).map(({ driver, pts }) => {
              const mine = driver === me, other = driver === rival, hot = driver.number === near;
              return <path key={driver.number} d={line(pts, X, Y)} stroke={other ? RIVAL : driver.color} strokeWidth={mine ? 3.5 : other || hot ? 2.5 : 1.5} opacity={mine || other || hot ? 1 : 0.38} />;
            })}
          </g>
          {start && ends.map(({ driver, end }) => <text key={driver.number} x={X(race.laps) + 8} y={Y(driver.finishPosition ?? end[1])} dy="0.35em" fontSize="0.6875rem" fontWeight={driver === me || driver === rival || driver.number === near ? 700 : 500} fill={driver === me || driver === rival || driver.number === near ? 'var(--ink)' : 'var(--faint)'}>{driver.code}</text>)}
        </>;
      }}
    </Plot>
  );
}

export function Positions() {
  const { race, laps, gapAtLap, byNumber } = useFacts(), { me, rival } = useCompared();
  const legend = [{ name: me.lastName, color: me.color }, { name: rival.lastName, color: RIVAL }];
  const marks = range(10, race.laps, 10);
  const lapOf = (n: number, lap: number) => laps.get(n)!.find((r) => r.lap === lap);
  const drivers = race.drivers.filter((d) => laps.get(d.number)!.length).sort((a, b) => (a.finishPosition ?? 99) - (b.finishPosition ?? 99));
  const isMe = (d: typeof me) => d === me || d === rival;
  return (
    <>
      <CompareBar />
      <Figure title="Place in the race" note="Each line is one car. Up is better. Pick a line to follow that car from there." legend={legend}
        table={() => <Table caption="Place at the end of every tenth lap" rows={drivers} rowKey={(d) => d.number} isOn={isMe} columns={[{ key: 'd', head: 'Driver', cell: (d) => <DriverName driver={d} /> }, { key: 'g', head: 'Start', align: 'right', cell: (d) => d.gridPosition ?? 'Pit lane' }, ...marks.map((m) => ({ key: `l${m}`, head: `Lap ${m}`, align: 'right' as const, cell: (d: typeof me) => lapOf(d.number, m)?.position ?? '–' }))]} />}>
        <Field label="Place in the race, lap by lap" height={24} value={(r) => r.position || null} start={(n) => byNumber.get(n)!.gridPosition} y={[1, race.drivers.length]} yTicks={[1, 5, 10, 15, 20]} format={ordinal} />
      </Figure>
      <Figure title="Gap to the leader" note="Seconds behind the first car at the end of each lap. The shaded part is the safety car, which bunches everyone up again. Gaps over a minute run off the bottom." legend={legend}
        table={() => <Table caption="Seconds behind the leader at the end of every tenth lap" rows={drivers} rowKey={(d) => d.number} isOn={isMe} columns={[{ key: 'd', head: 'Driver', cell: (d) => <DriverName driver={d} /> }, ...marks.map((m) => ({ key: `l${m}`, head: `Lap ${m}`, align: 'right' as const, cell: (d: typeof me) => { const r = lapOf(d.number, m); return r ? seconds(gapAtLap(r)) : '–'; } }))]} />}>
        <Field label="Seconds behind the leader, lap by lap" height={18} value={gapAtLap} y={[0, 60]} yTicks={[0, 15, 30, 45, 60]} yText={(v) => (v ? `+${v}s` : '0')} format={(v) => (v < 0.0005 ? 'Leader' : `+${seconds(v, 2)} s`)} />
      </Figure>
    </>
  );
}
