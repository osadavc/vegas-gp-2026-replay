/** Everybody who works beside the track: turns the staff zones into people with a job, clothes and habits. */
import type { TeamId, TrackData } from '../../../types';
import { KITS, STAFF_ROW, TEAMS } from '../pit/kit';
import { zoneGlow } from '../people';
import type { Zone } from '../zones';
import { hash, type ClipName, type Habit } from './acts';

export type Gear = 'none' | 'tripod' | 'shoulder' | 'lens' | 'flag';
/** The fixed part of a person's instance data. */
export interface Look { cloth: [number, number, number, number]; look: [number, number, number, number]; height: number }
export interface Staff {
  x: number; y: number; z: number; yaw: number; s: number; seed: number; phase: number; look: Look; habit: Habit; gear: Gear; flags: boolean; starter: boolean;
  /** Clip for work with the cars: photographers and camera operators. */
  shoot: ClipName | null; rest: ClipName;
  /** Looks at the cars (0..1); engineers mostly watch their screens. */
  alert: number; light: number; back: number;
}
export interface Group { x: number; y: number; z: number; radius: number; people: Staff[] }

const hex = (h: string) => parseInt(h.slice(1), 16);
type Row = keyof typeof STAFF_ROW;
interface Dress { row: Row | TeamId; top: string; sleeves?: string; trim: string; legs: string; hat: string; whole?: boolean; gloves?: string; parts: [string[], number][] }
const DRESS: Record<string, Dress> = {
  marshal: { row: 'marshal', top: '#ff5a08', trim: '#e9e9e4', legs: '#ff5a08', hat: '#eceae6', whole: true, gloves: '#26282c', parts: [[['helmetOpen', 'headset'], 5], [['helmetOpen'], 5], [['cap', 'hairShort', 'headset'], 1]] },
  /** On the pit wall they wear black with a pale or salmon vest (race frames 381.5, 383.5, 401); full orange is worn out on the track. */
  pitMarshal: { row: 'marshal', top: '#e79a72', sleeves: '#15161a', trim: '#e9e9e4', legs: '#15161a', hat: '#eceae6', gloves: '#17181b', parts: [[['helmetOpen', 'headset'], 3], [['helmetOpen'], 2]] },
  pitMarshalPale: { row: 'marshal', top: '#ddd6c8', sleeves: '#15161a', trim: '#e9e9e4', legs: '#15161a', hat: '#eceae6', gloves: '#17181b', parts: [[['helmetOpen', 'headset'], 3], [['helmetOpen'], 2]] },
  medical: { row: 'medical', top: '#e8e8e4', trim: '#c8102e', legs: '#16203a', hat: '#e8e8e4', parts: [[['helmetOpen'], 1], [['cap', 'hairShort', 'radio'], 3]] },
  recovery: { row: 'recovery', top: '#d6f000', sleeves: '#20242c', trim: '#20242c', legs: '#1b2430', hat: '#ff6a10', gloves: '#6b5a3a', parts: [[['helmetOpen', 'radio'], 3], [['cap', 'hairShort', 'radio'], 2]] },
  security: { row: 'security', top: '#101114', trim: '#ffd21f', legs: '#121317', hat: '#101114', parts: [[['cap', 'hairShort', 'radio'], 3], [['hairShort', 'radio', 'headset'], 3], [['beanie', 'radio'], 1]] },
  official: { row: 'official', top: '#12285c', trim: '#e8eaee', legs: '#17191d', hat: '#e9e9e6', parts: [[['helmetOpen', 'headset', 'radio'], 4], [['hairShort', 'headset', 'radio'], 3], [['cap', 'hairShort', 'radio'], 2]] },
  photographer: { row: 'photographer', top: '#4fa9d0', sleeves: '#15171b', trim: '#15171b', legs: '#1c2027', hat: '#17191d', parts: [[['cap', 'hairShort', 'camera', 'backpack'], 3], [['hairShort', 'camera', 'backpack'], 4], [['beanie', 'camera'], 2], [['hairCurly', 'camera'], 1]] },
  camera: { row: 'camera', top: '#121316', trim: '#2a2c31', legs: '#17181b', hat: '#141518', parts: [[['cap', 'hairShort', 'headset'], 3], [['hairShort', 'headset'], 3], [['beanie', 'headset'], 1]] },
  guest: { row: 'plain', top: '#17191d', trim: '#33363c', legs: '#1a2230', hat: '#17191d', parts: [[['hairShort'], 4], [['cap', 'hairShort'], 2], [['hairCurly'], 1], [['beanie'], 1]] },
};
/** Team people in shirts and jackets: engineers on the pit wall, mechanics at the garage doors. */
const teamDress = (team: TeamId, mechanic: boolean): Dress => { const k = KITS[team]; return { row: team, top: k.suit, trim: k.trim, legs: mechanic ? k.legs ?? k.suit : '#16181d', hat: k.jack?.suit ?? (team === 'racingbulls' ? '#1f3fc2' : k.suit), whole: mechanic, gloves: undefined, parts: mechanic ? [[['hairShort', 'headset', 'radio'], 2], [['cap', 'hairShort', 'radio'], 2]] : [[['cap', 'hairShort', 'headset'], 3], [['hairShort', 'headset', 'radio'], 4]] }; };

export function dress(part: Record<string, number>, d: Dress, seed: number): Look {
  const r = (k: number) => hash(seed * 7.7 + k * 3.3); let q = r(1) * d.parts.reduce((s, p) => s + p[1], 0), pick = d.parts[0][0]; for (const [p, w] of d.parts) { q -= w; if (q < 0) { pick = p; break; } }
  const skin = [0, 1, 1, 2, 2, 3, 3, 4, 5, 6, 7][Math.floor(r(3) * 11)], hair = skin > 3 ? Math.floor(r(4) * 2) : Math.floor(r(4) * 8), row = d.row in STAFF_ROW ? STAFF_ROW[d.row as Row] : TEAMS.indexOf(d.row as TeamId);
  const design = d.row in KITS ? KITS[d.row as TeamId].design : 0, style = design | (Math.floor(r(2) * 8) << 3) | (skin << 6) | (d.sleeves ? 1 << 9 : 0) | (hair << 19);
  return { cloth: [hex(d.top), hex(d.sleeves ?? d.trim), hex(d.legs), hex(d.hat)], look: [style, pick.reduce((s, k) => s | (1 << part[k]), 1), d.gloves ? hex(d.gloves) : -1, 4 * row + (d.whole ? 128 : 0)], height: .95 + r(5) * .10 };
}

const ROLES = ['marshal', 'photographer', 'camera', 'official', 'engineer', 'mechanic', 'medical', 'recovery', 'crane', 'security', 'driver', 'starter', 'guest'] as const; type Role = (typeof ROLES)[number];
export function buildStaff(zones: Zone[], part: Record<string, number>, track: TrackData): Group[] {
  const all: Staff[] = []; let n = 0;
  const lapAt = (x: number, z: number) => { let best = Infinity, s = 0; for (let q = 0; q < track.count; q += 2) { const e = (track.x[q] - x) ** 2 + (track.z[q] - z) ** 2; if (e < best) { best = e; s = (q / track.count) * track.length; } } return s; };
  for (const z of zones) {
    if (!z.points?.length || z.kind === 'standing' || z.kind === 'stand' || z.kind === 'terrace') continue; const wanted = z.role ?? (z.kind === 'crew' ? 'mechanic' : z.kind); const role: Role = (ROLES as readonly string[]).includes(wanted) ? (wanted as Role) : 'official';
    z.points.forEach((p, i) => {
      const seed = ++n * 1.37 + 400, r = (k: number) => hash(seed * 5.1 + k * 2.9), sit = z.pose === 'sit', seat = z.seat ?? .88, s = z.s ?? lapAt(p[0], p[2]); let yaw = p[3]; if (z.look) yaw = Math.atan2(z.look[0] - p[0], z.look[1] - p[2]);
      const team = z.team, D = role === 'engineer' && team ? teamDress(team, false) : role === 'mechanic' && team ? teamDress(team, true) : role === 'starter' || (role === 'official' && /^pit-/.test(z.id) && s > 94 && s < 104) ? DRESS.pitMarshalPale : role === 'marshal' && /^pit-/.test(z.id) ? (r(6) < .6 ? DRESS.pitMarshal : DRESS.pitMarshalPale) : role === 'crane' || role === 'driver' ? DRESS.recovery : DRESS[role] ?? DRESS.official;
      const gear: Gear = role === 'camera' ? (z.gear === 'none' ? 'none' : z.gear === 'shoulder' ? 'shoulder' : z.gear === 'tripod' || z.pose === 'operate' || !team ? 'tripod' : 'shoulder') : role === 'photographer' ? 'lens' : (z.flags && i === 0 && role === 'marshal') || role === 'starter' ? 'flag' : 'none';
      const habit: Habit = sit ? (seat > .6 && seat < 1 ? 'stool' : 'driver') : z.pose === 'lean' ? 'wall' : role === 'marshal' ? 'marshal' : role === 'security' ? 'security' : role === 'official' || role === 'starter' || role === 'engineer' ? 'official' : role === 'camera' ? 'outside' : 'stand';
      const drop = sit ? seat - (habit === 'stool' ? .74 : .45) : 0, look = dress(part, D, seed); if (gear !== 'lens') look.look[1] &= ~(1 << part.camera); if (sit) look.height = 1;
      all.push({
        x: p[0], y: p[1] + drop, z: p[2], yaw, s, seed, phase: r(1), look, habit, gear, flags: gear === 'flag', starter: role === 'starter',
        shoot: role === 'photographer' ? (z.pose === 'crouch' || r(2) < .16 ? 'lowLens' : 'photo') : gear === 'shoulder' ? 'shoulder' : null, rest: r(3) < .5 ? 'check' : 'standA',
        alert: role === 'engineer' ? .12 : role === 'security' ? .35 : sit ? .5 : .55 + .4 * r(4), light: z.light ?? (z.kind === 'crew' ? .60 : 1.1), back: zoneGlow(s, p[0], p[2], track, 1.0),
      });
    });
  }
  // Groups of about 30 m for culling.
  const cells = new Map<string, Staff[]>(); for (const a of all) { const k = `${Math.floor(a.x / 30)}:${Math.floor(a.z / 30)}`; const g = cells.get(k); if (g) g.push(a); else cells.set(k, [a]); }
  return [...cells.values()].map((people) => { const g: Group = { x: 0, y: 0, z: 0, radius: 0, people }; for (const a of people) { g.x += a.x / people.length; g.y += (a.y + 1) / people.length; g.z += a.z / people.length; } for (const a of people) g.radius = Math.max(g.radius, Math.hypot(a.x - g.x, a.y + 1 - g.y, a.z - g.z) + 1.8); return g; });
}
