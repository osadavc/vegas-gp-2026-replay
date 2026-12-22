import type { RaceMeta, TrackEffect } from '../../types';

type Kind = TrackEffect['kind'];

/** Smoke, sparks and dust listed in race.json, by kind and car. Where the list has nothing, the callers use their own rules. */
export class TrackEffects {
  private lists = new Map<Kind, TrackEffect[][]>();
  constructor(race: RaceMeta) {
    const index = new Map(race.drivers.map((d, i) => [d.number, i]));
    for (const e of race.effects ?? []) {
      const i = index.get(e.driver); if (i === undefined) continue;
      let cars = this.lists.get(e.kind); if (!cars) this.lists.set(e.kind, (cars = race.drivers.map(() => [])));
      cars[i].push(e);
    }
    for (const cars of this.lists.values()) for (const list of cars) list.sort((a, b) => a.t - b.t);
  }
  has(kind: Kind) { return this.lists.has(kind); }
  /** The entries of one car that touch the span from..to. */
  within(kind: Kind, car: number, from: number, to: number, out: TrackEffect[]) {
    out.length = 0; const list = this.lists.get(kind)?.[car]; if (!list?.length) return out;
    let lo = 0, hi = list.length; while (lo < hi) { const m = (lo + hi) >> 1; if (list[m].t <= to) lo = m + 1; else hi = m; }
    // Entries are short, so a handful before the end of the span is enough.
    for (let k = lo - 1; k >= 0 && k >= lo - 8; k--) if (list[k].tEnd >= from) out.push(list[k]);
    return out;
  }
  /** Strength at one moment among entries already picked: rises and falls softly over a tenth of a second. */
  static strength(list: TrackEffect[], t: number) { let best = 0; for (const e of list) if (t >= e.t && t <= e.tEnd) best = Math.max(best, e.strength * Math.min(1, (t - e.t) / 0.08 + 0.3, (e.tEnd - t) / 0.12 + 0.2)); return best; }
}
