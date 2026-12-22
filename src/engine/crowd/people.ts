/** Turns zones into individual people: who they are, what they wear and how easily they get excited. */
import type { TeamId, TrackData } from '../../types';
import type { CrowdAssets } from './assets';
import { hashString, noise2, pick, rng, weighted, type Rng } from './random';
import type { Vec3, Zone } from './zones';

export const TEXELS = 4;
export const MESH_VARIANTS = ['maleShort', 'maleCurly', 'maleCap', 'maleBeanie', 'maleSpecial', 'femaleLong', 'femaleTail', 'femaleCap', 'femaleBeanie', 'femaleSpecial'] as const;

export interface People {
  count: number;
  /** TEXELS x vec4 per person; see shaders.ts for the layout. */
  data: Float32Array;
  x: Float32Array; y: Float32Array; z: Float32Array; jitter: Float32Array; variant: Uint8Array;
  /** Index into the lights list flags: 1 = phone torch or flash, 2 = waves a flag. */
  extra: Uint8Array;
  blocks: Block[];
}
export interface Block { start: number; count: number; x: number; y: number; z: number; radius: number; yaw: number; s: number; tint: [number, number, number]; ground: number; light: number; /** How much people melt together with distance, 0..1. */ soft: number; /** +1 = left of the track, -1 = right. */ side: number; staff: boolean }

const hex = (h: string) => parseInt(h.slice(1), 16);
const TEAMS: Record<TeamId, { main: string[]; accent: string[]; flag: number; fans: number }> = {
  mclaren: { main: ['#ff8000', '#ff8000', '#17181c'], accent: ['#17181c', '#ffffff', '#ff8000'], flag: 0, fans: 17 },
  redbull: { main: ['#1a2750', '#16214a', '#f2f2f2'], accent: ['#d8172f', '#ffc906', '#1a2750'], flag: 1, fans: 17 },
  mercedes: { main: ['#121417', '#e9ecee', '#121417'], accent: ['#00c8b4', '#121417', '#c5cacc'], flag: 2, fans: 14 },
  ferrari: { main: ['#d40009', '#d40009', '#c4000a'], accent: ['#ffd21f', '#ffffff', '#17181c'], flag: 3, fans: 23 },
  astonmartin: { main: ['#005a51', '#00665e'], accent: ['#cedc00', '#ffffff'], flag: 4, fans: 6 },
  williams: { main: ['#0b2a6b', '#1868db'], accent: ['#41c3f2', '#ffffff'], flag: 5, fans: 5 },
  alpine: { main: ['#0b2347', '#0093cc'], accent: ['#ff87bc', '#ffffff'], flag: 6, fans: 3 },
  racingbulls: { main: ['#eef0f6', '#1f3fc2'], accent: ['#1f3fc2', '#e2203a'], flag: 7, fans: 4 },
  audi: { main: ['#1b1c1f', '#c4c8cc'], accent: ['#e00034', '#e00034'], flag: 8, fans: 4 },
  haas: { main: ['#f0f0f2', '#1a1a1c'], accent: ['#e6002b', '#e6002b'], flag: 9, fans: 4 },
  cadillac: { main: ['#141518', '#e6e7ea'], accent: ['#c9ccd2', '#141518'], flag: 10, fans: 8 },
};
/** Pit crew overalls. Ferrari, Red Bull, Mercedes and McLaren as filmed in the 2026 race; the rest follow the team colours (estimated). */
const CREW: Record<TeamId, { suit: string; trim: string; helmet: string }> = {
  ferrari: { suit: '#c8000c', trim: '#f2f2f2', helmet: '#c8000c' }, redbull: { suit: '#141c38', trim: '#eceef2', helmet: '#141c38' }, mercedes: { suit: '#101214', trim: '#00a896', helmet: '#101214' },
  mclaren: { suit: '#e87200', trim: '#17181c', helmet: '#e87200' }, astonmartin: { suit: '#004f48', trim: '#cedc00', helmet: '#004f48' }, williams: { suit: '#0b2a6b', trim: '#eceef2', helmet: '#0b2a6b' },
  alpine: { suit: '#10244a', trim: '#ff87bc', helmet: '#0093cc' }, racingbulls: { suit: '#e4e6ec', trim: '#1f3fc2', helmet: '#e4e6ec' }, audi: { suit: '#1b1c1f', trim: '#e00034', helmet: '#c4c8cc' },
  haas: { suit: '#18181a', trim: '#e6002b', helmet: '#eceef0' }, cadillac: { suit: '#141518', trim: '#e6e7ea', helmet: '#e6e7ea' },
};
const FANS = (Object.keys(TEAMS) as TeamId[]).map((t) => [t, TEAMS[t].fans] as const);
/** What people wore on the night (2026 race footage): black and charcoal nearly everywhere, denim, a few pale or red jackets. */
const COATS = [['#0c0d0f', 34], ['#15171a', 20], ['#1e2126', 11], ['#161d2c', 9], ['#2a2d32', 7], ['#44474d', 4], ['#6d7075', 2.5], ['#a9a9a6', 2], ['#dcd9d2', 3.5], ['#2f261f', 3], ['#5b4632', 1.5], ['#262d22', 2], ['#4a161c', 1.5], ['#8a1c22', 2], ['#9c8a70', 1.5], ['#1e3a5c', 1.5]] as const;
/** Guests on the decks: more jeans jackets, pale coats and team colours than in the stands. */
const DECK_COATS = [...COATS.map(([c, w]) => [c, w * .62] as [string, number]), ['#dcd9d2', 5], ['#8f9298', 4], ['#3d5170', 5], ['#b8a88c', 3], ['#c9ccd2', 4], ['#7a2026', 2]] as [string, number][];
const LEGS = [['#101114', 38], ['#1a2230', 22], ['#26364e', 14], ['#3d5170', 8], ['#5e6f86', 4], ['#26272a', 8], ['#6b604e', 3], ['#a3977f', 2], ['#2f3528', 1]] as const;
const HATS = [['#0d0e10', 44], ['#161d2e', 12], ['#d8d5cf', 9], ['#3a3d42', 8], ['#6a181d', 5], ['#5e4a34', 2]] as const;
const LANYARD = 1 << 12;

/**
 * Share of the track lighting that arrives at each kind of place, tuned against brightness measured in 2026 broadcast frames relative to the
 * road: main grandstand about 2 %, turn 5-9 stands 2-5 %, pit building terraces 24-37 %, pit crew about 100 %. Depends on the engine's grade.
 */
export const LIGHT_SHARE: Record<Zone['kind'], number> = { stand: .26, standing: .32, terrace: 2.2, marshal: .35, photographer: .25, crew: 2.4 };
/** Turns 5 to 9 run past the magenta T-Mobile walls; the stand on the drivers' right catches most of it. Extent along the lap: estimated from the footage. */
const MAGENTA = { from: 1450, to: 2330, colour: [1, .05, .46] as const, right: 2.8, left: .45, rightShare: .30, leftShare: 3.4 };
const WARM = [1, .84, .68] as const;
/** White light from behind and above everywhere else: light towers, food stalls and stairs behind the stands (estimated from the bright rims in the 2026 T-camera shots). */
const LAMPS = .55;
/** Turns 3 and 4 and the Koval straight: the Heineken stands glow green in the race video. */
const GREEN = { from: 520, to: 1180, colour: [.05, 1, .18] as const, strength: 1.0 };

/** Coloured light from signs and lit walls at a place on the lap; side +1 = left. */
export function zoneTint(s: number, side: number, x: number, z: number): [number, number, number] {
  const pink = s > MAGENTA.from && s < MAGENTA.to, lime = s > GREEN.from && s < GREEN.to, hue = pink ? MAGENTA.colour : lime ? GREEN.colour : WARM;
  const k = lime ? GREEN.strength * (.6 + .8 * noise2(x / 22, z / 22, 9)) : pink ? (side < 0 ? MAGENTA.right : MAGENTA.left) * (.6 + .8 * noise2(x / 22, z / 22, 9)) : 0, w = LAMPS * (.55 + .9 * noise2(x / 30, z / 30, 9)) * (pink ? .35 : lime ? .5 : 1); return [hue[0] * k + WARM[0] * w, hue[1] * k + WARM[1] * w, hue[2] * k + WARM[2] * w];
}
/** The same for people at work, as one number (3 x 8 bits, 64 = 1), with some white light from the street behind them. */
export function zoneGlow(s: number, x: number, z: number, track: TrackData, white: number): number {
  const i = Math.floor((s / track.length) * track.count) % track.count, side = Math.sign((x - track.x[i]) * track.leftX[i] + (z - track.z[i]) * track.leftZ[i]) || 1; const c = zoneTint(s, side, x, z), q = (v: number) => Math.min(255, Math.round((v * .8 + .30 * white) * 64)); return (q(c[0]) << 16) | (q(c[1]) << 8) | q(c[2] * 1.05);
}

interface Draft { x: number; y: number; z: number; yaw: number; h: number; heavy: number; phase: number; mood: number; acts: number; parts: number; style: number; top: number; accent: number; legs: number; hat: number; variant: number; extra: number; zone: number; staff: boolean; kind: Zone['kind'] }

function polygonArea(p: Vec3[]) { let a = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; a += p[i][0] * q[2] - q[0] * p[i][2]; } return Math.abs(a) / 2; }
function inside(p: Vec3[], x: number, z: number) { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i], b = p[j]; if ((a[2] > z) !== (b[2] > z) && x < ((b[0] - a[0]) * (z - a[2])) / (b[2] - a[2]) + a[0]) c = !c; } return c; }
/** Height by inverse-distance over the corners: exact for flat areas, smooth for gentle slopes. */
function heightIn(p: Vec3[], x: number, z: number) { let w = 0, y = 0; for (const c of p) { const k = 1 / ((c[0] - x) ** 2 + (c[2] - z) ** 2 + .01); w += k; y += c[1] * k; } return y / w; }

export function buildPeople(zones: Zone[], assets: CrowdAssets, track: TrackData | null, limit: number, lenses: Vec3[] = []): People {
  const { part, clip } = assets; const bit = (...p: string[]) => p.reduce((m, k) => m | (1 << part[k]), 0);
  // Expected number of people first, so that very large zones are thinned evenly instead of running over the limit.
  let expected = 0;
  for (const z of zones) { if (z.rows?.length) for (const r of z.rows) expected += (Math.hypot(r.b[0] - r.a[0], r.b[2] - r.a[2]) / .52) * (z.occupancy ?? .92); if (z.polygon?.length) expected += polygonArea(z.polygon) * (z.density ?? 1.5) * .8; expected += z.points?.length ?? 0; }
  const thin = Math.min(1, (limit * .92) / Math.max(1, expected));
  const drafts: Draft[] = [];

  /** A few people who came together: same favourite team, similar mood. */
  interface Party { left: number; team: TeamId; keen: number; mood: number }
  const newParty = (r: Rng): Party => ({ left: weighted(r, [[1, 10], [2, 34], [3, 18], [4, 22], [5, 8], [6, 8]]), team: weighted(r, FANS), keen: r(), mood: r() });

  /** Supporters of one team sit together: about one place in eight belongs to such a group. */
  const cluster = (x: number, z: number): TeamId | null => { const a = noise2(x / 4.5, z / 4.5, 31); return a > .72 ? weighted(rng(Math.floor(x / 9 + .5) * 7919 + Math.floor(z / 9 + .5) * 104729 + 5), FANS) : null; };

  const person = (r: Rng, kind: Zone['kind'], zone: number, x: number, y: number, z: number, yaw: number, party: Party, crew?: TeamId, atRail = false) => {
    const female = r() < (kind === 'crew' ? .10 : kind === 'marshal' ? .25 : kind === 'photographer' ? .2 : .42);
    const seated = kind === 'stand'; let parts = bit('core'), style = 0, extra = 0; let special = false;
    const fan = kind === 'stand' || kind === 'standing' || kind === 'terrace';
    if (lenses.some((l) => (l[0] - x) ** 2 + (l[2] - z) ** 2 < 9 && Math.abs(l[1] - y - 1) < 4)) return; // a TV camera stands here
    const group = kind === 'stand' || kind === 'standing' ? cluster(x, z) : null; const wears = fan && r() < (kind === 'terrace' ? .05 : group ? .5 : .05 + .20 * party.keen); const team = crew ?? group ?? party.team; const T = TEAMS[team]; const which = Math.floor(r() * T.main.length);
    let top = hex(kind === 'terrace' ? weighted(r, DECK_COATS) : weighted(r, COATS)), accent = hex(weighted(r, COATS)), legs = hex(weighted(r, LEGS)), hat = hex(weighted(r, HATS));
    let design = weighted(r, [[0, 46], [1, 20], [4, 22], [6, 7], [5, 5]]);
    if (kind === 'terrace') design = weighted(r, [[0, 62], [6, 9], [4, 20], [1, 9]]);
    if (wears) { top = hex(T.main[which]); accent = hex(T.accent[which % T.accent.length]); design = weighted(r, [[2, 34], [3, 34], [1, 18], [5, 14]]); }
    let sleeveAccent = wears && r() < .3; let tshirt = fan && r() < (design === 2 || design === 5 ? .30 : .015); let shorts = fan && r() < .012; let lanyard = r() < (kind === 'terrace' ? .75 : fan ? .26 : .8);
    // Hair and hats.
    let hatKind = fan ? weighted(r, [['none', 58], ['cap', 25], ['beanie', 17]] as const) : 'none';
    if (kind === 'terrace' && r() < .5) hatKind = 'none';
    if (hatKind !== 'none' && r() < (kind === 'terrace' ? .10 : group ? .8 : .10 + .30 * party.keen)) hat = hex(r() < .7 ? T.main[which] : T.accent[which % T.accent.length]);
    if (r() < .20) parts |= bit('hood');
    let variant = 0; const hair = r();
    if (female) { variant = hair < .62 ? 5 : 6; parts |= variant === 5 ? bit('hairLong') : bit('hairTail'); }
    else if (hair < .10) { variant = 1; parts |= bit('hairCurly'); } else if (hair < .90 || hatKind !== 'none') parts |= bit('hairShort');
    if (hatKind === 'cap') { parts = (parts & ~bit('hairCurly', 'hairTail')) | bit('cap', female ? 'hairLong' : 'hairShort'); variant = female ? 7 : 2; }
    if (hatKind === 'beanie') { parts = (parts & ~bit('hairCurly', 'hairTail')) | bit('beanie', female ? 'hairLong' : 'hairShort'); variant = female ? 8 : 3; }

    // Actions: one calm pose and up to three ways of celebrating.
    const C = clip; let calm: number; const seat = seated && r() > .06;
    if (seat) calm = weighted(r, [[C.sitA, 38], [C.sitB, 16], [C.sitC, 22], [C.sitPhone, 14], [C.sitClap, 4]]); else calm = weighted(r, [[C.standA, 40], [C.standB, 22], [C.standC, 26], [C.standDrink, kind === 'terrace' ? 26 : 8]]);
    const act = () => weighted(r, [[C.clap, 20], [C.clapHigh, 13], [C.cheer, 22], [C.pump, 14], [C.jump, 8], [C.film, 13], [C.filmHigh, 13], [C.wave, 9], [C.point, 7], [C.handsHead, 3]] as const);
    let acts = [act(), act(), act()]; let mood = Math.min(1, Math.max(.05, .20 + .62 * (r() * .65 + party.mood * .35) - .12 * (wears ? 1 : 0)));
    if (kind === 'terrace') { acts = acts.map((a) => (a === C.jump || a === C.cheer ? weighted(r, [[C.clap, 2], [C.film, 2], [C.pump, 1]] as const) : a)); mood = Math.min(1, mood + .16); }
    if (atRail) { if (r() < .62) calm = C.leanRail; acts = [weighted(r, [[C.film, 5], [C.leanRail, 3], [C.filmHigh, 2]] as const), weighted(r, [[C.leanRail, 4], [C.clap, 2], [C.point, 2]] as const), weighted(r, [[C.film, 3], [C.clap, 2], [C.wave, 1]] as const)]; }
    if (r() < .10 && fan) acts = acts.map(() => (r() < .5 ? C.film : C.filmHigh));
    if (acts.some((a) => a === C.film || a === C.filmHigh) || calm === C.sitPhone) parts |= bit('phone');
    if (calm === C.standDrink) { parts |= bit('cup'); acts = acts.map((a) => (a === C.film || a === C.filmHigh ? C.clap : a)); parts &= ~bit('phone'); }
    let flag = 0;
    if (fan && r() < (kind === 'terrace' ? 0 : group ? .012 : .0008 + .0022 * party.keen)) { acts = [C.flag, C.flag, C.flag]; parts &= ~bit('phone', 'cup'); if (calm === C.standDrink) calm = C.standA; flag = r() < .62 ? T.flag : weighted(r, [[19, 8], [18, 5], [11, 5], [12, 5], [17, 5], [13, 2], [14, 3], [15, 1], [16, 4], [21, 4], [22, 4], [23, 3], [24, 3], [25, 5]] as const); extra |= 2; mood *= .6; }
    else if (fan && kind !== 'terrace' && r() < .002) { acts = [C.wave, C.wave, C.cheer]; parts = (parts & ~bit('phone', 'cup')) | bit('foam'); if (calm === C.standDrink) calm = C.standA; if (!wears) accent = hex(T.main[which]); special = true; mood *= .7; }
    if (fan && r() < .05 && !seated) { parts |= bit('backpack'); special = true; }

    let h = female ? .93 + r() * .11 : .94 + r() * .115; let heavy = Math.max(0, r() * 1.25 - .35) ** 1.4;
    if (kind === 'marshal') { top = legs = hex(r() < .86 ? '#f25a12' : '#4f9fc4'); accent = hex('#e9e9e4'); design = 7; hat = hex('#e6e6e2'); parts = (parts & ~bit('cup', 'phone', 'foam', 'hood', 'backpack')) | bit('headset'); if (r() < .92) parts |= bit(r() < .82 ? 'helmet' : 'cap'); special = true; sleeveAccent = tshirt = shorts = false; calm = weighted(r, [[C.behind, 5], [C.standB, 2], [C.standA, 3]]); acts = [C.point, C.standA, C.behind]; mood = .8; heavy *= .5; }
    if (kind === 'photographer') { top = hex('#1a1c20'); legs = hex('#20242b'); accent = hex('#e8ff3a'); design = 7; parts = (parts & ~bit('cup', 'phone', 'foam')) | bit('camera', 'backpack'); special = true; shorts = tshirt = false; calm = r() < .55 ? C.photo : C.standA; acts = [C.photo, C.photo, C.photo]; mood = .05; if (r() < .4) extra |= 1; }
    if (kind === 'crew') { const K = CREW[team]; top = legs = hex(K.suit); accent = hex(K.trim); hat = hex(r() < .35 ? K.trim : K.helmet); design = r() < .75 ? 0 : 3; parts = (parts & ~bit('cup', 'phone', 'foam', 'cap', 'beanie', 'hood', 'backpack')) | (r() < .78 ? bit('helmet') : bit('headset') | (r() < .6 ? bit('cap') : 0)); special = true; sleeveAccent = tshirt = shorts = false; calm = weighted(r, [[C.standB, 4], [C.standA, 3], [C.behind, 3]]); acts = [C.clap, C.pump, C.standB]; mood = .75; heavy *= .3; lanyard = false; }
    if (special) variant = female ? 9 : 4;
    // Phone lights: people filming with the torch on.
    if (acts.some((a) => a === C.film || a === C.filmHigh) && r() < .035) extra |= 1;

    const skin = weighted(r, [[0, 16], [1, 24], [2, 19], [3, 14], [4, 10], [5, 8], [6, 6], [7, 3]] as const); const hairColor = skin > 3 ? pick(r, [0, 0, 1]) : weighted(r, [[0, 22], [1, 26], [2, 18], [3, 12], [4, 9], [5, 5], [6, 6], [7, 2]] as const);
    let face = Math.floor(r() * 8); if (female) face = pick(r, [0, 2, 3, 5, 7]);
    style = design | (face << 3) | (skin << 6) | (Number(sleeveAccent) << 9) | (Number(tshirt) << 10) | (Number(shorts) << 11) | (lanyard ? LANYARD : 0) | (flag << 13) | (Number(female) << 18) | (hairColor << 19);
    drafts.push({ x, y, z, yaw, h, heavy: Math.min(1, heavy), phase: r(), mood, acts: calm | (acts[0] << 5) | (acts[1] << 10) | (acts[2] << 15), parts, style, top, accent, legs, hat, variant, extra, zone, staff: !fan, kind });
  };

  zones.forEach((zone, zi) => {
    const r = rng(hashString(zone.id) + 17); let party = newParty(r);
    const next = () => { if (--party.left < 0) party = newParty(r); return party; };
    if (zone.rows?.length) zone.rows.forEach((row, ri) => {
      const dx = row.b[0] - row.a[0], dy = row.b[1] - row.a[1], dz = row.b[2] - row.a[2], len = Math.hypot(dx, dz); const seats = Math.floor(len / .52); if (seats < 1) return;
      for (let i = 0; i < seats; i++) {
        const t = (i + .5) / seats, x = row.a[0] + dx * t, z = row.a[2] + dz * t, y = row.a[1] + dy * t;
        // Empty seats come in clumps; the lower rows fill first.
        const occ = (zone.occupancy ?? .92) * thin; const gap = noise2(x * .22 + ri * .05, z * .22 + ri * .31, zi);
        if (r() > occ * (1.12 - .42 * Math.max(0, gap - .55) / .45 * 2)) { if (r() < .3) party.left = 0; continue; }
        person(r, 'stand', zi, x + (r() - .5) * .07 + Math.sin(row.yaw) * (r() - .5) * .10, y, z + (r() - .5) * .07 + Math.cos(row.yaw) * (r() - .5) * .10, row.yaw + (r() - .5) * .22, next());
      }
    });
    if (zone.polygon && zone.polygon.length > 2) {
      const p = zone.polygon, yaw = zone.yaw ?? 0, fx = Math.sin(yaw), fz = Math.cos(yaw); let front = -Infinity, back = Infinity, lo = Infinity, hi = -Infinity;
      for (const c of p) { const f = c[0] * fx + c[2] * fz, l = c[0] * fz - c[2] * fx; front = Math.max(front, f); back = Math.min(back, f); lo = Math.min(lo, l); hi = Math.max(hi, l); }
      const density = zone.density ?? 1.5; const cell = Math.max(.46, Math.sqrt(1 / (density * 1.9)));
      // Terraces: guests stand shoulder to shoulder at the rail, two or three deep, and thin out behind it.
      if (zone.kind === 'terrace') for (let k = 0; k < 4; k++) for (let l = lo + r() * .4; l < hi; l += .47 + r() * .09) {
        const ff = front - .44 - k * .48 + (r() - .5) * .16, x = ff * fx + l * fz, z = ff * fz - l * fx; if (!inside(p, x, z)) continue;
        if (zone.avoid?.some(([ax, az, ar]) => (x - ax) ** 2 + (z - az) ** 2 < (ar + .3) ** 2)) continue;
        if (r() > [1.1, .98, .80, .50][k] * (.74 + .52 * noise2(l * .16, k * 2.3, zi + 3)) * thin) { if (r() < .3) party.left = 0; continue; }
        person(r, 'terrace', zi, x, heightIn(p, x, z), z, yaw + (r() - .5) * (k ? 1.3 : .8), next(), undefined, k === 0);
      }
      const first = zone.kind === 'terrace' ? 2.2 : .25;
      for (let f = front - first; f > back; f -= cell) for (let l = lo; l < hi; l += cell) {
        const ff = f + (r() - .5) * cell * .75, ll = l + (r() - .5) * cell * .75, x = ff * fx + ll * fz, z = ff * fz - ll * fx; if (!inside(p, x, z)) continue;
        if (zone.avoid?.some(([ax, az, ar]) => (x - ax) ** 2 + (z - az) ** 2 < (ar + .3) ** 2)) continue;
        // Tight against the fence, looser and in groups behind.
        const depth = front - ff; const clump = noise2(x * .45, z * .45, zi + 7); const want = Math.min(1, (zone.kind === 'terrace' ? .62 : 1.05) * Math.exp(-depth / (zone.kind === 'terrace' ? 3 : 9)) + (zone.kind === 'terrace' ? .16 : .30)) * (.35 + 1.25 * clump);
        if (r() > want * thin * Math.min(1.4, density / 1.5)) continue;
        person(r, zone.kind, zi, x, heightIn(p, x, z), z, yaw + (r() - .5) * (depth > 4 ? 1.1 : .5), next());
      }
    }
    for (const q of zone.points ?? []) person(r, zone.kind, zi, q[0], q[1], q[2], q[3], next(), zone.team);
  });

  // Group by zone and a 14 m grid so that every block is one contiguous range.
  const keyed = drafts.map((d) => ({ d, k: `${d.zone}:${Math.floor(d.x / 14)}:${Math.floor(d.z / 14)}` })); const groups = new Map<string, Draft[]>();
  for (const { d, k } of keyed) { const g = groups.get(k); if (g) g.push(d); else groups.set(k, [d]); }
  const n = drafts.length; const width = 1024, rows = Math.max(1, Math.ceil((n * TEXELS) / width));
  const out: People = { count: n, data: new Float32Array(width * rows * 4), x: new Float32Array(n), y: new Float32Array(n), z: new Float32Array(n), jitter: new Float32Array(n), variant: new Uint8Array(n), extra: new Uint8Array(n), blocks: [] };
  const shuffle = rng(99); let i = 0;
  for (const g of groups.values()) {
    const b: Block = { start: i, count: g.length, x: 0, y: 0, z: 0, radius: 0, yaw: 0, s: 0, tint: [1, 1, 1], ground: 0, light: 1, soft: g[0].staff ? 0 : g[0].kind === 'terrace' ? .30 : .75, side: 1, staff: g[0].staff }; let sy = 0, cy = 0;
    // Random order inside a block lets far blocks draw only a share of their people.
    for (let k = g.length - 1; k > 0; k--) { const j = Math.floor(shuffle() * (k + 1)); [g[k], g[j]] = [g[j], g[k]]; }
    for (const d of g) {
      out.data.set([d.x, d.y, d.z, d.yaw, d.h, d.heavy, d.phase, d.mood, d.acts, d.parts, out.blocks.length, d.style, d.top, d.accent, d.legs, d.hat], i * TEXELS * 4);
      out.x[i] = d.x; out.y[i] = d.y; out.z[i] = d.z; out.jitter[i] = .88 + shuffle() * .24; out.variant[i] = d.variant; out.extra[i] = d.extra; i++;
      b.x += d.x; b.y += d.y; b.z += d.z; sy += Math.sin(d.yaw); cy += Math.cos(d.yaw);
    }
    b.x /= g.length; b.y /= g.length; b.z /= g.length; b.yaw = Math.atan2(sy, cy); b.y += 1;
    for (const d of g) b.radius = Math.max(b.radius, Math.hypot(d.x - b.x, d.y + 1 - b.y, d.z - b.z)); b.radius += 1.3;
    if (track) { let best = Infinity; for (let q = 0; q < track.count; q += 3) { const e = (track.x[q] - b.x) ** 2 + (track.z[q] - b.z) ** 2; if (e < best) { best = e; b.s = (q / track.count) * track.length; b.ground = track.y[q]; b.side = Math.sign((b.x - track.x[q]) * track.leftX[q] + (b.z - track.z[q]) * track.leftZ[q]); } } } else b.ground = b.y - 1;
    b.light = (zones[g[0].zone].light ?? LIGHT_SHARE[g[0].kind]) * (.82 + .36 * noise2(b.x / 40, b.z / 40, 5));
    if (b.s > MAGENTA.from && b.s < MAGENTA.to && g[0].kind === 'stand') b.light *= b.side > 0 ? MAGENTA.leftShare : MAGENTA.rightShare; // the small left stand sits right behind the fence and catches white light, the big right one hardly any
    b.tint = zoneTint(b.s, b.side, b.x, b.z);
    out.blocks.push(b);
  }
  return out;
}
