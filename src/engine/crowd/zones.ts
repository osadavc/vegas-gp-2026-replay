/** Where people are: reads the zone files and builds plausible zones from the track until they exist. */
import type { TeamId, TrackData } from '../../types';

export type Vec3 = [number, number, number];
export type ZoneKind = 'stand' | 'standing' | 'terrace' | 'marshal' | 'photographer' | 'crew';
export interface Zone {
  id: string; kind: ZoneKind; name?: string;
  /** 0..1, share of seats taken. */
  occupancy?: number;
  /** People per square metre for areas. */
  density?: number;
  /** Seat rows: a and b are the ends of the seat's front edge, at floor height. */
  rows?: { a: Vec3; b: Vec3; yaw: number }[];
  polygon?: Vec3[]; yaw?: number;
  avoid?: [number, number, number][];
  points?: [number, number, number, number][];
  team?: TeamId;
  /** Share of the track lighting that arrives here, when it differs from the usual value for this kind. */
  light?: number;
  /** People at work (staff/): their job, how they stand, the height of a seat above y, lap distance, and what they hold or look at. */
  role?: string; pose?: string; seat?: number; s?: number; flags?: boolean; gear?: string; look?: [number, number];
}
export interface TrackPoint { x: number; y: number; z: number; lx: number; lz: number; wl: number; wr: number }

export function trackAt(track: TrackData, s: number): TrackPoint {
  const n = track.count; const f = (((s / track.length) % 1) + 1) % 1 * n; const i = Math.floor(f) % n, j = (i + 1) % n, u = f - Math.floor(f);
  const m = (a: number[]) => a[i] + (a[j] - a[i]) * u;
  return { x: m(track.x), y: m(track.y), z: m(track.z), lx: m(track.leftX), lz: m(track.leftZ), wl: m(track.wallLeft), wr: m(track.wallRight) };
}
/** Point at lateral offset d (+ = left) and the yaw that looks back at the track from there. */
export function offTrack(track: TrackData, s: number, d: number): { p: Vec3; yaw: number } {
  const c = trackAt(track, s); const k = d > 0 ? -1 : 1;
  return { p: [c.x + c.lx * d, c.y, c.z + c.lz * d], yaw: Math.atan2(c.lx * k, c.lz * k) };
}

const arr = <T,>(v: unknown): T[] => (Array.isArray(v) ? (v as T[]) : []);
const vec = (v: unknown): Vec3 | null => {
  if (Array.isArray(v) && v.length >= 3 && v.slice(0, 3).every(Number.isFinite)) return [v[0], v[1], v[2]];
  if (v && typeof v === 'object' && 'x' in v && 'z' in v) { const o = v as { x: number; y?: number; z: number }; return [o.x, o.y ?? 0, o.z]; }
  return null;
};
const num = (...v: unknown[]) => v.find((x): x is number => typeof x === 'number' && Number.isFinite(x));

/** Accepts the agreed format and small variations of it (start/end instead of a/b, facing instead of yaw, areas instead of polygon). */
export function parseZones(json: unknown): Zone[] {
  const root = json as Record<string, unknown>; const out: Zone[] = [];
  const list = Array.isArray(json) ? json : [...arr<unknown>(root.zones), ...arr<unknown>(root.stands), ...arr<object>(root.standing).map((z) => ({ kind: 'standing', ...z }))];
  (list as Record<string, unknown>[]).forEach((z, i) => {
    const kinds: ZoneKind[] = ['stand', 'standing', 'terrace', 'marshal', 'photographer', 'crew'];
    const yaw = num(z.yaw, z.facing);
    const rows = arr<Record<string, unknown>>(z.rows).flatMap((r) => { const a = vec(r.a ?? r.start ?? r.from), b = vec(r.b ?? r.end ?? r.to); return a && b ? [{ a, b, yaw: num(r.yaw, r.facing, yaw) ?? 0 }] : []; });
    const polygon = arr<unknown>(z.polygon ?? z.area ?? z.points3).map(vec).filter((p): p is Vec3 => !!p);
    const raw = String(z.kind ?? z.type ?? ''); const kind = kinds.find((k) => k === raw) ?? (rows.length ? 'stand' : /marshal|recovery/i.test(raw) ? 'marshal' : raw === 'camera' ? 'photographer' : /photo/i.test(raw) ? 'photographer' : /terrace|balcony|suite/i.test(raw) ? 'terrace' : 'standing');
    const points = arr<number[]>(z.points).filter((p) => Array.isArray(p) && p.length >= 3).map((p) => [p[0], p[1], p[2], p[3] ?? yaw ?? 0] as [number, number, number, number]);
    if (raw === 'camera' || raw === 'recovery') z.role ??= raw;
    if (rows.length || polygon.length > 2 || points.length) out.push({ id: String(z.id ?? z.name ?? i), kind, name: z.name as string | undefined, occupancy: num(z.occupancy), density: num(z.density), rows, polygon, yaw, avoid: arr(z.avoid), points, team: z.team as TeamId | undefined, light: num(z.light), role: z.role as string | undefined, pose: z.pose as string | undefined, seat: num(z.seat), s: num(z.s), flags: z.flags === true, gear: z.gear as string | undefined, look: Array.isArray(z.look) && z.look.length >= 2 ? [Number(z.look[0]), Number(z.look[z.look.length - 1])] : undefined });
  });
  return out;
}

/** Test stands: a tall one on the main straight, others at a few corners. Only used when crowd_zones.json is missing. */
export function fallbackZones(track: TrackData): Zone[] {
  const zones: Zone[] = [];
  const stand = (id: string, s0: number, s1: number, side: 1 | -1, setback: number, count: number, rise = .42, pitch = .8, occupancy = .95) => {
    const rows: Zone['rows'] = []; const bay = 13, aisle = 1.3;
    for (let s = s0; s < s1; s += bay + aisle) for (let k = 0; k < count; k++) {
      const c = trackAt(track, s), e = trackAt(track, Math.min(s1, s + bay)); const d0 = side * ((side > 0 ? c.wl : c.wr) + setback + k * pitch), d1 = side * ((side > 0 ? e.wl : e.wr) + setback + k * pitch);
      const a = offTrack(track, s, d0), b = offTrack(track, Math.min(s1, s + bay), d1); const h = 1.6 + k * rise; a.p[1] += h; b.p[1] += h; rows.push({ a: a.p, b: b.p, yaw: a.yaw });
    }
    zones.push({ id, kind: 'stand', occupancy, rows });
  };
  const L = track.length;
  stand('test-main', L - 330, L + 150, -1, 9, 34);
  stand('test-main-far', L - 180, L + 120, 1, 26, 22);
  for (const c of track.corners.filter((_, i) => i % 3 === 0)) stand(`test-t${c.number}`, c.s - 60, c.s + 70, c.direction === 'L' ? -1 : 1, 10, 20);
  for (const s of [900, 2300, 3300, 4300]) for (const side of [1, -1] as const) {
    const poly: Vec3[] = []; const near: Vec3[] = []; let yaw = 0;
    for (let k = 0; k <= 4; k++) { const q = trackAt(track, s + k * 18); const w = side > 0 ? q.wl : q.wr; const a = offTrack(track, s + k * 18, side * (w + 4)), b = offTrack(track, s + k * 18, side * (w + 13)); near.push(a.p); poly.unshift(b.p); yaw = a.yaw; }
    zones.push({ id: `test-ga-${s}-${side}`, kind: 'standing', density: 1.6, polygon: [...near, ...poly], yaw });
  }
  return zones;
}

/** The guests on the pit building decks are about a third as bright as the road in race frames 395 and 400: more than the walls around them. */
const DECKS = 4;
/**
 * People are placed by three files in the same format: crowd_zones.json (stands and trackside platforms, circuit agent), paddock_zones.json (pit building terraces,
 * pit wall, machines; paddock agent) and crowd_staff.json (marshals, photographers, small groups along the walls; blender/env/crowd/staff.py).
 * The test stands only fill in while the first one is missing. Pit crews are not zones: see pit/.
 */
export async function loadZones(track: TrackData, options: { fallback: boolean }): Promise<{ zones: Zone[]; staff: Zone[]; lenses: Vec3[]; test: boolean }> {
  let lenses: Vec3[] = [];
  const read = async (url: string) => {
    try { const r = await fetch(url, { cache: 'no-cache' }); return r.ok && (r.headers.get('content-type') ?? '').includes('json') ? parse(await r.json()) : []; } catch { return []; }
  };
  /** crowd_staff.json also lists the TV cameras, so that nobody stands in front of one. */
  const parse = (json: unknown) => { const l = (json as { lenses?: Vec3[] }).lenses; if (Array.isArray(l)) lenses = l; return parseZones(json); };
  const [circuit, paddock, own] = await Promise.all([read('/data/crowd_zones.json'), read('/models/env/paddock_zones.json'), read('/models/env/crowd_staff.json')]); const test = !circuit.length && options.fallback;
  const works = (z: Zone) => z.kind === 'marshal' || z.kind === 'photographer' || z.kind === 'crew';
  // The first marshal points of crowd_zones.json (no role) are superseded by crowd_staff.json. Places from the scenery agents win over ours within 5 m.
  // The person with the chequered flag takes the place of the official who stands there.
  const flag = own.find((z) => z.role === 'starter')?.points?.[0], other = (z: Zone) => !flag || !z.points || (z.points = z.points.filter((p) => (p[0] - flag[0]) ** 2 + (p[2] - flag[2]) ** 2 > .6)).length > 0;
  const given = [...circuit.filter((z) => works(z) && z.role), ...paddock.filter(works)].filter(other), taken = given.flatMap((z) => z.points ?? []);
  const rest = own.filter(works).flatMap((z) => { const points = z.points!.filter((p) => z.role === 'starter' || !taken.some((q) => Math.abs(q[1] - p[1]) < 1.5 && (q[0] - p[0]) ** 2 + (q[2] - p[2]) ** 2 < 25)); return points.length ? [{ ...z, points }] : []; });
  // Only the pit building's terraces have their own bright lights; other terraces are lit about like the front of a standing area (estimated).
  const zones = [...(test ? fallbackZones(track) : circuit.filter((z) => !works(z)).map((z) => (z.kind === 'terrace' ? { ...z, light: .35 } : z))), ...paddock.filter((z) => !works(z)).map((z) => (z.kind === 'terrace' && z.light ? { ...z, light: z.light * DECKS } : z)), ...own.filter((z) => !works(z))];
  return { zones, staff: [...given, ...(own.length ? rest : circuit.filter(works))], lenses, test };
}
