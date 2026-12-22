import { useMemo, useState } from 'react';
import { useReplay } from '../../store';
import type { DriverMeta } from '../../types';
import { Tyre } from '../bits';
import { lapTime, seconds } from '../format';
import { useFacts, useNow } from '../state';
import { Figure, line, Plot, Table, type Column } from './Plot';
import { CompareBar, DriverName, range, RIVAL, useCompared, useSlowLaps } from './parts';

export function Laps() {
  const facts = useFacts(), { race, laps } = facts, { me, rival } = useCompared(), slow = useSlowLaps();
  const now = useNow(), seek = useReplay((s) => s.seek), setFocus = useReplay((s) => s.setFocus);
  const mine = laps.get(me.number)!, theirs = laps.get(rival.number)!;
  const times = race.lapRows.flatMap((r) => (r.time != null ? [r.time] : [])).sort((a, b) => a - b);
  const lo = Math.floor(times[0]) - 0, hi = Math.ceil(times[Math.floor(times.length * 0.8)]) + 3;
  const best = (key: 'time' | 's1' | 's2' | 's3') => mine.reduce((m, r) => (r[key] != null ? Math.min(m, r[key]) : m), Infinity);
  const bests = { time: best('time'), s1: best('s1'), s2: best('s2'), s3: best('s3'), trap: mine.reduce((m, r) => Math.max(m, r.speedTrap ?? 0), 0) };
  const live = facts.lapRowAt(me.number, now)?.lap;
  return (
    <>
      <CompareBar />
      <Figure title="Lap times" note="Lower is faster. Slow laps behind the safety car or through the pits run off the top. Pick a lap to watch it." legend={[{ name: me.lastName, color: me.color }, { name: rival.lastName, color: RIVAL }]}>
        <Plot label="Lap times" height={14} left={3.25} x={[1, race.laps]} y={[hi, lo]} xTicks={[1, ...range(10, race.laps, 10)]} xText={(v) => `Lap ${v}`} yTicks={range(lo + 1, hi - 1, Math.max(1, Math.round((hi - lo) / 4)))} yText={(v) => lapTime(v, 0)} now={live} bands={slow.map((s) => ({ from: Math.max(1, s.from + 0.5), to: s.to + 0.5 }))} right={1}
          read={(x) => { const lap = Math.round(x); return { x: lap, title: `Lap ${lap}`, rows: [[me, mine, me.color], [rival, theirs, RIVAL]].flatMap(([d, rows, color]) => { const r = (rows as typeof mine).find((q) => q.lap === lap); return r ? [{ name: (d as DriverMeta).lastName, color: color as string, value: lapTime(r.time) }] : []; }) }; }}
          onPick={(x) => { const r = mine.find((q) => q.lap === Math.round(x)); if (r) seek(r.tStart); }}>
          {(X, Y) => <g fill="none" strokeLinejoin="round" strokeLinecap="round">
            <clipPath id="clip-laps"><rect x={X(1) - 5} y={Y(hi) - 2} width={X(race.laps) - X(1) + 10} height={Y(lo) - Y(hi) + 6} /></clipPath>
            <g clipPath="url(#clip-laps)">
              <path d={line(theirs.map((r) => (r.time != null ? [r.lap, r.time] : null)), X, Y)} stroke={RIVAL} strokeWidth="2" opacity="0.85" />
              <path d={line(mine.map((r) => (r.time != null ? [r.lap, r.time] : null)), X, Y)} stroke={me.color} strokeWidth="2.5" />
            </g>
          </g>}
        </Plot>
      </Figure>
      <Fastest />
      <Figure title={`Every lap by ${me.lastName}`} hint="The track is timed in three parts, called sectors. The speed trap measures top speed at one point." note="Purple is this driver’s best in each column. Pick a lap to watch it.">
        <Table caption={`Laps by ${me.firstName} ${me.lastName}`} rows={mine} rowKey={(r) => r.lap} isOn={(r) => r.lap === live} onPick={(r) => { setFocus(me.number); seek(r.tStart); }} columns={[
          { key: 'lap', head: 'Lap', cell: (r) => r.lap },
          { key: 'time', head: 'Time', align: 'right', cell: (r) => lapTime(r.time), strong: (r) => r.time === bests.time },
          ...(['s1', 's2', 's3'] as const).map((k, i): Column<(typeof mine)[number]> => ({ key: k, head: `Part ${i + 1}`, align: 'right', cell: (r) => seconds(r[k], 3), strong: (r) => r[k] != null && r[k] === bests[k] })),
          { key: 'trap', head: 'Trap km/h', align: 'right', cell: (r) => r.speedTrap ?? '–', strong: (r) => r.speedTrap != null && r.speedTrap === bests.trap },
          { key: 'tyre', head: 'Tyres', align: 'right', cell: (r) => <span className="inline-flex items-center gap-1.5 align-middle">{r.pitIn && <span className="text-xs text-soft">pits</span>}{r.tyreAge}<Tyre compound={r.compound} size="1.0625rem" /></span> },
          { key: 'pos', head: 'Place', align: 'right', cell: (r) => r.position || '–' },
        ]} />
      </Figure>
    </>
  );
}

/** Best of everything, one row per driver; click a heading to sort by it. */
function Fastest() {
  const { race, laps } = useFacts(), { me, rival } = useCompared(), setFocus = useReplay((s) => s.setFocus);
  const [sort, setSort] = useState('time');
  const rows = useMemo(() => race.drivers.flatMap((driver) => {
    const own = laps.get(driver.number)!;
    const min = (k: 'time' | 's1' | 's2' | 's3') => own.reduce((m, r) => (r[k] != null ? Math.min(m, r[k]) : m), Infinity);
    return own.length ? [{ driver, time: min('time'), s1: min('s1'), s2: min('s2'), s3: min('s3'), trap: -own.reduce((m, r) => Math.max(m, r.speedTrap ?? 0), 0) }] : [];
  }), [race, laps]);
  type Row = (typeof rows)[number];
  const keys = ['time', 's1', 's2', 's3', 'trap'] as const;
  const top = Object.fromEntries(keys.map((k) => [k, Math.min(...rows.map((r) => r[k]))]));
  const show = (k: (typeof keys)[number], v: number) => (k === 'time' ? lapTime(v) : k === 'trap' ? -v || '–' : seconds(v, 3));
  const columns: Column<Row>[] = [{ key: 'd', head: 'Driver', cell: (r) => <DriverName driver={r.driver} /> }, ...keys.map((k, i): Column<Row> => ({ key: k, head: k === 'time' ? 'Best lap' : k === 'trap' ? 'Top speed' : `Part ${i}`, align: 'right', cell: (r) => show(k, r[k]), sort: (r) => r[k], strong: (r) => r[k] === top[k] }))];
  const key = sort as (typeof keys)[number];
  return (
    <Figure title="Who was fastest where" hint="The track is timed in three parts, called sectors. Top speed is the highest reading at the speed trap." note="The best each driver managed in the whole race. Pick a heading to sort by it.">
      <Table caption="Best lap, sectors and top speed by driver" columns={columns} rows={rows.toSorted((a, b) => a[key] - b[key])} rowKey={(r) => r.driver.number} isOn={(r) => r.driver === me || r.driver === rival} onPick={(r) => setFocus(r.driver.number)} sort={sort} onSort={setSort} />
    </Figure>
  );
}
