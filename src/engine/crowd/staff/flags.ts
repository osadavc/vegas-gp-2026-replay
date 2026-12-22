/**
 * Which flag a marshal at a given place shows. Yellow comes from the race control messages for each marshalling sector and from the safety car periods, green
 * for a while after a sector or the track is cleared, blue when a car that is about to be lapped comes past, the chequered flag from the end of the race.
 * The feed numbers the sectors but does not say where they lie: the borders below are estimated from incidents with a known place.
 */
import type { Telemetry } from '../../../data/telemetry';
import type { RaceMeta, TrackData } from '../../../types';
import { ramp } from './acts';

export type FlagKind = 'yellow' | 'green' | 'blue' | 'chequered';
export const FLAG_COLOUR: Record<FlagKind, number> = { yellow: 0xffd400, green: 0x00a84a, blue: 0x1450d8, chequered: 0xf4f4f4 };
/** Sector number, lap distance where it starts. */
const SECTORS: [number, number][] = [[1, 0], [4, 1000], [6, 1560], [8, 1950], [9, 2030], [17, 4850], [18, 5130], [19, 5240], [20, 5700], [21, 6000], [22, 1e9]];
const FADE = .6;
const borders = (n: number) => { for (let i = 0; i < SECTORS.length - 1; i++) { const [a, s0] = SECTORS[i], [b, s1] = SECTORS[i + 1]; if (n >= a && n < b) return s0 + ((s1 - s0) * (n - a)) / (b - a); } return 0; };
interface Show { kind: FlagKind; s0: number; s1: number; t0: number; t1: number }

export class Flags {
  private readonly shows: Show[] = []; private readonly live: Show[] = []; private readonly backs: number[] = [];
  constructor(private readonly race: RaceMeta, private readonly telemetry: Telemetry, private readonly track: TrackData) {
    const open = new Map<number, number>(), L = track.length; const end = (n: number, t: number) => { const t0 = open.get(n); if (t0 === undefined) return; open.delete(n); const s0 = borders(n), s1 = Math.min(L, borders(n + 1)); this.shows.push({ kind: 'yellow', s0, s1, t0, t1: t }, { kind: 'green', s0, s1, t0: t + .8, t1: t + 14 }); };
    for (const m of race.raceControl) {
      const n = Number(/TRACK SECTOR (\d+)/.exec(m.message)?.[1]); if (m.category !== 'Flag') continue;
      if (/YELLOW/.test(m.flag ?? '') && n) { if (!open.has(n)) open.set(n, m.t); } else if (m.flag === 'CLEAR') { if (n) end(n, m.t); else for (const k of [...open.keys()]) end(k, m.t); }
    }
    for (const n of [...open.keys()]) end(n, race.tEnd);
    race.trackStatus.forEach((q, i) => { const t1 = race.trackStatus[i + 1]?.t ?? race.tEnd, around = { s0: 0, s1: L }; if (/safety|vsc|virtual/i.test(q.status)) this.shows.push({ kind: 'yellow', ...around, t0: q.t, t1 }, { kind: 'green', ...around, t0: t1 + .8, t1: t1 + 16 }); });
    const over = race.trackStatus.find((q) => q.status === 'chequered'); if (over) this.shows.push({ kind: 'chequered', s0: 60, s1: 130, t0: over.t - 6, t1: over.t + 150 });
  }

  /** Once per frame, before asking for single places. */
  update(t: number) {
    const { live, backs, race, telemetry, track } = this; live.length = backs.length = 0; for (const s of this.shows) if (t > s.t0 && t < s.t1 + FADE) live.push(s);
    if (t < 60 || live.some((s) => s.s1 - s.s0 > 5000)) return; const L = track.length, n = race.drivers.length;
    for (let i = 0; i < n; i++) { const a = telemetry.value(i, 'dist', t), va = telemetry.value(i, 'speed', t); if (va < 60) continue; let gap = 1e9; for (let j = 0; j < n; j++) { if (j === i) continue; const b = telemetry.value(j, 'dist', t); if (b - a < L * .6 || telemetry.value(j, 'speed', t) < 60) continue; const g = L - ((b - a) % L); if (g < gap) gap = g; } if (gap < 75) backs.push((((a % L) + L) % L), ramp((75 - gap) / 20)); }
  }

  /** How much the flag at this place is up, 0..1, and which one. */
  at(s: number, t: number, starter: boolean, out: { kind: FlagKind; up: number }) {
    out.up = 0; for (const q of this.live) { if (s < q.s0 || s > q.s1 || (q.kind === 'chequered') !== starter) continue; const up = Math.min(ramp((t - q.t0) / FADE), ramp((q.t1 + FADE - t) / FADE)); if (up > out.up) { out.up = up; out.kind = q.kind; } }
    if (out.up === 0 && !starter) for (let i = 0; i < this.backs.length; i += 2) { const L = this.track.length, ahead = (((s - this.backs[i]) % L) + L) % L; if (ahead > 170) continue; const up = this.backs[i + 1] * Math.min(ramp(ahead / 15), ramp((170 - ahead) / 25)); if (up > out.up) { out.up = up; out.kind = 'blue'; } }
    return out;
  }
}
