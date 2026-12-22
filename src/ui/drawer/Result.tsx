import { useReplay } from '../../store';
import type { DriverMeta } from '../../types';
import { calmCaps, lapTime, ordinal } from '../format';
import { useFacts } from '../state';
import { Figure, Table } from './Plot';
import { DriverName } from './parts';

export function Result() {
  const { race, byNumber, lapsDone, acrossLine } = useFacts(), focus = useReplay((s) => s.focus), setFocus = useReplay((s) => s.setFocus);
  const rows = race.drivers.toSorted((a, b) => (a.finishPosition ?? 99) - (b.finishPosition ?? 99) || (a.gridPosition ?? 99) - (b.gridPosition ?? 99));
  const fastest = Math.min(...race.drivers.map((d) => d.bestLap?.time ?? Infinity));
  const behindWinner = (d: DriverMeta) => {
    const done = lapsDone(d.number);
    if (d.finishPosition === 1) return 'Winner';
    if (!done) return 'Did not start';
    if (d.finishPosition == null) return `Stopped, ${done} laps`;
    return done < race.laps ? `+${race.laps - done} lap${race.laps - done > 1 ? 's' : ''}` : d.gapToWinner;
  };
  const gained = (d: DriverMeta) => (d.gridPosition != null && d.finishPosition != null ? d.gridPosition - d.finishPosition : null);
  const penalties = race.drivers.flatMap((d) => d.penalties.map((p) => ({ ...p, driver: d.number })));
  return (
    <>
      <Figure title="Final result" hint="The first ten drivers score points towards the championship: 25 for the winner down to 1 for tenth." note="Purple marks the fastest lap of the race. Pick a driver to follow them.">
        <Table caption="Final classification" rows={rows} rowKey={(d) => d.number} isOn={(d) => d.number === focus} onPick={(d) => { if (lapsDone(d.number)) setFocus(d.number); }}
          extra={(d) => {
            const line = acrossLine.get(d.number);
            if (line?.added) return <span className="text-caution">Crossed the line {ordinal(line.place)}, then {line.added} seconds were added as a penalty.</span>;
            return lapsDone(d.number) > 0 && d.gridPosition == null ? 'Started from the pit lane.' : null;
          }}
          columns={[
          { key: 'p', head: 'Place', cell: (d) => d.finishPosition ?? '–' },
          { key: 'd', head: 'Driver', cell: (d) => <DriverName driver={d} /> },
          { key: 't', head: 'Team', cell: (d) => <span className="text-soft">{d.teamName}</span> },
          { key: 'g', head: 'Behind winner', align: 'right', cell: (d) => behindWinner(d) },
          { key: 's', head: 'Started', align: 'right', cell: (d) => { const n = gained(d); return <>{!lapsDone(d.number) ? '–' : d.gridPosition ?? 'Pit lane'}{n ? <span className={`ml-1.5 inline-block w-6 ${n > 0 ? 'text-(--good)' : 'text-(--bad)'}`}>{n > 0 ? `+${n}` : `−${-n}`}</span> : <span className="ml-1.5 inline-block w-6" />}</>; } },
          { key: 'b', head: 'Best lap', align: 'right', cell: (d) => lapTime(d.bestLap?.time), strong: (d) => d.bestLap?.time === fastest },
          { key: 'n', head: 'Points', align: 'right', cell: (d) => d.points || '' },
        ]} />
      </Figure>
      {penalties.length > 0 && (
        <Figure title="Penalties" hint="Officials add time to a driver’s race, or make them wait in the pits, when they break a rule.">
          <ul className="flex flex-col gap-2">{penalties.map((p) => <li key={`${p.driver}-${p.t}`} className="flex gap-3"><span className="w-24 shrink-0"><DriverName driver={byNumber.get(p.driver)!} /></span><span className="text-soft">{calmCaps(p.text)}</span></li>)}</ul>
        </Figure>
      )}
    </>
  );
}
