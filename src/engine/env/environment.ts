import * as THREE from 'three';
import type { EnvManifest } from '../../types';
import { getJson, loadModel } from '../cars/assets';
import { trackPoint, type TrackMath } from '../core/track';
import { patchMaterial, patchUnlit, shared } from '../render/shading';
import { LAYER } from './floodlights';
import { addRoadAttribute, type RacingLine } from './road';
import { SphereShow } from './sphere';
import { Fountains } from './fountains';

interface Chunk { file: string; base: string; priority: 0 | 1 | 2; viewDistance: number; group: THREE.Group | null; sphere: THREE.Sphere; receive: boolean }

/** Streams the modelled circuit and city, and brings their special materials to life. */
export class Environment {
  readonly group = new THREE.Group();
  readonly has = { circuit: false, city: false, paddock: false };
  private chunks: Chunk[] = [];
  private seen = new Set<THREE.Material>();
  private startLights: THREE.MeshStandardMaterial[] = [];
  private wheel: { node: THREE.Object3D; axis: THREE.Vector3; base: THREE.Quaternion } | null = null;
  fountains: Fountains | null = null;
  show: SphereShow | null = null;
  readonly time = { value: 0 };
  readonly leader = { color: { value: new THREE.Color(0xff8000) } };

  constructor(private track: TrackMath, private line: RacingLine, private near: THREE.Texture, private far: THREE.Texture, private anisotropy: number, private compile: (o: THREE.Object3D) => Promise<unknown>) { this.group.name = 'environment'; }

  async init(report: (f: number) => void) {
    const names = ['circuit', 'city', 'paddock'] as const;
    await Promise.all(names.map(async (name) => {
      const manifest = await getJson<EnvManifest>(`/models/env/${name}.json`);
      if (!manifest?.chunks?.length) return;
      this.has[name] = true;
      for (const c of manifest.chunks) this.chunks.push({ file: c.file, base: name, priority: c.priority, viewDistance: c.viewDistance ?? Infinity, group: null, sphere: new THREE.Sphere(), receive: c.receiveShadow ?? /road|asphalt|track|circuit/i.test(c.file) });
    }));
    const first = this.chunks.filter((c) => c.priority === 0); let done = 0;
    await this.pool(first, 4, () => report(++done / first.length));
    report(1);
  }
  async stream() { for (const p of [1, 2]) await this.pool(this.chunks.filter((c) => c.priority === p), 2, () => {}); }
  private async pool(list: Chunk[], width: number, step: () => void) {
    const queue = [...list];
    await Promise.all(Array.from({ length: width }, async () => { for (let c = queue.shift(); c; c = queue.shift()) { await this.loadChunk(c); step(); } }));
  }

  private async loadChunk(c: Chunk) {
    const url = c.file.startsWith('/') ? c.file : c.file.startsWith('models/') ? `/${c.file}` : `/models/env/${c.file}`;
    const g = await loadModel(url);
    if (!g) return;
    g.updateMatrixWorld(true);
    const box = new THREE.Box3();
    g.traverse((o) => {
      const mesh = o as THREE.Mesh;
      if (o.name === 'highroller_wheel') this.wheel = { node: o, axis: axisOf(o), base: o.quaternion.clone() };
      if (o.name === 'fountain_center') { const w = o.getWorldPosition(new THREE.Vector3()); this.fountains = new Fountains(w, Number(o.userData.length ?? 300), Number(o.userData.yaw ?? 0)); }
      if (!mesh.isMesh) return;
      mesh.receiveShadow = c.receive; mesh.castShadow = false;
      if (tvOnly(mesh)) this.beside.push(mesh);
      const list = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      // Lamp faces reflect through the exact formula in the paint shader; in the probe as well they would light everything twice.
      // The engine draws every lamp face itself (floodlights.ts), steady at any distance, so modelled ones are switched off.
      if (/^M_Floodlight/.test(list[0].name)) { mesh.visible = false; return; }
      // Reflections in paint and mirrors are small and quick: only things big enough to be recognised there are drawn.
      const size = sizeOf(mesh), tiny = nearDetail(mesh) || tvOnly(mesh);
      if (!tiny && (size > 7 || (mesh as THREE.InstancedMesh).isInstancedMesh || /^M_(Asphalt|Paint|Led|Neon|Concrete)/.test(list[0].name))) mesh.layers.enable(LAYER.REFLECT);
      if (!tiny && (size > 3 || (mesh as THREE.InstancedMesh).isInstancedMesh)) mesh.layers.enable(LAYER.MIRROR);
      for (const m of list) if (/^M_Asphalt/.test(m.name)) { addRoadAttribute(mesh.geometry, mesh.matrixWorld, this.track, this.line); mesh.receiveShadow = true; }
      for (const m of list) this.prepare(m as THREE.MeshStandardMaterial, mesh);
      box.expandByObject(mesh);
    });
    box.getBoundingSphere(c.sphere);
    g.traverse((o) => { o.matrixAutoUpdate = false; });
    if (this.wheel) this.wheel.node.matrixAutoUpdate = true;
    if (this.fountains && !this.fountains.mesh.parent) this.group.add(this.fountains.mesh);
    try { await this.compile(g); } catch { /* compiled on first use instead */ }
    c.group = g; this.group.add(g);
  }

  prepare(m: THREE.MeshStandardMaterial, mesh: THREE.Mesh) {
    if (this.seen.has(m)) return;
    this.seen.add(m);
    // Green lamps on the pit wall at the start (paddock agent, race video 40 to 51 s): lit until about three seconds after the lights go out.
    if (/^M_StartGreen/.test(m.name)) this.startGreen.push({ m: m as unknown as THREE.MeshBasicMaterial, base: m.color.clone() });
    if ((m as unknown as THREE.MeshBasicMaterial).isMeshBasicMaterial) { if (m.map) m.map.anisotropy = this.anisotropy; patchUnlit(m as unknown as THREE.MeshBasicMaterial); return; }
    if (!m.isMeshStandardMaterial) return;
    for (const t of [m.map, m.normalMap, m.emissiveMap, m.roughnessMap]) if (t) t.anisotropy = this.anisotropy;
    const n = m.name;
    if (/^startlight/i.test(mesh.name) || /^M_StartLight/.test(n)) this.startLights.push(m);
    if (/^M_Asphalt/.test(n)) {
      m.envMap = this.near; m.envMapIntensity = 0.85; m.map = null; m.normalMap = null; m.roughnessMap = null;
      patchMaterial(m, { road: n.includes('Pit') ? 'pit' : n.includes('Runoff') ? 'runoff' : 'track' }); return;
    }
    if (n === 'M_SphereScreen') { if (!mesh.geometry.boundingSphere) mesh.geometry.computeBoundingSphere(); const corners = this.track.data.corners as { n?: number; number?: number; s: number }[], t8 = this.track.at(corners.find((c) => (c.n ?? c.number) === 8)?.s ?? 2104, trackPoint()); this.show ??= new SphereShow(this.leader.color, t8); this.show.dress(m, mesh.geometry.boundingSphere!.center.clone().applyMatrix4(mesh.matrixWorld), 78.5, this.group); return; }
    if (/^M_Water/.test(n)) { m.roughness = 0.08; m.metalness = 0; m.envMap = this.far; m.envMapIntensity = 1.4; }
    else if (/Paint|Kerb|Concrete|Barrier|Fence|Led|Truss/i.test(n)) { m.envMap = this.near; m.envMapIntensity = 0.9; }
    else { m.envMap = this.far; m.envMapIntensity = 1; }
    if (/^M_Paint/.test(n)) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
    const flicker = /^M_Neon_Flicker/.test(n), chase = /^M_Neon_Chase/.test(n);
    patchMaterial(m, flicker || chase ? {
      key: flicker ? 'flicker' : 'chase', uniforms: { uNow: this.time }, emissivePars: 'uniform float uNow;',
      emissive: flicker ? 'totalEmissiveRadiance *= 0.86 + 0.14 * step(0.12, fract(sin(floor(uNow * 11.0) + floor(vWp.x * 0.1)) * 4375.5));'
        : 'totalEmissiveRadiance *= 0.45 + 0.9 * smoothstep(0.35, 0.65, fract((vWp.x + vWp.z + vWp.y) * 0.5 - uNow * 1.6));',
    } : { board: /^M_BarrierBoard/.test(n), fence: n === 'M_Fence', wires: Number(m.userData.wires ?? 0), lamp: Number(m.userData.lamp ?? 0), glow: n === 'M_Truss' ? 0.07 : /^M_(Deck|BlackBox|FenceCloth|Ballast)$/.test(n) ? 1.3 : 0 });
  }

  /** Boards that stand only in the television pictures of the race (`tv_...`), not in the pole lap: hidden from cameras on the cars. */
  private beside: THREE.Mesh[] = [];
  onboard(on: boolean) { for (const m of this.beside) m.visible = !on; }
  private startGreen: { m: THREE.MeshBasicMaterial; base: THREE.Color }[] = [];
  update(t: number, camera: THREE.PerspectiveCamera) {
    for (const g of this.startGreen) g.m.color.copy(g.base).multiplyScalar(t < 4 ? 30 : 1);
    this.time.value = t; shared.uTime.value = t;
    const zoom = 1 / Math.max(0.12, Math.tan((camera.fov * Math.PI) / 360) / 0.55);
    for (const c of this.chunks) if (c.group) c.group.visible = c.viewDistance === Infinity || camera.position.distanceTo(c.sphere.center) - c.sphere.radius < c.viewDistance * zoom;
    if (this.wheel) this.wheel.node.quaternion.copy(this.wheel.base).multiply(q.setFromAxisAngle(this.wheel.axis, (t / 1800) * Math.PI * 2));
    // Five red lights come on one by one, one second apart, then go out together at t = 0.
    this.startLights.forEach((m, i) => { const k = this.startLights.length > 1 ? i : 0; m.emissive.set(0xff1208); m.emissiveIntensity = t > -6.2 + k && t < 0 ? 30 : 0.02; });
    this.fountains?.update(t, camera); this.show?.update(t);
  }
}
const q = new THREE.Quaternion();
/** Coils, clamps and base plates close to the camera (`near_...`): too small to matter in paint or mirrors. */
const tvOnly = (o: THREE.Object3D | null) => { for (; o; o = o.parent) if (o.name.startsWith('tv_')) return true; return false; };
const nearDetail = (o: THREE.Object3D | null) => { for (; o; o = o.parent) if (o.name.startsWith('near_')) return true; return false; };
const sizeOf = (m: THREE.Mesh) => { if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere(); return (m.geometry.boundingSphere?.radius ?? 0) * m.matrixWorld.getMaxScaleOnAxis(); };
/** Axle axis given in the node extras as {axis:[x,y,z]}; falls back to local Z. */
function axisOf(o: THREE.Object3D) {
  const a = (o.userData.axis ?? o.userData.axle ?? o.userData.axle_axis) as number[] | string | undefined;
  const v = Array.isArray(a) ? new THREE.Vector3(a[0], a[1], a[2]) : a === 'x' || a === 'X' ? new THREE.Vector3(1, 0, 0) : a === 'y' || a === 'Y' ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(0, 0, 1);
  return v.normalize();
}
