/**
 * Draws everybody who works: the pit crews with their loose wheels and tools, and the staff along the pit wall and the track (staff/).
 * Everything is worked out from t each frame, so scrubbing works both ways; people out of view cost nothing.
 */
import * as THREE from 'three';
import type { Telemetry } from '../../../data/telemetry';
import type { Compound, RaceMeta, TrackData } from '../../../types';
import type { CrowdAssets, Lod } from '../assets';
import { MESH_FRAG } from '../shaders';
import { CLIPS, hash, idle, loop, ramp, watch, type Cars, type Clips, type Watch } from '../staff/acts';
import { FLAG_COLOUR, Flags, type FlagKind } from '../staff/flags';
import { buildStaff, type Group, type Look, type Staff } from '../staff/people';
import type { Zone } from '../zones';
import { actorPose, buildCrews, HUB, place, poseActor, poseWheel, type Actor, type Crew, type WheelPose } from './choreography';
import { KITS, PATCH_ROWS, patchTexture, TEAMS } from './kit';
import { gearGeometry, toolGeometry, wheelGeometry } from './props';
import { buildStops } from './schedule';
import { CREW_VERT, GEAR_FRAG, GEAR_VERT, SHADE_FRAG, SHADE_VERT, TOOL_FRAG, TOOL_VERT, WHEEL_FRAG, WHEEL_VERT } from './shaders';

/** Share of the floodlight that reaches the crews; in 2026 footage they are about as bright as the road. */
export const pitLight = { flood: 1.0, /** white light from the garages and the roof, from behind and above */ garage: new THREE.Color(2.1, 2.05, 1.95) };
/** Radii in metres as seen through a 50 degree lens. */
const LIMITS = { close: 12, closeRadius: 7.5, near: 32, nearRadius: 24, shadeRadius: 110, toolRadius: 40, chairRadius: 90, gearRadius: 130, wheelRadius: 100, farRadius: 420, staffRadius: 260 };
const COMPOUNDS: Compound[] = ['SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET'];
const COMPOUND_COLOR = ['#e8202c', '#ffc21a', '#f2f2f2', '#2fae4a', '#2371d8'];
const PEOPLE = ['iAt', 'iPose', 'iCloth', 'iLook', 'iLit'], CREW_PARTS = ['helmet', 'headset', 'hairShort', 'cap', 'radio'], STAFF_PARTS = ['helmetOpen', 'headset', 'hairShort', 'hairCurly', 'cap', 'beanie', 'radio', 'backpack', 'camera'];
/** People near the camera wait here until all are known: how many, and numbers for each. */
const HOLD = 380, WIDTH = 22;
const hex = (h: string) => parseInt(h.slice(1), 16);

/** An instanced draw call whose instances are a few vec4 written each frame. */
class List {
  n = 0; readonly mesh: THREE.Mesh<THREE.InstancedBufferGeometry>; readonly tris: number; private readonly a: THREE.InstancedBufferAttribute[];
  constructor(name: string, g: THREE.InstancedBufferGeometry, material: THREE.Material, names: string[], readonly capacity: number) {
    this.a = names.map((k) => { const b = new THREE.InstancedBufferAttribute(new Float32Array(capacity * 4), 4); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, b); return b; });
    g.instanceCount = 0; this.tris = (g.index?.count ?? 0) / 3; this.mesh = new THREE.Mesh(g, material); this.mesh.name = `pit-${name}`; this.mesh.frustumCulled = this.mesh.matrixAutoUpdate = this.mesh.visible = false;
  }
  set(k: number, x: number, y: number, z: number, w: number) { if (this.n >= this.capacity) return this; const d = this.a[k].array as Float32Array, i = this.n * 4; d[i] = x; d[i + 1] = y; d[i + 2] = z; d[i + 3] = w; return this; }
  next() { if (this.n < this.capacity) this.n++; }
  commit() { this.mesh.geometry.instanceCount = this.n; this.mesh.visible = this.n > 0; if (this.n) for (const b of this.a) { b.clearUpdateRanges(); b.addUpdateRange(0, this.n * 4); b.needsUpdate = true; } }
}
interface Dressed { busy: Look; idle: Look }

export class PitSystem {
  readonly group = new THREE.Group(); readonly crews: Crew[]; readonly staff: Group[]; readonly stats = { crews: 0, close: 0, near: 0, mid: 0, wheels: 0, tools: 0, gear: 0, draws: 0, tris: 0, cpuMs: 0 };
  private readonly close: List[]; private readonly near: List[]; private readonly mid: List[]; private readonly wheels: List; private readonly wheelsFar: List; private readonly tools: List; private readonly gear: List; private readonly chairs: List; private readonly shade: List; private readonly all: List[];
  private readonly clips: Clips; private readonly looks = new Map<Actor, Dressed>(); private readonly materials: THREE.Material[] = []; private readonly flags: Flags;
  private readonly frustum = new THREE.Frustum(); private readonly sphere = new THREE.Sphere(); private readonly m = new THREE.Matrix4(); private readonly w: WheelPose = { x: 0, y: 0, z: 0, yaw: 0, tilt: 0 }; private readonly w2: WheelPose = { x: 0, y: 0, z: 0, yaw: 0, tilt: 0 };
  private readonly flood = { value: pitLight.flood }; private readonly order: { crew: Crew; d: number }[]; private readonly posts: { group: Group; d: number }[]; private readonly look: Watch = { turn: 0, near: 0 }; private readonly pose = actorPose(); private readonly flag: { kind: FlagKind; up: number } = { kind: 'yellow', up: 0 };
  private readonly hold = new Float64Array(HOLD * WIDTH); private readonly waiting: number[] = [];
  private readonly garage: number; private readonly lightYaw: number; private zoom = 1; private eye = new THREE.Vector3();

  constructor(assets: CrowdAssets, shared: Record<string, THREE.IUniform>, track: TrackData, race: RaceMeta, telemetry: Telemetry, zones: Zone[], private readonly cars: Cars) {
    this.group.name = 'pit-crews'; this.group.userData.stats = this.stats; const { head } = assets; this.crews = buildCrews(track, buildStops(race, telemetry), race, telemetry); this.order = this.crews.map((crew) => ({ crew, d: 0 }));
    this.staff = buildStaff(zones, assets.part, track); this.posts = this.staff.map((group) => ({ group, d: 0 })); this.flags = new Flags(race, telemetry, track);
    const rows = new Map([...head.clips.map((c) => [c.name, { start: c.start + head.rows.male, frames: c.frames, seconds: c.seconds }] as const), ...head.pitClips.map((c) => [c.name, c] as const)]);
    this.clips = Object.fromEntries(CLIPS.map((k) => { const r = rows.get(k); if (!r) throw new Error(`crowd_people.bin has no clip "${k}"`); return [k, r]; })) as Clips;

    // The track is to the right of the boxes, and so are the floodlights.
    this.lightYaw = (this.crews[0]?.box.yaw ?? 0) - Math.PI / 2; const G = pitLight.garage, q = (v: number) => Math.min(255, Math.round(v * 64)); this.garage = (q(G.r) << 16) | (q(G.g) << 8) | q(G.b);
    const own = { uFlood2: this.flood, uGarage: { value: G }, uLightYaw: { value: this.lightYaw }, uCompound: { value: COMPOUND_COLOR.map((c) => new THREE.Color(c)) }, uPatch: { value: patchTexture() } };
    const material = (vertexShader: string, fragmentShader: string, options: THREE.ShaderMaterialParameters = {}) => { const m = new THREE.ShaderMaterial({ vertexShader, fragmentShader, fog: true, ...options, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...shared, ...own } }); this.materials.push(m); return m; };
    const defines = { DETAIL: 1, OVERALLS: 1, PATCH_ROWS: `${PATCH_ROWS}.` }; const body = material(CREW_VERT, MESH_FRAG, { defines }), fine = material(CREW_VERT, MESH_FRAG, { defines: { ...defines, CLOSE: 1 } });
    const people = (name: string, lod: Lod, parts: string[], m: THREE.Material, n: number) => new List(name, assets.geometry('male', lod, parts), m, PEOPLE, n);
    this.close = [people('crew-close', 'close', CREW_PARTS, fine, LIMITS.close), people('staff-close', 'close', STAFF_PARTS, fine, LIMITS.close)]; this.near = [people('crew-near', 'near', CREW_PARTS, body, LIMITS.near), people('staff-near', 'near', STAFF_PARTS, body, LIMITS.near)];
    this.mid = [people('crew-mid', 'mid', ['helmet', 'hairShort', 'cap'], body, 300), people('staff-mid', 'mid', STAFF_PARTS, body, 300)];
    const rubber = material(WHEEL_VERT, WHEEL_FRAG, { side: THREE.DoubleSide }); this.wheels = new List('wheels', wheelGeometry(), rubber, ['iAt', 'iKind'], 96); this.wheelsFar = new List('wheels-far', wheelGeometry(12), rubber, ['iAt', 'iKind'], 180); this.tools = new List('tools', toolGeometry(), material(TOOL_VERT, TOOL_FRAG), ['iAt', 'iPose', 'iKind'], 100);
    const things = material(GEAR_VERT, GEAR_FRAG, { side: THREE.DoubleSide }); this.gear = new List('gear', gearGeometry(false), things, ['iAt', 'iPose', 'iKind'], 160); this.chairs = new List('chairs', gearGeometry(true), things, ['iAt', 'iPose', 'iKind'], 180);
    const quad = new THREE.InstancedBufferGeometry(); quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); quad.setIndex([0, 2, 1, 0, 3, 2]);
    this.shade = new List('shade', quad, material(SHADE_VERT, SHADE_FRAG, { fog: false, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }), ['iAt', 'iKind'], 480);
    this.all = [...this.close, ...this.near, ...this.mid, this.wheels, this.wheelsFar, this.tools, this.gear, this.chairs, this.shade]; for (const l of this.all) this.group.add(l.mesh);
    for (const c of this.crews) for (const a of c.actors) this.looks.set(a, this.dressed(assets, c, a));
  }

  private dressed(assets: CrowdAssets, crew: Crew, a: Actor): Dressed {
    const kit = KITS[crew.team], r = (k: number) => hash(a.seed * 7.7 + k * 3.3); const jack = kit.jack && /jack/i.test(a.role) ? kit.jack : null, engineer = a.role === 'engineer', control = a.role === 'control';
    const suit = hex(jack?.suit ?? kit.suit), helmet = hex(jack?.helmet ?? kit.helmets[Math.floor(r(1) * kit.helmets.length)]); const bit = (...p: string[]) => p.reduce((s, k) => s | (1 << assets.part[k]), 1);
    const skin = [0, 1, 1, 2, 2, 3, 3, 4, 5, 6][Math.floor(r(3) * 10)], style = kit.design | (Math.floor(r(2) * 8) << 3) | (skin << 6) | (Math.floor(r(4) * 4) << 19);
    const make = (parts: number, gloves: boolean, hat: number): Look => ({ cloth: [suit, hex(kit.trim), jack ? suit : hex(kit.legs ?? kit.suit), hat], look: [style, parts, gloves ? (a.role === 'gun' ? 0xc4e800 : 0x17181b) : -1, (kit.mark ?? 0) + 4 * TEAMS.indexOf(crew.team) + 128], height: .97 + r(5) * .075 });
    const radio = control || r(6) < .4 ? ['radio'] : []; const busy = engineer ? make(bit('hairShort', 'cap', 'headset', 'radio'), false, hex(kit.suit)) : make(bit('helmet', ...radio), true, helmet);
    // Between stops some take the helmet off.
    const bare = r(7), rest = engineer || bare > .42 ? busy : make(bit(...radio, ...(bare < .14 ? ['cap', 'hairShort'] : bare < .30 ? ['hairShort', 'headset'] : ['hairShort'])), bare < .2, hex(kit.suit)); return { busy, idle: rest };
  }

  /** Puts a person into the list for their distance; returns the distance as seen through a 50 degree lens, or -1 when out of view. */
  private person(p: { x: number; y: number; z: number; yaw: number; rowA: number; rowB: number; blend: number }, l: Look, light: number, back: number, lightYaw: number, turn: number, staff: 0 | 1): number {
    const { sphere, eye } = this; sphere.center.set(p.x, p.y + 1, p.z); sphere.radius = 1.6; if (!this.frustum.intersectsSphere(sphere)) return -1;
    const d = Math.hypot(p.x - eye.x, p.y + 1 - eye.y, p.z - eye.z) * this.zoom;
    if (d < LIMITS.nearRadius && this.waiting.length < HOLD) { // the closest ones get the best bodies: decided at the end of the frame
      const h = this.hold, k = this.waiting.length, o = k * WIDTH; h[o] = p.x; h[o + 1] = p.y; h[o + 2] = p.z; h[o + 3] = p.yaw; h[o + 4] = p.rowA; h[o + 5] = p.rowB; h[o + 6] = p.blend; h[o + 7] = l.height; for (let i = 0; i < 4; i++) { h[o + 8 + i] = l.cloth[i]; h[o + 12 + i] = l.look[i]; } h[o + 16] = light; h[o + 17] = back; h[o + 18] = lightYaw; h[o + 19] = turn; h[o + 20] = d; h[o + 21] = staff; this.waiting.push(k);
    } else this.mid[staff].set(0, p.x, p.y, p.z, p.yaw).set(1, p.rowA, p.rowB, p.blend, l.height).set(2, ...l.cloth).set(3, ...l.look).set(4, light, back, lightYaw, turn).next();
    if (d < LIMITS.shadeRadius) this.shade.set(0, p.x + Math.sin(p.yaw) * .06, p.y, p.z + Math.cos(p.yaw) * .06, p.yaw).set(1, .40, .52, .62, 0).next(); return d;
  }

  private deal() {
    const h = this.hold; this.waiting.sort((a, b) => h[a * WIDTH + 20] - h[b * WIDTH + 20]);
    this.waiting.forEach((k, i) => { const o = k * WIDTH, who = h[o + 21]; const list = i < LIMITS.close && h[o + 20] < LIMITS.closeRadius ? this.close[who] : i < LIMITS.near ? this.near[who] : this.mid[who]; for (let q = 0; q < 5; q++) list.set(q, h[o + q * 4], h[o + q * 4 + 1], h[o + q * 4 + 2], h[o + q * 4 + 3]); list.next(); });
  }

  update(t: number, camera: THREE.PerspectiveCamera) {
    const t0 = performance.now(), { frustum, sphere, wheels, tools, gear, shade, clips, order, w, eye, cars, look } = this; for (const l of this.all) l.n = 0; this.waiting.length = 0; this.flood.value = pitLight.flood;
    this.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); frustum.setFromProjectionMatrix(this.m, camera.coordinateSystem, camera.reversedDepth);
    const e = camera.matrixWorld.elements, zoom = (this.zoom = Math.tan((camera.fov * Math.PI) / 360) / camera.zoom / .4663); eye.set(e[12], e[13], e[14]); let seen = 0;
    const range = (x: number, y: number, z: number, r: number) => { sphere.center.set(x, y, z); sphere.radius = r; return frustum.intersectsSphere(sphere) ? Math.max(0, Math.hypot(x - eye.x, y - eye.y, z - eye.z) - r) * zoom : Infinity; };
    for (const o of order) { const b = o.crew.box; o.d = range(b.x, b.y + 1, b.z, 13); if (o.d < LIMITS.farRadius) seen++; }
    if (seen) order.sort((a, b) => a.d - b.d); // nearest first: they get the detailed bodies
    for (let k = 0; k < seen; k++) {
      const { crew } = order[k], b = crew.box, near = order[k].d; const busy = crew.busy.some((s) => t > s[0] && t < s[1]), s = Math.sin(b.yaw), c = Math.cos(b.yaw), helmets = busy || crew.busy.some((q) => t > q[0] - 25 && t < q[1] + 20);
      for (const a of crew.actors) {
        const p = poseActor(a, t, clips, a.pose), g = this.looks.get(a)!, l = (p.x - b.x) * c - (p.z - b.z) * s, inside = ramp((l - 6) / 1.8);
        const d = this.person(p, helmets ? g.busy : g.idle, 1 - .52 * inside, this.garage, this.lightYaw, near < 60 ? watch(cars, p.x, p.z, p.yaw, busy ? 34 : 22, look).turn * .8 * look.near + p.gaze * (1 - look.near) : 0, 0);
        const jack = a.role === 'jackFront' || a.role === 'jackRear' || a.role === 'spareJack'; if (busy && d >= 0 && d < LIMITS.toolRadius && (jack || a.role === 'gun')) tools.set(0, p.x, p.y, p.z, p.yaw).set(1, p.rowA, p.rowB, p.blend, g.busy.height).set(2, jack ? 1 : 0, this.lift(crew, a, t), 0, 0).next();
        if (a.chair && near < LIMITS.chairRadius) this.chairs.set(0, a.chair.x, a.chair.y, a.chair.z, a.chair.yaw).set(1, -1, -1, 0, 1).set(2, 0, 0, hex(KITS[crew.team].suit), .5).next();
      }
      if (busy && near < LIMITS.wheelRadius) for (const x of crew.wheels) if (poseWheel(x, t, w, this.w2)) {
        const r = x.rear ? HUB.r[2] : HUB.r[0]; (near < 26 ? wheels : this.wheelsFar).set(0, w.x, w.y, w.z, w.yaw).set(1, w.tilt, r, x.rear ? .375 : .28, COMPOUNDS.indexOf(x.compound)).next();
        const up = w.y - crew.box.y; if (up < .7) shade.set(0, w.x, crew.box.y, w.z, w.yaw).set(1, .46, .22 + .24 * w.tilt, .6 * (1 - up / .75), 0).next();
      }
      // Release light above the nose: red while the car is worked on, green to go.
      const stop = crew.stops.find((q) => t > q.from - 1.5 && t < q.to + 1.6), go = !!stop && t > stop.to - .16; const q = place(crew.box, 3.75, 1.05, Math.PI); if (near < 160) tools.set(0, q.x, q.y + 2.3, q.z, q.yaw).set(1, -1, -1, 0, 1).set(2, 2, 0, stop && !go ? 1 : 0, go ? 1 : 0).next();
    }
    this.workers(t, range); this.deal();
    const st = this.stats; st.crews = seen; st.close = this.close[0].n + this.close[1].n; st.near = this.near[0].n + this.near[1].n; st.mid = this.mid[0].n + this.mid[1].n; st.wheels = wheels.n + this.wheelsFar.n; st.tools = tools.n; st.gear = gear.n + this.chairs.n; st.draws = st.tris = 0; for (const l of this.all) { l.commit(); if (l.n) { st.draws++; st.tris += l.n * l.tris; } } st.cpuMs = performance.now() - t0;
  }

  /** Marshals, photographers, camera operators, engineers on the pit wall and the others. */
  private workers(t: number, range: (x: number, y: number, z: number, r: number) => number) {
    const { posts, clips, cars, look, pose: o, flag, gear } = this; let n = 0; for (const p of posts) { const g = p.group; p.d = range(g.x, g.y, g.z, g.radius); if (p.d < LIMITS.staffRadius) n++; }
    if (!n) return; posts.sort((a, b) => a.d - b.d); this.flags.update(t);
    for (let k = 0; k < n; k++) for (const a of posts[k].group.people) {
      o.x = a.x; o.y = a.y; o.z = a.z; o.yaw = a.yaw; watch(cars, a.x, a.z, a.yaw, a.gear === 'none' ? 45 : 75, look); let turn = Math.max(-1.25, Math.min(1.25, look.turn)) * a.alert * ramp(look.near * 3);
      if (a.gear === 'tripod') { const to = Math.max(-1.3, Math.min(1.3, look.turn)), fx = Math.sin(a.yaw), fz = Math.cos(a.yaw); o.yaw = a.yaw + to; o.x = a.x + (fx - Math.sin(o.yaw)) * .62; o.z = a.z + (fz - Math.cos(o.yaw)) * .62; o.rowA = o.rowB = loop(clips, 'tripod', t, a.phase); o.blend = turn = 0; }
      else if (a.shoot) { const up = a.gear === 'shoulder' ? 1 : ramp((look.near - .22) / .25); o.yaw = a.yaw + Math.max(-1.2, Math.min(1.2, look.turn)) * up; o.rowA = loop(clips, a.rest, t, a.phase); o.rowB = loop(clips, a.shoot, t, a.phase); o.blend = up; turn *= 1 - up; }
      else if (a.flags && (this.flags.at(a.s, t, a.starter, flag), !a.starter || flag.up > 0)) { o.rowA = loop(clips, 'flagRest', t, a.phase); o.rowB = loop(clips, 'flagWave', t, a.phase); o.blend = flag.up; }
      else idle(clips, a.habit, a.seed, a.phase, t, -1e9, 1e9, o);
      const d = this.person(o, a.look, a.light, a.back, a.yaw, turn, 1); if (d < 0 || d > LIMITS.gearRadius) continue;
      if (a.gear === 'tripod') gear.set(0, a.x + Math.sin(a.yaw) * .62, a.y, a.z + Math.cos(a.yaw) * .62, o.yaw).set(1, -1, -1, 0, 1).set(2, 1, 0, 0, a.light).next();
      else if (a.gear === 'shoulder') gear.set(0, o.x, o.y, o.z, o.yaw).set(1, o.rowA, o.rowB, o.blend, a.look.height).set(2, 2, 0, 0, a.light).next();
      else if (a.gear === 'flag' && a.flags && (!a.starter || flag.up > 0)) { const c = clips.flagWave, u = (o.rowB - c.start) / c.frames; gear.set(0, o.x, o.y, o.z, o.yaw).set(1, o.rowA, o.rowB, o.blend, a.look.height).set(2, 3, flag.up > .4 ? u : -1, FLAG_COLOUR[flag.kind], a.light * 1.3).next(); }
    }
  }

  private lift(crew: Crew, a: Actor, t: number) { if (a.role === 'spareJack') return 0; for (const s of crew.stops) if (t > s.from && t < s.to) return Math.min(1, Math.max(0, (t - s.up[0]) / .26)) * (1 - Math.min(1, Math.max(0, (t - s.down[0]) / .2))); return 0; }
  dispose() { for (const l of this.all) l.mesh.geometry.dispose(); for (const m of this.materials) m.dispose(); this.group.removeFromParent(); }
}
export type { Staff };
