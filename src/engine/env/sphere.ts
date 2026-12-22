import * as THREE from 'three';
import { loadTexture } from '../cars/assets';
import { hash } from '../core/math';
import { patchMaterial } from '../render/shading';
import { LAYER } from './floodlights';
import { helmetArt, waspArt } from './sphereArt';

/** What the Sphere shows. Drawn kinds need no file; `picture` wraps an image once round the globe (u = compass angle, v = latitude, as on the model). */
const KINDS = ['off', 'face', 'flag', 'stripes', 'clouds', 'planet', 'picture', 'helmet', 'wasps'] as const;
export interface SphereScene {
  /** Race time in seconds when this scene starts. */
  t: number;
  kind: (typeof KINDS)[number];
  file?: string;
  /** 0 to 1, on top of the LED level; the real globe is dimmed at times. */
  dim?: number;
  /** Turns of the picture per minute. */
  spin?: number;
}
/**
 * Seen in the 2026 race footage: the emoji in a helmet at t = 2565, a helmet picture at about t = 2833 and the wasps at t = 2853, each +-10 s. When they start and end is our choice.
 * Everything else (and the order) is invented to fill the race: calm pictures, 40 s each.
 */
type Look = Pick<SphereScene, 'kind' | 'file' | 'spin'>;
const art = (name: string, spin = 0): Look => ({ kind: 'picture', file: `/models/env/city_sphere_${name}.webp`, spin });
const SEEN: { from: number; to: number; look: Look }[] = [{ from: 2450, to: 2720, look: { kind: 'helmet' } }, { from: 2725, to: 2843, look: art('helmet') }, { from: 2843, to: 2950, look: { kind: 'wasps' } }];
const CALM: Look[] = [{ kind: 'stripes' }, art('strokes'), { kind: 'clouds' }, { kind: 'face' }, art('vegas'), { kind: 'planet' }, art('eye', 0.4), { kind: 'flag' }];
export const PROGRAMME: { loop?: number; scenes: SphereScene[] } = (() => {
  const scenes: SphereScene[] = []; let n = 0;
  const calm = (from: number, to: number) => { for (let t = from; t < to - 5; t += 40) scenes.push({ t, ...CALM[n++ % CALM.length] }); };
  let at = -60; for (const x of SEEN) { calm(at, x.from); scenes.push({ t: x.from, ...x.look }); at = x.to; } calm(at, 5259); scenes.push({ t: 5259, ...art('winner') });
  return { scenes };
})();
/** Average scene-linear light of a bright LED picture (contract: LED boards 1.5 to 3). */
const LED = 2.0, FADE = 1.2;

/** The screen as a pure function of race time: seek anywhere and the right picture is up. */
export class SphereShow {
  private u = { uA: { value: 0 }, uB: { value: 0 }, uMix: { value: 0 }, uTa: { value: 0 }, uTb: { value: 0 }, uLevel: { value: new THREE.Vector2(1, 1) }, uSpin: { value: new THREE.Vector2() }, uPicA: { value: blank as THREE.Texture }, uPicB: { value: blank as THREE.Texture },
    uHelmet: { value: blank as THREE.Texture }, uFace: { value: new THREE.Vector3(0, 0, 1) }, uSide: { value: new THREE.Vector3(1, 0, 0) }, uCrown: { value: new THREE.Vector3(0, 1, 0) }, uGaze: { value: new THREE.Vector3() } };
  private wasps: THREE.InstancedMesh | null = null;
  private center = new THREE.Vector3(); private radius = 78; private host: THREE.Object3D | null = null;
  /** Compass direction the big face looks in. */
  private front = 0;
  private pictures = new Map<string, THREE.Texture | null>();
  constructor(private leader: { value: THREE.Color }, private viewer: { x: number; z: number }, private programme = PROGRAMME) {
    for (const s of programme.scenes) if (s.file && !this.pictures.has(s.file)) { this.pictures.set(s.file, null); void loadTexture(s.file.startsWith('/') ? s.file : `/textures/engine/${s.file}`, 2048).then((t) => { if (t) { t.wrapS = THREE.RepeatWrapping; this.pictures.set(s.file!, t); } }); }
  }
  update(t: number) {
    const { scenes, loop } = this.programme; if (!scenes.length) return;
    const now = loop ? ((t % loop) + loop) % loop : t; let i = 0; while (i + 1 < scenes.length && scenes[i + 1].t <= now) i++;
    const a = scenes[i], last = i + 1 >= scenes.length, b = last ? (loop ? scenes[0] : a) : scenes[i + 1], end = last ? loop ?? Infinity : b.t, u = this.u;
    const set = (s: SphereScene, kind: { value: number }, pic: { value: THREE.Texture }) => { const p = s.file ? this.pictures.get(s.file) : null; pic.value = p ?? blank; kind.value = s.kind === 'picture' && !p ? 0 : KINDS.indexOf(s.kind); };
    set(a, u.uA, u.uPicA); set(b, u.uB, u.uPicB);
    u.uTa.value = now - a.t; u.uTb.value = b === a ? 0 : now - end; u.uMix.value = b === a ? 0 : Math.max(0, Math.min(1, 1 - (end - now) / FADE)); u.uLevel.value.set(a.dim ?? 1, b.dim ?? 1); u.uSpin.value.set((a.spin ?? 0) / 60, (b.spin ?? 0) / 60);
    const on = (k: SphereScene['kind']) => (a.kind === k ? 1 - u.uMix.value : 0) + (b.kind === k && b !== a ? u.uMix.value : 0);
    if (on('helmet') > 0) this.face(t);
    this.crawl(t, on('wasps'));
  }

  /** The head turns a little and the eyes follow the cars down on the track. */
  private face(t: number) {
    const u = this.u; if (u.uHelmet.value === blank) u.uHelmet.value = helmetArt();
    const yaw = this.front + 0.10 * Math.sin(t * 0.23) + 0.05 * Math.sin(t * 0.61), pitch = -0.05 + 0.04 * Math.sin(t * 0.37), roll = 0.04 * Math.sin(t * 0.29 + 1);
    const f = u.uFace.value.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)), r = u.uSide.value.set(Math.cos(yaw), 0, -Math.sin(yaw)), c = u.uCrown.value.crossVectors(f, r).normalize();
    r.multiplyScalar(Math.cos(roll)).addScaledVector(c, Math.sin(roll)); c.crossVectors(f, r).normalize();
    const blink = Math.max(0, 1 - Math.abs(((t + 60) % 5.3) - 0.12) / 0.12); u.uGaze.value.set(4.2 * Math.sin(t * 0.55) + 1.5, -4 + 1.6 * Math.sin(t * 0.83 + 2), blink);
  }

  /** Every wasp walks its own great circle with a wobble; where it is depends on nothing but the time. */
  private crawl(t: number, amount: number) {
    if (amount <= 0) { if (this.wasps) this.wasps.visible = false; return; }
    if (!this.wasps) { this.wasps = this.makeWasps(); this.host?.add(this.wasps); }
    const w = this.wasps, m = m4, n = w.count, steps = w.geometry.getAttribute('aStep') as THREE.InstancedBufferAttribute; w.visible = true; (w.material as THREE.ShaderMaterial).uniforms.uGlow.value = LED * amount;
    for (let i = 0; i < n; i++) {
      const z = 1 - (2 * (i + 0.5)) / n, around = i * 2.39996; ax.set(Math.sqrt(1 - z * z) * Math.cos(around), z, Math.sqrt(1 - z * z) * Math.sin(around));
      e1.set(hash(i, 1) - 0.5, hash(i, 2) - 0.5, hash(i, 3) - 0.5).cross(ax).normalize(); e2.crossVectors(ax, e1);
      const speed = (0.04 + 0.05 * hash(i, 4)) * (hash(i, 5) > 0.5 ? 1 : -1);
      const at = (time: number, out: THREE.Vector3) => { const q = hash(i, 6) * 6.283 + speed * time + 0.05 * Math.sin(time * 0.7 + i), side = 0.12 * Math.sin(time * 0.19 + i * 1.7) + 0.03 * Math.sin(time * 0.9 + i); return out.copy(e1).multiplyScalar(Math.cos(q)).addScaledVector(e2, Math.sin(q)).addScaledVector(ax, side).normalize(); };
      at(t, p0); at(t + 0.15, p1); fw.subVectors(p1, p0); fw.addScaledVector(p0, -fw.dot(p0)).normalize(); rt.crossVectors(fw, p0).normalize();
      w.setMatrixAt(i, m.makeBasis(rt, fw, p0)); steps.setX(i, Math.floor(t * 9 + i * 1.3) & 3);
    }
    w.instanceMatrix.needsUpdate = true; steps.needsUpdate = true;
  }
  private makeWasps() {
    const n = 320, g = new THREE.PlaneGeometry(1, 1, 5, 5); g.setAttribute('aStep', new THREE.InstancedBufferAttribute(new Float32Array(n), 1));
    const material = new THREE.ShaderMaterial({ name: 'M_Wasps', transparent: true, depthWrite: false, uniforms: { uMap: { value: waspArt() }, uCenter: { value: this.center }, uR: { value: this.radius * 1.004 }, uGlow: { value: LED } },
      blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      // Laid on the globe: about an eighth of its diameter long, bent to its curve.
      vertexShader: `attribute float aStep; uniform vec3 uCenter; uniform float uR; varying vec2 vU; void main(){ vec3 d = normalize(instanceMatrix[2].xyz + (instanceMatrix[0].xyz * position.x + instanceMatrix[1].xyz * position.y) * 0.225);
        vU = (vec2(position.x + 0.5, 0.5 - position.y) + vec2(mod(aStep, 2.0), floor(aStep / 2.0))) * 0.5; gl_Position = projectionMatrix * viewMatrix * vec4(uCenter + d * uR, 1.0); }`,
      fragmentShader: `uniform sampler2D uMap; uniform float uGlow; varying vec2 vU; void main(){ vec4 c = texture2D(uMap, vU); if (c.a < 0.02) discard; gl_FragColor = vec4(c.rgb * uGlow, c.a); }` });
    const w = new THREE.InstancedMesh(g, material, n); w.frustumCulled = false; w.matrixAutoUpdate = false; w.renderOrder = 2; w.layers.enable(LAYER.REFLECT); w.layers.enable(LAYER.MIRROR); w.name = 'wasps'; return w;
  }

  dress(m: THREE.MeshStandardMaterial, center: THREE.Vector3, radius: number, host: THREE.Object3D) {
    this.center.copy(center); this.radius = radius; this.host = host;
    // In the footage the face looks about 30 degrees to the left of the camera at Turn 8.
    this.front = Math.atan2(this.viewer.x - center.x, this.viewer.z - center.z) - 0.52;
    m.color.set(0x050507); m.roughness = 0.6; m.metalness = 0; m.emissive.set(0xffffff); m.emissiveIntensity = 1; m.emissiveMap = null; m.map = null;
    m.defines = { ...m.defines, USE_UV: '' };
    patchMaterial(m, {
      key: 'sphere', uniforms: { ...this.u, uCenter: { value: center }, uLeader: this.leader },
      emissivePars: /* glsl */ `
      uniform float uA, uB, uMix, uTa, uTb; uniform vec2 uLevel, uSpin; uniform sampler2D uPicA, uPicB; uniform vec3 uCenter; uniform vec3 uLeader;
      uniform sampler2D uHelmet; uniform vec3 uFace, uSide, uCrown, uGaze;
      float sh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float sn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(sh(i), sh(i+vec2(1,0)), f.x), mix(sh(i+vec2(0,1)), sh(i+vec2(1,1)), f.x), f.y); }
      vec3 hue(float h){ return clamp(abs(mod(h * 6.0 + vec3(0.,4.,2.), 6.0) - 3.0) - 1.0, 0.0, 1.0); }
      vec3 helmet(vec3 d) {
        vec2 a = vec2(degrees(atan(dot(d, uSide), dot(d, uFace))), degrees(asin(clamp(dot(d, uCrown), -1.0, 1.0)))), uv = vec2(a.x / 360.0 + 0.5, 0.5 - a.y / 180.0);
        vec2 gx = dFdx(uv), gy = dFdy(uv); gx.x -= floor(gx.x + 0.5); gy.x -= floor(gy.x + 0.5);
        vec3 c = textureGrad(uHelmet, uv, gx, gy).rgb; float w = max(fwidth(a.y), 0.05);
        // Soft round shading of the yellow skin: greener and darker to the sides and below, a shadow under the rim of the helmet.
        float skin = smoothstep(0.55, 0.2, c.b / max(c.r, 0.01)) * smoothstep(0.2, 0.4, c.r) * smoothstep(0.2, 0.4, c.g);
        float shade = clamp(0.85 * smoothstep(16.0, 66.0, abs(a.x)) + 0.55 * smoothstep(13.0, 29.0, a.y) + 0.5 * smoothstep(-14.0, -46.0, a.y), 0.0, 1.0);
        c *= mix(vec3(1.0), mix(vec3(1.0), vec3(0.42, 0.50, 0.30), shade), skin);
        for (int i = 0; i < 2; i++) {
          float s = i == 0 ? -1.0 : 1.0; vec2 q = a - vec2(17.5 * s, 1.0);
          float open = 1.0 - 0.96 * uGaze.z, white = 1.0 - smoothstep(0.0, w / 11.0, length(q / vec2(11.0, 14.0 * open + 0.3)) - 1.0);
          c = mix(c, vec3(0.90, 0.90, 0.95), white);
          c = mix(c, vec3(0.008), white * (1.0 - smoothstep(0.0, w / 6.0, length((q - uGaze.xy) / vec2(6.4, 7.0)) - 1.0)));
          // Long thin brows, pulled down towards the nose.
          vec2 b = a - vec2(17.5 * s, 18.6); b.y -= 0.06 * b.x * s; float bar = length(max(abs(b) - vec2(13.6, 0.35), 0.0)) - 1.0;
          c = mix(c, vec3(0.010, 0.011, 0.012), 1.0 - smoothstep(0.0, w, bar));
        }
        return c;
      }
      // g = (longitude 0..1, height -1..1), d = direction from the centre, t = seconds into the scene
      vec3 drawn(float id, vec2 g, vec3 d, float t) {
        if (id < 0.5) return vec3(0.0);
        if (id < 1.5) { // smiling face that looks round slowly
          float turn = sin(t * 0.35) * 0.9 + 0.6; vec3 f = vec3(cos(turn), 0.0, sin(turn)); vec3 s = vec3(-f.z, 0.0, f.x);
          vec2 p = vec2(dot(d, s), d.y); float front = step(0.0, dot(d, f)); vec3 c = vec3(1.0, 0.72, 0.06);
          float blink = step(0.985, sin(t * 1.3)); vec2 eye = vec2(0.105, mix(0.17, 0.02, blink));
          float e = min(length((p - vec2(0.3, 0.28)) / eye), length((p - vec2(-0.3, 0.28)) / eye));
          float mouth = max(abs(length(p - vec2(0.0, 0.02)) - 0.5) - 0.045, p.y + 0.12);
          return mix(c, vec3(0.05, 0.02, 0.0), front * max(step(e, 1.0), step(mouth, 0.0))); }
        if (id < 2.5) { // chequered flag waving
          float w = sin(g.x * 25.0 + t * 1.8) * 0.05 * (1.0 - g.y * g.y); vec2 q = floor(vec2(g.x * 28.0 + t * 0.35, (g.y + w) * 7.0)); return mix(vec3(0.02), vec3(1.0), mod(q.x + q.y, 2.0)); }
        if (id < 3.5) { // speed stripes in the leader's colour
          float v = g.y * 3.0 + g.x * 6.0; float r = fract(v * 2.0 - t * 0.9); float band = smoothstep(0.0, 0.05, r) * smoothstep(0.62, 0.55, r);
          return mix(vec3(0.015, 0.015, 0.03), uLeader * 1.3, band) + vec3(1.0) * smoothstep(0.03, 0.0, abs(r - 0.68)) * 0.8; }
        if (id < 4.5) { // drifting colour clouds
          float n = sn(g * vec2(9.0, 3.0) + vec2(t * 0.12, t * 0.07)) + 0.5 * sn(g * vec2(20.0, 7.0) - t * 0.1); return hue(fract(n * 0.55 + t * 0.02)) * (0.35 + 0.75 * n); }
        float n = sn(g * vec2(14.0, 5.0) + vec2(t * 0.05, 0.0)) * 0.6 + sn(g * vec2(34.0, 12.0) + vec2(t * 0.05, 0.0)) * 0.4; // red planet
        return mix(vec3(0.55, 0.05, 0.02), vec3(1.0, 0.45, 0.12), n) * (0.5 + 0.7 * n);
      }`,
      emissive: /* glsl */ `
      {
        vec3 d = normalize(vWp - uCenter); vec2 g = vec2(atan(d.z, d.x) / 6.28318 + 0.5, asin(clamp(d.y, -1.0, 1.0)) / 1.5708);
        // Sampled outside any branch so the mip level is right on every pixel.
        vec3 pa = texture2D(uPicA, vec2(vUv.x + uSpin.x * uTa, vUv.y)).rgb, pb = texture2D(uPicB, vec2(vUv.x + uSpin.y * uTb, vUv.y)).rgb;
        vec3 ph = uA > 6.5 || uB > 6.5 ? helmet(d) : vec3(0.0), dark = vec3(0.0035, 0.0045, 0.005);
        vec3 a = (uA > 7.5 ? dark : uA > 6.5 ? ph : uA > 5.5 ? pa : drawn(uA, g, d, uTa)) * uLevel.x, b = (uB > 7.5 ? dark : uB > 6.5 ? ph : uB > 5.5 ? pb : drawn(uB, g, d, uTb)) * uLevel.y;
        vec3 c = mix(a, b, uMix);
        // LED pucks about 20 cm apart, visible only from close by.
        vec2 cell = vec2(g.x * 2400.0, g.y * 616.0); vec2 q = fract(cell) - 0.5; float fw = max(fwidth(cell.x), fwidth(cell.y));
        float dotMask = mix(smoothstep(0.42, 0.30, length(q)) * 2.2, 1.0, smoothstep(0.25, 0.8, fw));
        totalEmissiveRadiance = c * dotMask * ${LED.toFixed(2)};
      }`,
    });
  }
}
const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true;
const m4 = new THREE.Matrix4(), ax = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), fw = new THREE.Vector3(), rt = new THREE.Vector3();
