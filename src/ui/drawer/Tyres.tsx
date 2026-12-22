import { useState } from 'react';
import { useReplay } from '../../store';
import type { StintRow } from '../../types';
import { Tyre } from '../bits';
import { COMPOUND } from '../facts';
import { plural, seconds } from '../format';
import { useFacts, useNow, useStandings } from '../state';
import { Figure, Table } from './Plot';
import { DriverName, useSlowLaps } from './parts';

export function Tyres() {
  const facts = useFacts(), { race } = facts, standings = useStandings(), slow = useSlowLaps(), now = useNow();
  const focus = useReplay((s) => s.focus), setFocus = useReplay((s) => s.setFocus), seek = useReplay((s) => s.seek);
  const [hot, setHot] = useState<StintRow | null>(null);
  const used = [...new Set(race.stints.map((s) => s.compound))], pct = (lap: number) => (lap / race.laps) * 100;
  const lap = facts.leaderLapAt(now), total = pct(Math.min(race.laps, lap - 1 + Math.min(1, Math.max(0, (now - race.leaderLapStart[lap - 1]) / ((race.leaderLapStart[lap] ?? facts.winnerFinish) - race.leaderLapStart[lap - 1])))));
  const own = standings.filter((s) => s.state !== 'notStarted');
  return (
    <>
      <Figure title="Who used which tyres" hint="Every driver must use at least two kinds of tyre in a dry race, so everyone stops at least once." note={hot ? <span className="num text-ink">{facts.byNumber.get(hot.driver)!.lastName}: {COMPOUND[hot.compound].name.toLowerCase()} tyres, laps {hot.lapStart} to {hot.lapEnd}{hot.ageAtStart ? `, already ${plural(hot.ageAtStart, 'lap')} old when fitted` : ', new'}</span> : used.map((c) => `${COMPOUND[c].name}: ${COMPOUND[c].about.toLowerCase()}`).join('. ') + '.'}
        table={() => <Table caption="Tyres used" rows={race.stints} rowKey={(s) => `${s.driver}-${s.stint}`} columns={[{ key: 'd', head: 'Driver', cell: (s) => <DriverName driver={facts.byNumber.get(s.driver)!} /> }, { key: 'c', head: 'Tyre', cell: (s) => COMPOUND[s.compound].name }, { key: 'l', head: 'Laps', align: 'right', cell: (s) => `${s.lapStart} to ${s.lapEnd}` }, { key: 'a', head: 'Age when fitted', align: 'right', cell: (s) => s.ageAtStart }]} />}>
        <div className="relative" onPointerLeave={() => setHot(null)}>
          <div className="absolute inset-y-0 right-0 left-24">
            {slow.map((b) => <div key={b.from} className="absolute inset-y-0 bg-caution/12" style={{ left: `${pct(b.from)}%`, width: `${pct(b.to - b.from)}%` }} />)}
          </div>
          {own.map(({ driver, state }) => (
            <div key={driver.number} className={`relative flex h-[1.625rem] items-center ${state === 'out' ? 'opacity-60' : ''}`}>
              <button type="button" onClick={() => setFocus(driver.number)} className={`w-24 shrink-0 truncate pr-2 text-left text-[0.8125rem] ${driver.number === focus ? 'font-bold' : 'text-soft'}`}>{driver.lastName}</button>
              <div className="relative h-full flex-1">
                {race.stints.filter((s) => s.driver === driver.number).map((s) => (
                  <button key={s.stint} type="button" aria-label={`${driver.lastName}, ${COMPOUND[s.compound].name} tyres from lap ${s.lapStart} to ${s.lapEnd}`} onPointerEnter={() => setHot(s)} onFocus={() => setHot(s)}
                    onClick={() => { setFocus(driver.number); const row = facts.laps.get(driver.number)?.find((r) => r.lap === s.lapStart); if (row) seek(row.tStart - (s.lapStart > 1 ? 25 : 0)); }}
                    className={`absolute inset-y-[0.4375rem] ${hot === s ? 'brightness-115' : ''}`} style={{ left: `${pct(s.lapStart - 1)}%`, width: `calc(${pct(s.lapEnd - s.lapStart + 1)}% - 2px)`, background: COMPOUND[s.compound].color }} />
                ))}
              </div>
            </div>
          ))}
          <div className="pointer-events-none absolute inset-y-0 right-0 left-24"><div className="absolute -inset-y-1 -ml-px w-0.5 bg-accent" style={{ left: `${total}%` }} /></div>
        </div>
        <div className="num relative mt-1.5 ml-24 h-4 text-[0.6875rem] text-soft">{[1, 10, 20, 30, 40, 50].filter((l) => l <= race.laps).map((l) => <span key={l} className={`absolute whitespace-nowrap ${l === race.laps ? '-translate-x-full' : l > 1 ? '-translate-x-1/2' : ''}`} style={{ left: `${l === 1 ? 0 : pct(l)}%` }}>Lap {l}</span>)}</div>
        <ul className="mt-3 flex gap-4 text-[0.8125rem]">{used.map((c) => <li key={c} className="flex items-center gap-1.5"><span className="h-2.5 w-4 " style={{ background: COMPOUND[c].color }} />{COMPOUND[c].name}</li>)}</ul>
      </Figure>
      <Figure title="Pit stops" hint="The pit lane has a low speed limit, so a stop costs far more time than the tyre change itself." note="Pick a stop to watch it. A long stop can include a time penalty served there.">
        <Table caption="Pit stops" rows={race.pits.toSorted((a, b) => a.tIn - b.tIn)} rowKey={(p) => `${p.driver}-${p.lap}`} isOn={(p) => p.driver === focus} onPick={(p) => { setFocus(p.driver); seek(p.tIn - 3); }} columns={[
          { key: 'd', head: 'Driver', cell: (p) => <DriverName driver={facts.byNumber.get(p.driver)!} /> },
          { key: 'l', head: 'Lap', align: 'right', cell: (p) => p.lap },
          { key: 's', head: 'Standing still', align: 'right', cell: (p) => (p.stopSeconds == null ? '–' : `${seconds(p.stopSeconds)} s`), strong: (p) => p.stopSeconds != null && p.stopSeconds === Math.min(...race.pits.map((q) => q.stopSeconds ?? Infinity)) },
          { key: 'p', head: 'In the pit lane', align: 'right', cell: (p) => `${seconds(p.laneSeconds)} s` },
          { key: 't', head: 'Tyres', align: 'right', cell: (p) => <span className="inline-flex items-center gap-1.5 align-middle"><Tyre compound={p.from} size="1.0625rem" /><span className="text-xs text-soft">to</span><Tyre compound={p.to} size="1.0625rem" /></span> },
        ]} />
      </Figure>
    </>
  );
}
