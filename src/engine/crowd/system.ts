/** Draws the crowd: picks a detail level per person, keeps the instance lists short and feeds the shaders. No React here. */
import * as THREE from 'three';
import type { Telemetry } from '../../data';
import type { RaceMeta, TrackData } from '../../types';
import type { CrowdAssets } from './assets';
import { bakeImpostors, type Impostors } from './impostor';
import { Mood } from './mood';
import { MESH_VARIANTS, type People } from './people';
import { FAR_FRAG, FAR_VERT, FLAG_FRAG, FLAG_VERT, MESH_FRAG, MESH_VERT, SPARK_FRAG, SPARK_VERT } from './shaders';

/** Light on the crowd in the engine's scene units. */
export const crowdLight = {
  level: 1, sky: new THREE.Color(.098, .096, .106), ground: new THREE.Color(.046, .041, .039), flood: new THREE.Color(.62, .64, .68), neon: .34,
};
export interface CrowdLimits { close: number; closeRadius: number; near: number; nearRadius: number; mid: number; midRadius: number; flags: number; flagRadius: number; sparks: number }
const LIMITS: CrowdLimits = { close: 18, closeRadius: 6.5, near: 90, nearRadius: 15, mid: 950, midRadius: 58, flags: 700, flagRadius: 330, sparks: 3000 };

const COMMON_PARTS = ['hood', 'phone', 'cup'];
const RARE = ['foam', 'camera', 'backpack', 'helmet', 'headset'];
const HAIR = { male: ['hairShort', 'hairCurly', 'cap', 'beanie'], female: ['hairLong', 'hairTail', 'cap', 'beanie'] };
const MID_PARTS: Record<(typeof MESH_VARIANTS)[number], string[]> = {
  maleShort: ['hairShort'], maleCurly: ['hairCurly'], maleCap: ['hairShort', 'cap'], maleBeanie: ['hairShort', 'beanie'], maleSpecial: [...HAIR.male, ...RARE],
  femaleLong: ['hairLong'], femaleTail: ['hairTail'], femaleCap: ['hairLong', 'cap'], femaleBeanie: ['hairLong', 'beanie'], femaleSpecial: [...HAIR.female, ...RARE],
};
const BINS = 72;

/** One draw call with a list of person ids. */
class Batch {
  readonly ids: THREE.InstancedBufferAttribute; readonly mesh: THREE.Mesh<THREE.InstancedBufferGeometry>; readonly tris: number; n = 0;
  constructor(name: string, geometry: THREE.InstancedBufferGeometry, material: THREE.Material, capacity: number) {
    this.ids = new THREE.InstancedBufferAttribute(new Float32Array(Math.max(1, capacity)), 1); this.ids.setUsage(THREE.DynamicDrawUsage);
    geometry.setAttribute('aId', this.ids); geometry.instanceCount = 0; this.tris = (geometry.index?.count ?? 0) / 3;
    this.mesh = new THREE.Mesh(geometry, material); this.mesh.name = `crowd-${name}`; this.mesh.frustumCulled = false; this.mesh.matrixAutoUpdate = false; this.mesh.visible = false;
  }
  push(id: number) { if (this.n < this.ids.array.length) this.ids.array[this.n++] = id; }
  commit() {
    this.mesh.geometry.instanceCount = this.n; this.mesh.visible = this.n > 0; if (!this.n) return;
    this.ids.clearUpdateRanges(); this.ids.addUpdateRange(0, this.n); this.ids.needsUpdate = true;
  }
}

export interface CrowdStats { people: number; blocks: number; near: number; mid: number; far: number; flags: number; draws: number; tris: number; cpuMs: number }

export class CrowdSystem {
  readonly group = new THREE.Group();
  readonly stats: CrowdStats;
  readonly limits = { ...LIMITS };
  /** Bodies left for the stands when many people are drawn in the pit lane, in steps: the others are pictures a few metres sooner. */
  share = 0; private shareNow = 0;
  private readonly close: Batch[]; private readonly near: Batch[]; private readonly mid: Batch[]; private readonly far: Batch; private readonly flags: Batch; private readonly sparks: Batch; private readonly all: Batch[];
  readonly shared: Record<string, THREE.IUniform>; readonly mood: Mood; private readonly blockTex: THREE.DataTexture; private readonly peopleTex: THREE.DataTexture; private readonly pictures: Impostors;
  private readonly identity: Float32Array; private readonly frustum = new THREE.Frustum(); private readonly sphere = new THREE.Sphere(); private readonly m = new THREE.Matrix4(); private readonly seen = new Float64Array(32).fill(NaN); private lastT = NaN;
  private readonly cand: Int32Array; private readonly candM: Float32Array; private readonly bins = new Uint32Array(BINS + 1); private readonly materials: THREE.Material[] = [];

  constructor(gl: THREE.WebGLRenderer, assets: CrowdAssets, private readonly people: People, race: RaceMeta | null, track: TrackData | null) {
    this.group.name = 'crowd'; const { head } = assets; const blocks = people.blocks; const width = Math.max(1, blocks.length);
    this.mood = new Mood(blocks, race, track, width);
    const float = (data: Float32Array, w: number, h: number) => { const t = new THREE.DataTexture(data as Float32Array<ArrayBuffer>, w, h, THREE.RGBAFormat, THREE.FloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; };
    this.peopleTex = float(people.data, 1024, people.data.length / 4096); this.blockTex = float(this.mood.data, width, 3);
    const v3 = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]); const female = head.rows.female - head.rows.male;
    const clips = head.clips.map((c) => new THREE.Vector4(c.start, c.frames, c.seconds, c.track)); while (clips.length < 24) clips.push(clips[0]);
    this.shared = {
      uPeople: { value: this.peopleTex }, uAnim: { value: assets.anim }, uBlocks: { value: this.blockTex }, uTime: { value: 0 }, uAnimRows: { value: head.animRows }, uFemaleRow: { value: female },
      uRest: { value: [...head.rest.male, ...head.rest.female].map(v3) }, uClip: { value: clips }, uHead: { value: [v3(head.headCentre.male), v3(head.headCentre.female)] },
      uDetail: { value: assets.detail }, uFaces: { value: assets.faces }, uFlags: { value: assets.flags }, uSky: { value: crowdLight.sky }, uGround: { value: crowdLight.ground }, uFlood: { value: crowdLight.flood }, uNeon: { value: crowdLight.neon }, uLevel: { value: crowdLight.level }, uPpm: { value: 1000 },
    };
    this.pictures = bakeImpostors(gl, assets, this.shared);

    const material = (vertexShader: string, fragmentShader: string, extra: Record<string, THREE.IUniform> = {}, options: THREE.ShaderMaterialParameters = {}) => {
      const m = new THREE.ShaderMaterial({ vertexShader, fragmentShader, fog: true, ...options, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...this.shared, ...extra } }); this.materials.push(m); return m;
    };
    const body = material(MESH_VERT, MESH_FRAG, {}, { defines: { DETAIL: 1 } });
    const fine = material(MESH_VERT, MESH_FRAG, {}, { defines: { DETAIL: 1, CLOSE: 1 } }); this.close = (['male', 'female'] as const).map((sex) => new Batch(`close-${sex}`, assets.geometry(sex, 'close', [...HAIR[sex], ...COMMON_PARTS, 'foam', 'backpack']), fine, 60));
    this.near = (['male', 'female'] as const).flatMap((sex) => [new Batch(`near-${sex}`, assets.geometry(sex, 'near', [...HAIR[sex], ...COMMON_PARTS]), body, 400), new Batch(`near-${sex}-staff`, assets.geometry(sex, 'near', [...HAIR[sex], ...COMMON_PARTS, ...RARE]), body, 400)]);
    this.mid = MESH_VARIANTS.map((v) => new Batch(`mid-${v}`, assets.geometry(v.startsWith('female') ? 'female' : 'male', 'mid', [...MID_PARTS[v], ...COMMON_PARTS]), body, 2500));

    const quad = (r: number) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-r, -r, 0, r, -r, 0, r, r, 0, -r, r, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
    const p = this.pictures;
    this.far = new Batch('far', quad(.5), material(FAR_VERT, FAR_FRAG, { uMask: { value: p.target.textures[0] }, uShape: { value: p.target.textures[1] }, uGrid: { value: p.grid }, uPoses: { value: p.poses }, uPose: { value: p.table } }), people.count);
    this.flags = new Batch('flags', flagGeometry(), material(FLAG_VERT, FLAG_FRAG, {}, { side: THREE.DoubleSide }), this.limits.flags);
    const viewport = new THREE.Vector2(1600, 900), v4 = new THREE.Vector4();
    // Additive, but leaves alpha alone: the engine keeps its motion-blur mask there.
    const spark = material(SPARK_VERT, SPARK_FRAG, { uViewport: { value: viewport } }, { fog: false, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
    this.sparks = new Batch('lights', quad(1), spark, this.limits.sparks); this.sparks.mesh.onBeforeRender = (r) => { r.getCurrentViewport(v4); viewport.set(v4.z, v4.w); };
    this.all = [...this.close, ...this.near, ...this.mid, this.far, this.flags, this.sparks]; for (const b of this.all) this.group.add(b.mesh);

    this.identity = Float32Array.from({ length: people.count }, (_, i) => i); this.cand = new Int32Array(people.count); this.candM = new Float32Array(people.count);
    this.stats = { people: people.count, blocks: blocks.length, near: 0, mid: 0, far: 0, flags: 0, draws: 0, tris: 0, cpuMs: 0 }; this.group.userData.stats = this.stats;
  }

  update(t: number, camera: THREE.PerspectiveCamera, telemetry: Telemetry | null, race: RaceMeta | null) {
    const t0 = performance.now(); const u = this.shared;
    if (t !== this.lastT) { this.lastT = t; u.uTime.value = t; this.mood.update(t, telemetry, race); this.blockTex.needsUpdate = true; }
    u.uLevel.value = crowdLight.level; u.uNeon.value = crowdLight.neon;
    u.uPpm.value = camera.projectionMatrix.elements[5] * 540; camera.updateMatrixWorld(); if (this.moved(camera)) this.sort(camera);
    this.stats.cpuMs = performance.now() - t0;
  }

  private moved(camera: THREE.PerspectiveCamera) {
    let changed = this.shareNow !== this.share; this.shareNow = this.share; const a = camera.matrixWorld.elements, b = camera.projectionMatrix.elements, s = this.seen;
    for (let i = 0; i < 16; i++) if (s[i] !== a[i] || s[i + 16] !== b[i]) { changed = true; s[i] = a[i]; s[i + 16] = b[i]; }
    return changed;
  }

  private sort(camera: THREE.PerspectiveCamera) {
    const { people, limits, frustum, sphere, bins, cand, candM, far } = this; for (const b of this.all) b.n = 0;
    this.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); frustum.setFromProjectionMatrix(this.m, camera.coordinateSystem, camera.reversedDepth);
    const e = camera.matrixWorld.elements, cx = e[12], cy = e[13], cz = e[14];
    // Distances are measured as seen through a 50 degree lens, so a long TV lens brings back the detail.
    const zoom = Math.tan((camera.fov * Math.PI) / 360) / camera.zoom / .4663; let n = 0; bins.fill(0);
    for (const b of people.blocks) {
      sphere.center.set(b.x, b.y, b.z); sphere.radius = b.radius + 2; if (!frustum.intersectsSphere(sphere)) continue;
      const d = Math.hypot(b.x - cx, b.y - cy, b.z - cz) - b.radius, end = b.start + b.count;
      if (d * zoom * .88 > limits.midRadius) { (far.ids.array as Float32Array).set(this.identity.subarray(b.start, end), far.n); far.n += b.count; }
      else {
        sphere.radius = 1.7;
        for (let i = b.start; i < end; i++) {
          const dx = people.x[i] - cx, dy = people.y[i] + 1.1 - cy, dz = people.z[i] - cz; const m = Math.sqrt(dx * dx + dy * dy + dz * dz) * zoom * people.jitter[i];
          if (m > limits.midRadius) { far.push(i); continue; }
          sphere.center.set(people.x[i], people.y[i] + 1.1, people.z[i]); if (!frustum.intersectsSphere(sphere)) continue;
          cand[n] = i; candM[n++] = m; bins[Math.min(BINS, m | 0)]++;
        }
      }
      const flagsHere = d * zoom < limits.flagRadius;
      for (let i = b.start; i < end; i++) { const x = people.extra[i]; if (x) { if (x & 2 && flagsHere) this.flags.push(i); if (x & 1) this.sparks.push(i); } }
    }
    // Shrink the detailed rings when it is crowded, so the budget holds in the middle of a stand.
    const ring = (cap: number, max: number) => { let sum = 0, r = 0; while (r < max && r < BINS) { sum += bins[r]; if (sum > cap) return r + Math.max(0, 1 - (sum - cap) / bins[r]); r++; } return max; };
    const rClose = ring(limits.close, limits.closeRadius), fine = Math.max(60, limits.near - this.share * .08), rNear = ring(fine, limits.nearRadius), rMid = ring(fine + Math.max(420, limits.mid - this.share), limits.midRadius);
    for (let k = 0; k < n; k++) {
      const i = cand[k], m = candM[k], v = people.variant[i];
      if (m < rClose) this.close[v >= 5 ? 1 : 0].push(i); else if (m < rNear) this.near[(v >= 5 ? 2 : 0) + (v === 4 || v === 9 ? 1 : 0)].push(i); else if (m < rMid) this.mid[v].push(i); else far.push(i);
    }
    const s = this.stats; s.draws = 0; s.tris = 0; s.near = s.mid = 0;
    for (const b of this.all) { b.commit(); if (b.n) { s.draws++; s.tris += b.tris * b.n; } }
    for (const b of [...this.close, ...this.near]) s.near += b.n; for (const b of this.mid) s.mid += b.n; s.far = far.n; s.flags = this.flags.n;
  }

  /** Average excitement of the blocks near a point, for tests and for the interface. */
  levelNear(x: number, z: number, radius = 120) { let a = 0, n = 0; this.people.blocks.forEach((b, i) => { if ((b.x - x) ** 2 + (b.z - z) ** 2 < radius * radius) { a += this.mood.data[i * 4]; n++; } }); return n ? a / n : 0; }

  dispose() { for (const b of this.all) b.mesh.geometry.dispose(); for (const m of this.materials) m.dispose(); this.pictures.target.dispose(); this.peopleTex.dispose(); this.blockTex.dispose(); this.group.removeFromParent(); }
}

function flagGeometry() {
  const g = new THREE.InstancedBufferGeometry(); const pos: number[] = [], pole: number[] = [], index: number[] = []; const nx = 7, ny = 2;
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { pos.push(i / nx, j / ny, 0); pole.push(0); }
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i; index.push(a, a + 1, a + nx + 2, a, a + nx + 2, a + nx + 1); }
  for (let k = 0; k < 3; k++) { const q = pos.length / 3, a = (k / 3) * Math.PI * 2, b = ((k + 1) / 3) * Math.PI * 2, r = .011; pos.push(Math.cos(a) * r, 0, Math.sin(a) * r, Math.cos(b) * r, 0, Math.sin(b) * r, Math.cos(b) * r, 1, Math.sin(b) * r, Math.cos(a) * r, 1, Math.sin(a) * r); pole.push(1, 1, 1, 1); index.push(q, q + 1, q + 2, q, q + 2, q + 3); }
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('aPole', new THREE.BufferAttribute(new Float32Array(pole), 1)); g.setIndex(index); return g;
}
