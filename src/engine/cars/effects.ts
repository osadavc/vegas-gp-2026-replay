import * as THREE from 'three';
import { noise, clamp } from '../core/math';
import { TrackEffects } from '../core/effects';
import type { RaceMeta, TrackEffect } from '../../types';
import { carState, type CarSampler, type CarState } from './state';

/** Soft dark patch under every car: what the sky and lamps cannot reach. */
export class ContactShadows {
  readonly mesh: THREE.InstancedMesh;
  private m = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(0, 0, 0, 'YXZ'); private p = new THREE.Vector3(); private s = new THREE.Vector3(1, 1, 1);
  constructor(count: number) {
    const W = 128, H = 288, data = new Uint8Array(W * H * 4);
    // Metres: 2.8 wide, 6.8 long. Signed distance to rounded boxes, blurred by height above the road.
    const box = (x: number, z: number, cx: number, cz: number, hx: number, hz: number, soft: number) => {
      const dx = Math.max(0, Math.abs(x - cx) - hx), dz = Math.max(0, Math.abs(z - cz) - hz);
      return Math.exp(-(dx * dx + dz * dz) / (soft * soft));
    };
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const x = ((i + 0.5) / W - 0.5) * 2.8, z = ((j + 0.5) / H - 0.5) * 6.8;
      let light = 1;
// Tight and nearly black where parts are centimetres above the road, with a wide soft halo from the bulk of the car above.
      light *= 1 - 0.93 * box(x, z, 0, -0.35, 0.60, 1.45, 0.20);
      light *= 1 - 0.40 * box(x, z, 0, -0.5, 0.55, 1.6, 0.55);
      light *= 1 - 0.62 * box(x, z, 0, 1.4, 0.12, 1.25, 0.24);
      light *= 1 - 0.62 * box(x, z, 0, 2.42, 0.80, 0.14, 0.16);
      light *= 1 - 0.45 * box(x, z, 0, -2.2, 0.42, 0.25, 0.32);
      for (const s of [-1, 1]) {
        light *= 1 - 0.97 * box(x, z, 0.78 * s, 1.7, 0.13, 0.08, 0.09); light *= 1 - 0.97 * box(x, z, 0.75 * s, -1.7, 0.18, 0.09, 0.10);
        light *= 1 - 0.45 * box(x, z, 0.78 * s, 1.7, 0.10, 0.18, 0.24); light *= 1 - 0.50 * box(x, z, 0.75 * s, -1.7, 0.14, 0.18, 0.26);
      }
      const k = (j * W + i) * 4; data[k] = data[k + 1] = data[k + 2] = 0; data[k + 3] = clamp((1 - light) * 255, 0, 255);
    }
    const map = new THREE.DataTexture(data, W, H); map.magFilter = map.minFilter = THREE.LinearFilter; map.needsUpdate = true;
    const g = new THREE.PlaneGeometry(2.8, 6.8).rotateX(-Math.PI / 2);
    // Plane UV v runs to -Z after the turn; flip so texture row 0 is the rear.
    const uv = g.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
    this.mesh = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, opacity: 1, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 }), count);
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 1; this.mesh.layers.enable(3); this.mesh.name = 'contact shadows';
  }
  set(i: number, s: CarState) {
    this.e.set(-s.slope, s.yaw, 0); this.q.setFromEuler(this.e);
    this.s.setScalar(s.visible ? 1 : 0);
    this.mesh.setMatrixAt(i, this.m.compose(this.p.set(s.x, s.y + 0.012, s.z), this.q, this.s));
  }
  commit() { this.mesh.instanceMatrix.needsUpdate = true; }
}

const MAX = 6000, BUCKET = 1 / 45, LIFE = 1.0;

/**
 * Titanium sparks from the floor at top speed: a fan of fine, almost white points that bounce behind the car (tsn_extended 690).
 * The flight of every spark is worked out on the graphics card from its birth time, so rewinding replays the same shower and thousands cost next to nothing.
 * The pipeline draws them after lens and shutter, because each streak already is the true path across the picture.
 */
export class Sparks {
  readonly scene = new THREE.Scene();
  count = 0;
  private a = new Float32Array(MAX * 4); private b = new Float32Array(MAX * 4); private g = new THREE.InstancedBufferGeometry(); private m: THREE.ShaderMaterial;
  private st = carState(); private listed: TrackEffects; private now: TrackEffect[] = [];
  constructor(race: RaceMeta) {
    const g = this.g; this.listed = new TrackEffects(race);
    g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    // aA = where the car was and how long ago, aB = its heading (sin, cos), its speed, the number of the spark.
    g.setAttribute('aA', new THREE.InstancedBufferAttribute(this.a, 4).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('aB', new THREE.InstancedBufferAttribute(this.b, 4).setUsage(THREE.DynamicDrawUsage));
    this.m = new THREE.ShaderMaterial({
      uniforms: { tShade: { value: null }, before: { value: new THREE.Matrix4() }, shutter: { value: 0.01 }, px: { value: new THREE.Vector2(0.001, 0.001) }, keep: { value: 0 } },
      vertexShader: /* glsl */ `attribute vec4 aA; attribute vec4 aB; uniform mat4 before; uniform float shutter; uniform vec2 px; uniform float keep; varying float vE; varying vec3 vC; varying vec2 vQ; varying float vD;
        vec4 h4(float n) { return fract(sin(vec4(n, n + 1.7, n + 3.1, n + 5.3) * vec4(127.1, 311.7, 74.7, 269.5)) * 43758.5453); }
        vec4 r;
        vec3 flight(float age) {
          float drag = (1.0 - exp(-age * 2.0)) / 2.0, along = aB.z * (0.30 + 0.55 * r.y), side = (r.z - 0.5) * (4.0 + 7.0 * r.w), up = 0.7 + 7.8 * r.w * r.w * (0.4 + 0.6 * r.x), y = 0.02;
          float a = age, u = up; for (int i = 0; i < 3; i++) { float hop = u / 4.905; if (a < hop || i == 2) { y += max(0.0, u * a - 4.905 * a * a); break; } a -= hop; u *= 0.42; }
          vec2 f = aB.xy, l = vec2(f.y, -f.x); vec2 p = aA.xz + l * ((r.z - 0.5) * 0.7) - f * (1.0 + r.x * 0.7) + (f * along + l * side) * drag; return vec3(p.x, aA.y + y, p.y);
        }
        void main() {
          r = h4(aB.w); float age = aA.w - fract(aB.w * 0.618) * ${BUCKET.toFixed(5)}, life = 0.22 + 0.72 * r.x * r.x + 0.1 * r.w; vE = 1.0 - age / life;
          if (age < 0.0 || vE <= 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
          vec3 now = flight(age), old = flight(max(0.0, age - shutter * 1.6)); vec4 h = projectionMatrix * viewMatrix * vec4(now, 1.0), t = projectionMatrix * before * vec4(old, 1.0); vD = h.w;
          if (h.w < keep || t.w < keep) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
          vec2 a = h.xy / h.w, b = t.xy / t.w, d = (a - b) / px; float len = length(d); d = len > 0.01 ? d / len : vec2(1.0, 0.0);
          // Four millimetres of glowing metal, never thinner than the picture can show.
          float w = max(0.004 * projectionMatrix[1][1] / h.w / px.y, 0.85); vec2 at = mix(b - d * px * w, a + d * px * w, position.x) + vec2(-d.y, d.x) * position.y * w * px;
          vQ = vec2(position.x, position.y); vC = mix(vec3(1.0, 0.36, 0.07), vec3(1.0, 0.76, 0.40), smoothstep(0.1, 0.75, vE)); vE = pow(vE, 0.6) * (0.22 + 1.5 * r.y * r.y) * min(1.0, 7.0 / (len + 2.0)) ; gl_Position = vec4(at, 0.0, 1.0);
        }`,
      fragmentShader: `uniform sampler2D tShade; varying float vE; varying vec3 vC; varying vec2 vQ; varying float vD; void main(){ if (texelFetch(tShade, ivec2(gl_FragCoord.xy) / 2, 0).g < vD - 0.4) discard; float k = (1.0 - vQ.y * vQ.y) * vE; gl_FragColor = vec4(vC * k * 30.0, 0.0); }`,
      transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(g, this.m); mesh.frustumCulled = false; this.scene.add(mesh); this.scene.matrixWorldAutoUpdate = false;
  }
  /** Distance picture, picture size, the camera one shutter time ago. */
  bind(depth: THREE.Texture, width: number, height: number, before: THREE.Matrix4, shutter: number, keep: number) {
    const u = this.m.uniforms; u.tShade.value = depth; (u.px.value as THREE.Vector2).set(2 / width, 2 / height); (u.before.value as THREE.Matrix4).copy(before); u.shutter.value = shutter; u.keep.value = keep;
  }
  update(sampler: CarSampler, t: number, eye: THREE.Vector3, states: CarState[]) {
    // The race data names every shower; the rule from speed and bumps only helps where a race file has no list at all.
    let n = 0; const known = this.listed.has('sparks');
    for (let i = 0; i < states.length && n < MAX - 100; i++) {
      const now = states[i];
      const listed = this.listed.within('sparks', i, t - 3, t + 2, this.now);
      if (!now.visible || (!listed.length && (known || now.kph < 200)) || Math.hypot(now.x - eye.x, now.z - eye.z) > 650) continue;
      const first = Math.ceil((t - LIFE) / BUCKET), last = Math.floor(t / BUCKET);
      for (let k = first; k <= last; k++) {
        const born = k * BUCKET, kph = sampler.telemetry.value(i, 'speed', born); if (kph < 245 && !listed.length) continue;
        // The floor touches the road where it is bumpy: some places strike sparks from everybody, others only from one car.
        const d = sampler.telemetry.value(i, 'dist', born), bump = noise(d * 0.021, 5) * 0.55 + noise(d * 0.09, i + 3) * 0.45, power = clamp((kph - 245) / 70, 0, 1);
        const hit = clamp((bump - 0.52 + power * 0.06) * 5, 0, 1);
        // Showers named in the race data win over this rule.
        const count = Math.floor(listed.length ? TrackEffects.strength(listed, born) * 40 : hit * hit * power * 48); if (!count) continue;
        const s = sampler.read(i, born, this.st, false), fx = Math.sin(s.yaw), fz = Math.cos(s.yaw);
        for (let c = 0; c < count && n < MAX; c++, n++) {
          const o = n * 4; this.a[o] = s.x; this.a[o + 1] = s.y; this.a[o + 2] = s.z; this.a[o + 3] = t - born;
          this.b[o] = fx; this.b[o + 1] = fz; this.b[o + 2] = s.v; this.b[o + 3] = (k % 997) * 0.731 + i * 13.7 + c * 1.0137;
        }
      }
    }
    this.count = n; this.g.instanceCount = n;
    if (n) for (const name of ['aA', 'aB']) { const at = this.g.getAttribute(name) as THREE.InstancedBufferAttribute; at.clearUpdateRanges(); at.addUpdateRange(0, n * 4); at.needsUpdate = true; }
  }
}
