import { useMemo, useRef } from 'react';
import { weatherAt } from '../../data';
import { useReplay } from '../../store';
import type { WeatherRow } from '../../types';
import { clockText } from '../format';
import { Icon, type IconName } from '../icons';
import { useClockFrame, useFacts, useNow } from '../state';
import { Figure, line, Plot, Table } from './Plot';
import { range } from './parts';

export function Track() {
  return <><LiveMap /><Weather /></>;
}

/** Every car as a dot on the real track shape, moving with the race. */
function LiveMap() {
  const facts = useFacts(), { track, race, telemetry, index, outAt } = facts;
  const focus = useReplay((s) => s.focus), setFocus = useReplay((s) => s.setFocus);
  const dots = useRef(new Map<number, SVGGElement>());
  const view = useMemo(() => {
    // Turned a quarter when that fits the panel better.
    const w = Math.max(...track.x) - Math.min(...track.x), h = Math.max(...track.z) - Math.min(...track.z), turn = h > w;
    const px = (x: number, z: number): [number, number] => (turn ? [z, -x] : [x, z]);
    const pts = track.x.map((x, i) => px(x, track.z[i])), xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const box = [Math.min(...xs) - 110, Math.min(...ys) - 110, Math.max(...xs) - Math.min(...xs) + 220, Math.max(...ys) - Math.min(...ys) + 220];
    const slice = (a: number, b: number) => { const n = pts.length, i0 = Math.round(a / track.step), i1 = Math.round((b < a ? b + track.length : b) / track.step); return 'M' + range(i0, i1, 2).map((i) => pts[((i % n) + n) % n].map((v) => v.toFixed(0)).join(' ')).join('L'); };
    const mark = (s: number, off: number) => { const i = Math.round(s / track.step) % pts.length, l = px(track.leftX[i], track.leftZ[i]); return [pts[i][0] + l[0] * off, pts[i][1] + l[1] * off]; };
    return { px, box, slice, mark };
  }, [track]);
  useClockFrame((t) => {
    for (const [n, el] of dots.current) {
      const i = index.get(n)!, [x, y] = view.px(telemetry.value(i, 'x', t), telemetry.value(i, 'z', t));
      el.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`);
      el.style.opacity = t >= (outAt.get(n) ?? Infinity) ? '0' : '1';
    }
  }, [view, telemetry]);
  const cars = race.drivers.filter((d) => outAt.get(d.number) !== -Infinity).sort((a) => (a.number === focus ? 1 : -1));
  const start = [view.mark(0, 42), view.mark(0, -42)];
  return (
    <Figure title="Where everyone is" hint={track.straightModeZones.length ? 'On the green parts drivers may open the flaps on both wings. That cuts drag, so the car goes faster in a straight line.' : undefined} note={`${(track.length / 1000).toFixed(2)} km per lap, ${track.corners.filter((c) => !c.letter).length} corners. How far round the lap each car is comes from measurements. Pick a dot to follow that car.${track.straightModeZones.length ? ' Green marks where the wings may open for more speed.' : ''}`}>
      <svg viewBox={view.box.join(' ')} className="max-h-[26rem] w-full" role="group" aria-label="Track map with live cars">
        <path d={view.slice(0, track.length - track.step)} fill="none" stroke="var(--raised)" strokeWidth="42" strokeLinejoin="round" />
        <path d={view.slice(0, track.length - track.step)} fill="none" stroke="var(--faint)" strokeWidth="7" strokeLinejoin="round" />
        {track.straightModeZones.map((z) => <path key={z.from} d={view.slice(z.from, z.to)} fill="none" stroke="var(--good)" strokeWidth="9" strokeLinecap="round" />)}
        <line x1={start[0][0]} y1={start[0][1]} x2={start[1][0]} y2={start[1][1]} stroke="var(--ink)" strokeWidth="12" strokeLinecap="round" />
        {track.corners.map((c) => { const [x, y] = view.mark(c.s, c.direction === 'L' ? -72 : 72); return <text key={`${c.number}${c.letter ?? ''}`} x={x} y={y} dy="0.35em" textAnchor="middle" fontSize="40" fill="var(--soft)" className="num">{c.number}{c.letter}</text>; })}
        {cars.map((d) => {
          const on = d.number === focus;
          return (
            <g key={d.number} ref={(el) => { if (el) dots.current.set(d.number, el); else dots.current.delete(d.number); }} onClick={() => setFocus(d.number)} className="cursor-pointer">
              <circle r="46" fill="transparent" /><circle r={on ? 34 : 21} fill={d.color} stroke={on ? 'var(--ink)' : 'var(--panel)'} strokeWidth={on ? 9 : 6} />
              {on && <text y="-52" textAnchor="middle" fontSize="50" fontWeight="700" fill="var(--ink)" stroke="var(--panel)" strokeWidth="14" paintOrder="stroke" strokeLinejoin="round">{d.lastName}</text>}
            </g>
          );
        })}
      </svg>
    </Figure>
  );
}

function Weather() {
  const { race } = useFacts(), now = useNow(), seek = useReplay((s) => s.seek);
  const rows = race.weather.filter((w) => w.t >= race.tStart - 60 && w.t <= race.tEnd);
  const at = (t: number) => weatherAt(race, t) ?? rows[0];
  if (!rows.length) return null;
  const w = at(now), temps = rows.flatMap((r) => [r.air, r.track]), y: [number, number] = [Math.ceil(Math.max(...temps)) + 1, Math.floor(Math.min(...temps)) - 1];
  const minutes = race.tEnd / 60, pts = (k: 'air' | 'track'): [number, number][] => rows.map((r) => [r.t / 60, r[k]]);
  const AIR = 'var(--ink)', TRACK = 'var(--accent)';
  return (
    <Figure title="Weather" note="Measured beside the track about once a minute." legend={[{ name: 'Track surface', color: TRACK }, { name: 'Air', color: AIR }]}
      table={() => <Table<WeatherRow> caption="Weather through the race" rows={rows.filter((_, i) => i % 5 === 0)} rowKey={(r) => r.t} columns={[{ key: 't', head: 'Time', cell: (r) => clockText(r.t) }, { key: 'a', head: 'Air', align: 'right', cell: (r) => `${r.air.toFixed(1)}°C` }, { key: 'k', head: 'Track', align: 'right', cell: (r) => `${r.track.toFixed(1)}°C` }, { key: 'h', head: 'Humidity', align: 'right', cell: (r) => `${Math.round(r.humidity)}%` }, { key: 'w', head: 'Wind', align: 'right', cell: (r) => `${(r.wind * 3.6).toFixed(0)} km/h` }, { key: 'p', head: 'Pressure', align: 'right', cell: (r) => `${Math.round(r.pressure)} hPa` }]} />}>
      <Plot label="Air and track temperature" height={9} x={[0, minutes]} y={y} xTicks={range(0, minutes, 20)} xText={(v) => (v ? `${v} min` : 'Start')} yTicks={range(y[1] + 1, y[0] - 1, 2)} yText={(v) => `${v}°`} now={now / 60} onPick={(x) => seek(x * 60)}
        read={(x) => { const r = at(x * 60); return { x: r.t / 60, title: clockText(r.t), rows: [{ name: 'Track surface', color: TRACK, value: `${r.track.toFixed(1)}°C` }, { name: 'Air', color: AIR, value: `${r.air.toFixed(1)}°C` }] }; }}>
        {(X, Y) => <g fill="none" strokeWidth="2" strokeLinejoin="round"><path d={line(pts('air').filter((p) => p[0] >= 0), X, Y)} stroke={AIR} /><path d={line(pts('track').filter((p) => p[0] >= 0), X, Y)} stroke={TRACK} /></g>}
      </Plot>
      <dl className="num mt-4 grid grid-cols-3 gap-3">
        {([['wind', 'Wind', `${(w.wind * 3.6).toFixed(0)} km/h`], ['drop', 'Humidity', `${Math.round(w.humidity)}%`], ['weather', 'Rain', w.rain ? 'Raining' : 'Dry']] as [IconName, string, string][]).map(([icon, name, value]) => (
          <div key={name} className="flex items-center gap-2.5 bg-wash p-3"><Icon name={icon} className="shrink-0 text-soft" /><div><dt className="text-xs text-soft">{name}</dt><dd className="font-bold">{value}</dd></div></div>
        ))}
      </dl>
    </Figure>
  );
}
