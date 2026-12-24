import * as THREE from 'three';
import type { Compound, DriverMeta } from '../../types';
import { LAYER } from '../env/floodlights';
import { film, patchMaterial } from '../render/shading';
import { COMPOUND_COLOR, loadTexture, resolve, type TeamAssets, type TyreTextures, uploadInStrips } from './assets';
import { JACK, type CarState } from './state';
import { numberPlate, YELLOW_TCAM } from './standIn';
import { buildWheelBlur } from './wheelBlur';

const UNSPRUNG = /^(hub_|steer_|wheel_|drum_)(FL|FR|RL|RR)/;
const ANCHORS = { cam_cockpit: [0, 0.84, -0.02], cam_visor: [0, 0.84, -0.02], cam_tcam: [0, 1.1, -0.45], cam_nose: [0, 0.44, 2.1], cam_rear: [0, 0.98, -0.75] } as const;
const TCAM_FOV = 49.3;
export type AnchorName = keyof typeof ANCHORS;

interface Lod {
  group: THREE.Group; sprung: THREE.Group;
  owned: THREE.Material[];
  steer: THREE.Object3D[]; front: THREE.Object3D[]; rear: THREE.Object3D[]; all: THREE.Object3D[];
  flaps: THREE.Object3D[]; flapPose: { closed: THREE.Object3D | null; open: THREE.Object3D | null };
  steeringWheel: THREE.Object3D | null; helmet: THREE.Object3D | null; display: THREE.Mesh | null; strip: THREE.Mesh | null; mirrors: THREE.Mesh[];
  brake: THREE.MeshStandardMaterial[]; rain: THREE.MeshStandardMaterial[]; wall: THREE.MeshStandardMaterial[]; livery: THREE.MeshPhysicalMaterial[]; housing: THREE.Mesh[]; discs: THREE.Mesh[]; blur: THREE.Mesh[];
  base: Map<THREE.Object3D, THREE.Quaternion>;
  mask: number; blurFor: Compound | null; boxes: boolean;
}

export interface CarShared { envMap: THREE.Texture; tyres: TyreTextures; anisotropy: number; renderer: THREE.WebGLRenderer }

const q = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);

/** One driver's car: up to three detail levels sharing one pose. */
export class Car {
  readonly root = new THREE.Group();
  readonly anchors = new Map<AnchorName, THREE.Matrix4>();
  private lods: (Lod | null)[] = [null, null, null];
  private pending = new Set<number>();
  private compound: Compound | null = null;
  private liverySmall: THREE.Texture | null = null;
  private liveryBig: THREE.Texture | null = null;
  private helmetBig: THREE.Texture | null = null;
  active = -1;
  hideHelmet = false;
  /** Set when the model brings its own T-cam lens: the node then sits at the glass instead of the middle of the housing. */
  tcamLens: { yaw: number; pitch: number; fov: number } | null = null;
  /** The T-shaped camera housing sits right in front of its own lens. */
  hideHousing = false;
  private lastMask = '';

  constructor(readonly driver: DriverMeta, readonly index: number, readonly team: TeamAssets, private shared: CarShared) {
    this.root.name = `car_${driver.number}`;
    this.root.rotation.order = 'YXZ';
    for (const k in ANCHORS) this.anchors.set(k as AnchorName, new THREE.Matrix4().makeTranslation(...(ANCHORS[k as AnchorName] as unknown as [number, number, number])));
  }

  has(i: number) { return this.lods[i] !== null; }
  private gaveUp = new Set<number>();
  /** Model, paint, helmet and shaders of this level are all on the graphics card, or it turned out that the level does not exist. */
  ready(i: number) { return this.has(i) || this.gaveUp.has(i); }
  isPending(i: number) { return this.pending.has(i); }

  async load(i: number, compile?: (o: THREE.Object3D) => Promise<unknown>): Promise<void> {
    if (this.lods[i] || this.pending.has(i)) return;
    this.pending.add(i);
    try {
      const source = await this.team.lod(i);
      if (!source) { this.gaveUp.add(i); return; }
      const lod = this.build(source, i); lod.boxes = this.team.stand[i] === 'boxes';
      const stand = this.team.stand[i];
      const info = this.team.driver(this.driver);
      // A picture that is missing or broken is replaced by the team's main colour, never by white.
      const first = async (files: (string | undefined)[], size: number, aniso: number) => { for (const f of files) { const x = f ? await loadTexture(resolve(f), size, aniso) : null; if (x) return x; } return null; };
      const coat = (m: THREE.MeshStandardMaterial, map: THREE.Texture | null) => { m.map = map; m.color.set(map ? '#ffffff' : this.team.color); m.needsUpdate = true; };
      // The two permanent models use the same paint. Only the close-up model owns a separate texture.
      const sharedPaint = i > 0 && !stand ? this.liverySmall : null;
      const [paint, helmet] = await Promise.all([
        stand || !info ? null : sharedPaint ?? first(i === 0 ? [info.livery, info.liverySmall] : [info.liverySmall, info.livery], i === 0 ? 4096 : 1024, this.shared.anisotropy),
        info?.helmet && i < 2 ? first([info.helmet], i === 0 ? 2048 : 256, 4) : null]);
      // Teams without their own model drive the shared car in plain team colour with their race number.
      const plain = stand === 'demo' || !info; const skin = paint ?? (plain && stand !== 'boxes' ? numberPlate(this.driver, this.team.color) : null);
      for (const m of lod.livery) coat(m, skin);
      if (i === 0) { this.liveryBig = paint; this.helmetBig = helmet; }
      lod.group.traverse((o) => {
        const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined;
        if (m?.name === 'M_Helmet') { coat(m, helmet); if (!helmet) m.color.set('#e9ebee'); }
        if (m?.name === 'M_Suit' && info?.suit) m.color.set(info.suit);
        if (m?.name === 'M_Glove' && info?.glove) m.color.set(info.glove);
        if (m?.name === 'M_TCam') m.color.set((info ? info.tcam === 'yellow' : YELLOW_TCAM.has(this.driver.number)) ? '#e6f000' : '#0b0b0c');
      });
      // Upload now, not in the middle of the first picture that shows them.
      for (const x of [skin, helmet]) if (x && x !== sharedPaint) await uploadInStrips(this.shared.renderer, x);
      if (i > 0 && paint) this.liverySmall = paint;
      if (compile) await compile(lod.group);
      this.root.add(lod.group);
      this.lods[i] = lod;
      if (this.compound) this.paintTyres(lod, this.compound);
      this.lastMask = '';
    } catch (e) { this.gaveUp.add(i); console.warn(`car ${this.driver.number}: level ${i} did not load`, e); } finally { this.pending.delete(i); }
  }

  /** Free the big livery and the full-detail copy when the car is no longer looked at. */
  unloadHero() {
    const lod = this.lods[0];
    if (!lod) return;
    this.root.remove(lod.group);
    for (const m of lod.owned) m.dispose();
    for (const b of lod.blur) (b.material as THREE.Material).dispose();
    this.liveryBig?.dispose(); this.liveryBig = null; this.helmetBig?.dispose(); this.helmetBig = null;
    this.lods[0] = null; this.lastMask = '';
  }

  private build(source: THREE.Group, index: number): Lod {
    const group = source.clone(true);
    const own = new Map<THREE.Material, THREE.Material>();
    const lod: Lod = { group, sprung: new THREE.Group(), owned: [], steer: [], front: [], rear: [], all: [], flaps: [], flapPose: { closed: null, open: null }, steeringWheel: null, helmet: null, display: null, strip: null, mirrors: [], brake: [], rain: [], wall: [], livery: [], housing: [], discs: [], blur: [], base: new Map(), mask: -1, blurFor: null, boxes: false };
    group.updateMatrixWorld(true);
    group.traverse((o) => {
      const mesh = o as THREE.Mesh;
      const n = o.name;
      if (n === 'steer_FL' || n === 'steer_FR') lod.steer.push(o);
      else if (n === 'wheel_FL' || n === 'wheel_FR') lod.front.push(o);
      else if (n === 'wheel_RL' || n === 'wheel_RR') lod.rear.push(o);
      else if (/^(fw|rw)_flap/.test(n) && 'closedDeg' in o.userData) lod.flaps.push(o);
      else if (n === 'flaps_closed') lod.flapPose.closed = o; else if (n === 'flaps_open') lod.flapPose.open = o;
      else if (n === 'steering_wheel') lod.steeringWheel = o;
      else if (n === 'driver_helmet') lod.helmet = o;
      else if (n in ANCHORS && (index === 0 || !this.lods[0])) {
        this.anchors.set(n as AnchorName, group.matrixWorld.clone().invert().multiply(o.matrixWorld));
        if (n === 'cam_tcam') this.tcamLens = 'pitchDeg' in o.userData ? { yaw: THREE.MathUtils.degToRad(Number(o.userData.yawDeg ?? 0)), pitch: THREE.MathUtils.degToRad(Number(o.userData.pitchDeg)), fov: Number(o.userData.fovDeg ?? TCAM_FOV) } : null;
      }
      if (!mesh.isMesh) return;
      if (n.startsWith('wheel_display') || (mesh.material as THREE.Material).name === 'M_Display') lod.display = mesh;
      if (n === 'shift_lights') lod.strip = mesh;
      if (n.startsWith('mirror_L') || n.startsWith('mirror_R')) lod.mirrors.push(mesh);
      // From a distance a cold brake disc is just black, so it is only drawn while it glows.
      if (index === 1 && !Array.isArray(mesh.material) && mesh.material.name.startsWith('M_BrakeDisc')) lod.discs.push(mesh);
      let up: THREE.Object3D | null = o; while (up && up !== group && up.name !== 'tcam_housing') up = up.parent;
      if (up?.name === 'tcam_housing' || (!Array.isArray(mesh.material) && /^M_(TCam|Lens)/.test(mesh.material.name))) lod.housing.push(mesh);
      const swap = (m: THREE.Material) => {
        let c = own.get(m);
        if (!c) { c = this.ownMaterial(m, lod); own.set(m, c); }
        return c;
      };
      mesh.material = Array.isArray(mesh.material) ? mesh.material.map(swap) : swap(mesh.material);
      mesh.receiveShadow = true; mesh.castShadow = true;
      if (index === 2) mesh.receiveShadow = false;
    });
    for (const child of [...group.children]) if (!UNSPRUNG.test(child.name)) lod.sprung.add(child);
    group.add(lod.sprung);
    for (const o of [...lod.steer, ...lod.front, ...lod.rear, ...lod.flaps, lod.steeringWheel]) if (o) lod.base.set(o, o.quaternion.clone());
    return lod;
  }

  /** Share of a full turn the wheels make while the shutter is open. */
  private turn = { value: 0 };
  private ownMaterial(source: THREE.Material, lod: Lod): THREE.Material {
    const name = source.name, base = source as THREE.MeshPhysicalMaterial;
    const perDriver = /^M_(Livery|Helmet|TCam|TyreWall|BrakeDisc|RainLight|Display|Suit$|Glove$)/.test(name) || name.startsWith('M_Mirror');
    const std = base.isMeshStandardMaterial;
    const setup = (m: THREE.MeshPhysicalMaterial) => {
      // Rubber and carbon are never white: a model whose texture is missing gets the plain material colour.
      if (!m.map && m.color.r > 0.4 && /^M_(Tyre|Carbon)/.test(name)) m.color.setScalar(/Tread/.test(name) ? 0.055 : /Tyre/.test(name) ? 0.02 : 0.014);
      m.envMap = this.shared.envMap; m.envMapIntensity = 1;
      for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = this.shared.anisotropy;
      const smoothSkin = (m.clearcoat ?? 0) > 0.2 || m.roughness < 0.5;
      patchMaterial(m, { car: true, lamps: smoothSkin && !/Tyre|RainLight|Display|Mirror/.test(name), turn: name.startsWith('M_TyreWall') ? this.turn : undefined });
    };
    if (!perDriver) { if (std && !base.userData.vegas) { base.userData.vegas = true; setup(base); } return source; }
    const m = source.clone() as THREE.MeshPhysicalMaterial;
    lod.owned.push(m);
    m.userData = {};
    if (std) setup(m);
    if (name.startsWith('M_Livery')) lod.livery.push(m);
    if (name.startsWith('M_TyreWall')) lod.wall.push(m);
    if (name.startsWith('M_BrakeDisc')) { m.emissive?.set(0xff3a08); m.emissiveIntensity = 0; lod.brake.push(m); }
    // Lamps are set flush into the bodywork: pull them a hair forward or the two flicker.
    if (/^M_(RainLight|SideLight|ErsLight|Lens)/.test(name)) { m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -4; }
    if (name.startsWith('M_RainLight')) { m.emissive?.set(0xff1408); lod.rain.push(m); }
    return m;
  }

  setCompound(c: Compound) {
    if (this.compound === c) return;
    this.compound = c;
    for (const lod of this.lods) if (lod) this.paintTyres(lod, c);
  }
  private paintTyres(lod: Lod, c: Compound) {
    const texture = this.shared.tyres.get(c);
    for (const m of lod.wall) {
      if (texture) { m.map = texture; m.color.set(0xffffff); m.needsUpdate = true; } else if (lod.boxes) m.color.set(COMPOUND_COLOR[c]).multiplyScalar(0.35);
    }
    lod.blurFor = null;
  }
  /** The blurred wheel faces are made when a car first comes close, at most one car per frame. */
  wantsBlur(level: number) { const lod = this.lods[level]; return !!lod && lod.front.length > 0 && !!this.compound && lod.blurFor !== this.compound; }
  makeBlur(level: number) {
    const lod = this.lods[level], c = this.compound; if (!lod || !c) return;
    for (const b of lod.blur) { b.removeFromParent(); (b.material as THREE.Material).dispose(); }
    lod.blur = []; lod.blurFor = c; const wheels = [...lod.front, ...lod.rear];
    const made = buildWheelBlur(this.shared.renderer, `${this.team.team}|${c}|${level}`, wheels, this.shared.envMap);
    made.forEach((b, i) => { b.layers.mask = lod.mask < 0 ? 1 : lod.mask; wheels[i].add(b); }); lod.blur = made;
  }

  /** Choose what each camera sees: `level` for the picture, a cheaper copy for shadows and mirrors. */
  show(level: number, visible: boolean) {
    const has = (i: number) => this.lods[i] !== null;
    let main = level;
    if (!has(main)) main = [level, 1, 2, 0].find(has) ?? -1;
    const cheap = (main === 0 ? [1, 2, 0] : [2, 1, 0]).find(has) ?? -1;
    const key = `${visible}|${main}|${cheap}|${this.hideHelmet}|${this.hideHousing}`;
    this.active = visible ? main : -1;
    if (key === this.lastMask) return;
    this.lastMask = key;
    this.lods.forEach((lod, i) => {
      if (!lod) return;
      let mask = 0;
      if (visible && i === main) mask |= 1 << LAYER.MAIN;
      if (visible && i === cheap) mask |= (1 << LAYER.SHADOW) | (1 << LAYER.MIRROR);
      lod.group.visible = mask !== 0;
      if (mask !== lod.mask) { lod.group.traverse((o) => { o.layers.mask = mask; }); lod.mask = mask; }
      for (const h of lod.housing) h.layers.mask = this.hideHousing ? mask & ~(1 << LAYER.MAIN) : mask;
      if (lod.helmet) { const hm = this.hideHelmet ? mask & ~(1 << LAYER.MAIN) : mask; lod.helmet.traverse((o) => { o.layers.mask = hm; }); }
    });
  }
  hero(): Lod | null { return this.lods[0]; }
  get heroDisplay() { return this.lods[0]?.display ?? null; }
  get heroStrip() { return this.lods[0]?.strip ?? null; }
  get heroMirrors() { return this.lods[0]?.mirrors ?? []; }

  apply(s: CarState, spinF: number, spinR: number) {
    this.root.position.set(s.x, s.y, s.z);
    this.root.rotation.set(-s.slope, s.yaw, 0);
    for (const lod of this.lods) {
      if (!lod || !lod.group.visible) continue;
      lod.group.position.y = s.jack * JACK;
      lod.sprung.position.y = s.heave; lod.sprung.rotation.set(s.pitch, 0, s.roll);
      const turn = (o: THREE.Object3D, axis: THREE.Vector3, angle: number) => o.quaternion.copy(lod.base.get(o)!).multiply(q.setFromAxisAngle(axis, angle));
      for (const o of lod.steer) turn(o, Y, s.steer);
      const blur = Math.min(1, Math.max(0, (s.v - 9) / 16)); this.turn.value = Math.min(1, (s.v * film.shutter) / 2.26);
      // A wheel in the hands of the crew is drawn by them.
      for (const o of lod.front) { turn(o, X, spinF); o.visible = (s.wheels & (o.name.endsWith('L') ? 1 : 2)) !== 0; }
      for (const o of lod.rear) { turn(o, X, spinR); o.visible = (s.wheels & (o.name.endsWith('L') ? 4 : 8)) !== 0; }
      lod.blur.forEach((b, i) => {
        b.visible = blur > 0.01; (b.material as THREE.MeshStandardMaterial).opacity = blur * 0.96;
        // Coloured arcs drift round slowly; at the true speed they would flicker.
        if (b.userData.arcs) b.rotation.x = (i < lod.front.length ? spinF : spinR) * (0.006 - 1);
      });
      if (lod.steeringWheel) turn(lod.steeringWheel, Z, -Math.max(-2.7, Math.min(2.7, s.steer * 9)));
      // The hinge is local X on top of the rest pose. Some rear flaps swing past 180 degrees, so the angle is blended, not the rotation.
      for (const f of lod.flaps) { const c = Number(f.userData.closedDeg ?? 0), o = Number(f.userData.openDeg ?? 0); turn(f, X, THREE.MathUtils.degToRad(c + (o - c) * s.flap)); }
      if (lod.flapPose.open && lod.flapPose.closed) { lod.flapPose.open.visible = s.flap > 0.5; lod.flapPose.closed.visible = s.flap <= 0.5; }
      const glow = s.heat * s.heat;
      for (const m of lod.brake) m.emissiveIntensity = glow * 9;
      for (const d of lod.discs) d.visible = glow > 0.004;
      for (const m of lod.rain) m.emissiveIntensity = s.rain * 26;
    }
  }

  anchor(name: AnchorName, s: CarState, out: THREE.Matrix4) {
    // Built from the state, not from last frame's scene graph, so it is right on the very first frame after a seek.
    e.set(-s.slope, s.yaw, 0, 'YXZ'); out.compose(v.set(s.x, s.y, s.z), q.setFromEuler(e), one);
    e.set(s.pitch, 0, s.roll, 'XYZ'); out.multiply(m4.compose(v.set(0, s.heave + s.jack * JACK, 0), q.setFromEuler(e), one));
    return out.multiply(this.anchors.get(name)!);
  }
}
const e = new THREE.Euler(), v = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), m4 = new THREE.Matrix4();
