import * as THREE from 'three';
import { safetyCarAt } from '../../data';
import type { RaceMeta } from '../../types';
import { LAYER } from '../env/floodlights';
import { patchMaterial } from '../render/shading';
import { loadModel } from './assets';
import { mergeCar, plainWheels } from './merge';
import { carState, type CarState } from './state';

/** The safety car: placed from the replay data (its path there is an estimate), lights flashing as on the real one. */
export class SafetyCar {
  readonly root = new THREE.Group();
  readonly state: CarState = carState();
  private pose = { x: 0, y: 0, z: 0, yaw: 0 }; private next = { x: 0, y: 0, z: 0, yaw: 0 };
  private steer: THREE.Object3D[] = []; private wheels: { node: THREE.Object3D; base: THREE.Quaternion }[] = [];
  private lamps: { m: THREE.MeshStandardMaterial; kind: Lamp; full: number }[] = [];
  private spans: { from: number; to: number; hz: number; dist: Float32Array }[];
  private halos: Halo[] = [];
  private loaded = false;
  /** Race control's "SAFETY CAR LIGHTS OFF": the orange lights stay dark from then until the next deployment. */
  private off: number[]; private on: number[];

  constructor(private race: RaceMeta) {
    const said = (what: RegExp) => (race.raceControl ?? []).filter((m) => what.test(m.message)).map((m) => m.t);
    this.off = said(/SAFETY CAR LIGHTS OFF/i); this.on = said(/SAFETY CAR DEPLOYED/i);
    this.root.name = 'safety car'; this.root.visible = false; this.root.rotation.order = 'YXZ'; this.state.visible = false;
    // Distance driven, summed once, so the wheels turn the right way at any time in the replay.
    this.spans = (race.safetyCar ?? []).map((s) => {
      const dist = new Float32Array(s.x.length); for (let i = 1; i < dist.length; i++) dist[i] = dist[i - 1] + Math.hypot(s.x[i] - s.x[i - 1], s.z[i] - s.z[i - 1]);
      return { from: s.tStart, to: s.tStart + (s.x.length - 1) / s.hz, hz: s.hz, dist };
    });
  }

  async load(envMap: THREE.Texture, compile: (o: THREE.Object3D) => Promise<unknown>) {
    if (this.loaded || !this.spans.length) return; this.loaded = true;
    const source = await loadModel('/models/env/safetycar.glb'); if (!source) return;
    const car = mergeCar(plainWheels(source)), seen = new Set<THREE.Material>();
    car.traverse((o) => {
      const mesh = o as THREE.Mesh, side = /^wheel_(FL|FR|RL|RR)$/.exec(o.name);
      if (side) this.wheels.push({ node: o, base: o.quaternion.clone() });
      if (/^steer_(FL|FR)$/.test(o.name)) this.steer.push(o);
      if (!mesh.isMesh) return;
      mesh.castShadow = mesh.receiveShadow = true; mesh.layers.enable(LAYER.SHADOW); mesh.layers.enable(LAYER.MIRROR);
      for (const m of (Array.isArray(mesh.material) ? mesh.material : [mesh.material]) as THREE.MeshPhysicalMaterial[]) {
        if (seen.has(m)) continue; seen.add(m);
        const lamp = /^M_SafetyLight_(L|R|C)/.test(m.name), kind = lampKind(m.name);
        // Lamp faces are drawn as pure light: orange like the real bar, bright enough to bloom.
        if (lamp) { m.color.setRGB(0.05, 0.02, 0.004); m.emissive.setRGB(1, 0.42, 0.03); }
        if (/^M_SafetyLight_Green/.test(m.name)) { m.emissive.setRGB(0.05, 1, 0.3); m.emissiveIntensity = 0.06; }
        if (kind) this.lamps.push({ m, kind, full: lamp ? (m.name.endsWith('_Plate') ? 12 : 60) : Math.max(m.emissiveIntensity, 4) });
        if (lamp && kind && !m.name.endsWith('_Plate')) this.halos.push(halo(mesh, kind, m.name.endsWith('_Wing'), m.name.includes('_C_') ? 1.6 : 1));
        if (m.isMeshStandardMaterial) { m.envMap = envMap; patchMaterial(m, { car: true, lamps: (m.clearcoat ?? 0) > 0.2 || m.roughness < 0.5 }); }
      }
    });
    for (const h of this.halos) car.add(h.mesh);
    await compile(car); this.root.add(car);
  }

  /** Returns true while the car is on the road. */
  update(t: number): boolean {
    const p = safetyCarAt(this.race, t, this.pose), span = this.spans.find((s) => t >= s.from && t <= s.to);
    this.root.visible = !!p && this.root.children.length > 0; this.state.visible = this.root.visible;
    if (!p || !span) return false;
    const f = (t - span.from) * span.hz, i = Math.min(span.dist.length - 2, Math.floor(f)), dist = span.dist[i] + (span.dist[i + 1] - span.dist[i]) * (f - i);
    const v = (span.dist[i + 1] - span.dist[i]) * span.hz, n = safetyCarAt(this.race, Math.min(span.to, t + 0.3), this.next) ?? p;
    let turn = n.yaw - p.yaw; turn -= Math.round(turn / (2 * Math.PI)) * 2 * Math.PI;
    const run = Math.hypot(n.x - p.x, n.z - p.z), slope = run > 1 ? Math.atan2(n.y - p.y, run) : 0;
    Object.assign(this.state, { x: p.x, y: p.y, z: p.z, yaw: p.yaw, v, kph: v * 3.6, slope });
    this.root.position.set(p.x, p.y, p.z); this.root.rotation.set(-slope, p.yaw, 0);
    const lock = run > 0.5 ? Math.max(-0.5, Math.min(0.5, (turn / run) * 2.7)) : 0;
    for (const o of this.steer) o.rotation.y = lock;
    for (const w of this.wheels) { w.node.quaternion.copy(w.base); if (!this.steer.length && /F[LR]$/.test(w.node.name)) w.node.quaternion.premultiply(q.setFromAxisAngle(Y, lock)); w.node.quaternion.multiply(q.setFromAxisAngle(X, (dist / 0.355) % (Math.PI * 2))); }
    const dark = Math.max(-Infinity, ...this.off.filter((x) => x <= t)) > Math.max(-Infinity, ...this.on.filter((x) => x <= t));
    for (const l of this.lamps) l.m.emissiveIntensity = l.full * (dark ? (l.kind === 'head' || l.kind === 'tail' ? 0.3 : 0.0004) : Math.max(0.004, lit(l.kind, t)));
    for (const h of this.halos) { const k = dark ? 0 : lit(h.kind, t); h.mesh.visible = k > 0.01; h.material.uniforms.k.value = k; }
    return true;
  }
}
/**
 * Rhythm of the lamps, measured frame by frame in the race video (paddock agent, 410 to 420 s): both front bars together 0.4 s on and 0.4 s off, the middle of the wing and the plate the same,
 * the outer wing lamps steady, the head lamps three short flashes and a pause. The tail lamps' short flash is estimated from two of them, and so is one clock for front and rear.
 */
type Lamp = 'bar' | 'steady' | 'head' | 'tail';
const lampKind = (name: string): Lamp | null => (/^M_SafetyLight_[LR]_Wing/.test(name) ? 'steady' : /^M_SafetyLight_[LRC]/.test(name) ? 'bar' : /^M_SC_Headlight/.test(name) ? 'head' : /^M_SC_Taillight/.test(name) ? 'tail' : null);
function lit(kind: Lamp, t: number) {
  const on = (at: number, period: number, long: number) => { const u = (((t - at) % period) + period) % period; return u < long ? 1 : 0; };
  if (kind === 'steady') return 1;
  if (kind === 'bar') return on(0, 0.8, 0.4);
  if (kind === 'head') return Math.max(0.3, on(0, 0.71, 0.07), on(0.17, 0.71, 0.07), on(0.34, 0.71, 0.07));
  return Math.max(0.3, on(0, 0.3, 0.05));
}
interface Halo { mesh: THREE.Mesh; material: THREE.ShaderMaterial; kind: Lamp }
/** The glow round a lit lamp behind glass: a soft card that always faces the camera and shows only from the lamp's own side of the car. */
function halo(lamp: THREE.Mesh, kind: Lamp, rear: boolean, wide: number): Halo {
  lamp.geometry.computeBoundingBox(); const at = lamp.geometry.boundingBox!.getCenter(new THREE.Vector3()).applyMatrix4(lamp.matrix); at.z += rear ? -0.05 : 0.06;
  const material = new THREE.ShaderMaterial({
    uniforms: { k: { value: 0 }, dir: { value: rear ? -1 : 1 }, wide: { value: wide } }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    vertexShader: 'uniform float dir; uniform float wide; varying vec2 q; varying float f; void main(){ q = position.xy; vec4 c = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0); f = smoothstep(0.0, 0.5, dot(normalize((modelViewMatrix * vec4(0.0, 0.0, dir, 0.0)).xyz), normalize(-c.xyz))); c.xyz *= 1.0 - 0.7 / max(1.4, length(c.xyz)); c.xy += position.xy * vec2(0.46 * wide, 0.25); gl_Position = projectionMatrix * c; }',
    fragmentShader: 'uniform float k; varying vec2 q; varying float f; void main(){ float r = length(q); float g = max(0.0, 1.0 - r); gl_FragColor = vec4(vec3(1.0, 0.36, 0.02) * g * g * g * k * f * 2.2, 0.0); }',
  });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), material); mesh.position.copy(at); mesh.renderOrder = 5; mesh.visible = false; return { mesh, material, kind };
}
const q = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0);
