import * as THREE from 'three';
import type { CarPose } from '../../data/telemetry';
import type { CarSampler, CarState } from '../cars/state';
import { clamp, hash, noise, smooth } from '../core/math';
import type { RacingLine } from '../env/road';
import { TrackEffects } from '../core/effects';
import type { TrackEffect } from '../../types';
import { shared } from './shading';

const MAX = 420;
/** Ages in seconds at which the wake of a car is sampled: close together behind the car, wider later. */
const AGES = [0.05, 0.16, 0.32, 0.55, 0.85, 1.25, 1.75, 2.4, 3.2, 4.2];

/**
 * Dust and tyre smoke, drawn into the half-size air picture of the pipeline. Race footage (tsn_extended 90, 100, 790, 830): cars far down the road fade to pale grey,
 * but only behind other cars and only for a few seconds. So the dust hangs in each car's wake: thin from the side, thick when a long lens looks along the whole train.
 * Every puff is computed from the race time alone; seeking and rewinding show the same air.
 */
export class Smoke {
  readonly scene = new THREE.Scene();
  count = 0;
  private a = new Float32Array(MAX * 4); private b = new Float32Array(MAX * 4); private c = new Float32Array(MAX * 4);
  private g = new THREE.InstancedBufferGeometry(); private m: THREE.ShaderMaterial;
  private p: CarPose = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 };
  /** Strength of the dust, 1 = matched to the footage. */
  dust = 1.7;

  private listed: TrackEffects; private one: TrackEffect[] = []; private two: TrackEffect[] = [];
  constructor(private sampler: CarSampler, private line: RacingLine) {
    this.listed = new TrackEffects(sampler.race);
    this.g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); this.g.setIndex([0, 1, 2, 0, 2, 3]);
    this.g.setAttribute('aA', new THREE.InstancedBufferAttribute(this.a, 4).setUsage(THREE.DynamicDrawUsage));
    this.g.setAttribute('aB', new THREE.InstancedBufferAttribute(this.b, 4).setUsage(THREE.DynamicDrawUsage));
    this.g.setAttribute('aC', new THREE.InstancedBufferAttribute(this.c, 4).setUsage(THREE.DynamicDrawUsage));
    this.m = new THREE.ShaderMaterial({
      uniforms: { tShade: { value: null }, size: { value: new THREE.Vector2() }, uLightField: shared.uLightField, uLightRect: shared.uLightRect, uGrain: shared.uGrain },
      // aA = middle and radius, aB = long axis (half length along the road) and thickness per metre, aC = drift of the pattern x y, whiteness, hardness of the pattern.
      vertexShader: /* glsl */ `
        attribute vec4 aA; attribute vec4 aB; attribute vec4 aC; uniform sampler2D uLightField; uniform vec4 uLightRect;
        varying vec2 vQ; varying vec3 vL; varying vec3 vT; varying vec4 vP; varying vec2 vN;
        void main() {
          vec3 mid = (viewMatrix * vec4(aA.xyz, 1.0)).xyz, axis = (viewMatrix * vec4(aB.xyz, 0.0)).xyz; float r = aA.w, flatL = length(axis.xy);
          vec2 e = flatL > 1e-3 ? axis.xy / flatL : vec2(1.0, 0.0); float along = sqrt(r * r + flatL * flatL);
          vec3 q = mid + vec3(e * position.x * along + vec2(-e.y, e.x) * position.y * r * mix(0.62, 1.0, aC.z), 0.0) * 1.7;
          vQ = position.xy * 1.7;
          // How much of the cloud a straight look through its middle crosses.
          float deep = sqrt(r * r + axis.z * axis.z); vT = vec3(aB.w * deep * 1.77, -mid.z, deep);
          vec4 f = textureLod(uLightField, (aA.xz - uLightRect.xy) * uLightRect.zw, 0.0); float top = max(max(f.r, f.g), f.b);
          vL = f.rgb * pow(max(top, 0.02), -0.6) * mix(vec3(0.190, 0.186, 0.176), vec3(0.30, 0.30, 0.30), aC.z);
          vP = vec4(q, aC.w); vN = position.xy * vec2(along, r) * 0.055 + aC.xy;
          gl_Position = projectionMatrix * vec4(q, 1.0);
        }`,
      fragmentShader: /* glsl */ `
        uniform sampler2D tShade; uniform vec2 size; uniform sampler2D uGrain; varying vec2 vQ; varying vec3 vL; varying vec3 vT; varying vec4 vP; varying vec2 vN;
        void main() {
          float r2 = dot(vQ, vQ); if (r2 > 2.89) discard;
          float wall = texelFetch(tShade, ivec2(gl_FragCoord.xy), 0).g;
          // The part of the cloud in front of whatever stands there, and none right at the lens.
          float part = smoothstep(-1.0, 1.0, (wall - vT.y) / vT.z) * smoothstep(0.5, 5.0, vT.y);
          float n = texture2D(uGrain, vN).g * 0.65 + texture2D(uGrain, vN * 2.7 + 0.31).g * 0.35; n = mix(1.0, smoothstep(0.22, 0.72, n) * 1.7, vP.w);
          float t = vT.x * exp(-r2 * 1.55) * part * n; gl_FragColor = vec4(vL * t, t);
        }`,
      transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(this.g, this.m); mesh.frustumCulled = false; this.scene.add(mesh); this.scene.matrixWorldAutoUpdate = false;
  }

  /** The picture that holds the distance of every pixel; it changes size with the window. */
  bind(depth: THREE.Texture, width: number, height: number) { this.m.uniforms.tShade.value = depth; (this.m.uniforms.size.value as THREE.Vector2).set(width, height); }

  /** Turn 14 to 16, the hardest braking of the lap, is where the footage shows most dust (tsn_extended 90, 100, 830). */
  private brakingDust(dist: number) { const s = this.sampler.track.wrap(dist); return smooth(4780, 4950, s) * (1 - smooth(5350, 5480, s)); }

  private put(x: number, y: number, z: number, r: number, ax: number, az: number, thick: number, seedX: number, seedY: number, white: number, rough: number) {
    if (this.count >= MAX || thick < 1e-4) return; const o = this.count++ * 4;
    this.a[o] = x; this.a[o + 1] = y; this.a[o + 2] = z; this.a[o + 3] = r; this.b[o] = ax; this.b[o + 1] = 0; this.b[o + 2] = az; this.b[o + 3] = thick;
    this.c[o] = seedX; this.c[o + 1] = seedY; this.c[o + 2] = white; this.c[o + 3] = rough;
  }

  update(t: number, camera: THREE.PerspectiveCamera, states: CarState[], riding: number) {
    this.count = 0; const eye = camera.position, tel = this.sampler.telemetry, e = camera.matrixWorld.elements, fx = -e[8], fz = -e[10], n = states.length;
    // The track is dirtiest on the first laps and cleans itself where cars drive.
    const lap1 = 1 + 0.6 * clamp(1 - t / 240, 0, 1);
    for (let i = 0; i < n; i++) {
      const s = states[i]; if (!s.visible) continue;
      const dx = s.x - eye.x, dz = s.z - eye.z, away = Math.hypot(dx, dz); if (away > 750) continue;
      // Behind the lens and leaving: its dust may still be in the picture, so only clear misses are skipped.
      if (dx * fx + dz * fz < -260) continue;
      const haze = this.listed.within('dust', i, t - 5, t, this.one);
      if (s.kph > 90 && i !== riding) for (let k = 0; k < AGES.length; k++) {
        const age = AGES[k], p = this.sampler.pose(i, t - age, this.p), v = p.speed / 3.6; if (v < 20) continue;
        const gap = v * ((AGES[k + 1] ?? 5.4) - (AGES[k - 1] ?? 0)) * 0.36, d = tel.value(i, 'd', t - age), at = tel.value(i, 'dist', t - age);
        const off = Math.abs(d - this.line.at(at, this.line.d)), dirt = (0.45 + 0.9 * clamp((off - 1.2) / 3, 0, 1) + 0.6 * noise(at * 0.013, 9)) * (1 + 1.5 * this.brakingDust(at));
        const fade = Math.min(1, age / 0.25) * Math.exp(-age / 2.3), thick = 0.0052 * this.dust * lap1 * dirt * fade * clamp((v - 20) / 55, 0, 1) * (1 + 3.5 * TrackEffects.strength(haze, t - age));
        const r = 1.0 + 0.95 * Math.sqrt(age), sx = Math.sin(p.yaw), sz = Math.cos(p.yaw), sway = (noise(at * 0.05, i) - 0.5) * age * 0.7;
        this.put(p.x + sz * sway, p.y + 0.45 + 0.18 * age, p.z - sx * sway, r, sx * gap, sz * gap, thick, at * 0.021 + i * 0.37, i * 0.61 + age * 0.012, 0, 0.55);
      }
      this.tyres(i, t, i === riding);
    }
    this.g.instanceCount = this.count;
    if (this.count) for (const name of ['aA', 'aB', 'aC']) { const at = this.g.getAttribute(name) as THREE.InstancedBufferAttribute; at.clearUpdateRanges(); at.addUpdateRange(0, this.count * 4); at.needsUpdate = true; }
  }

  /** White smoke from spinning or locked tyres: at the start, out of the pit box, and now and then a front wheel in a hard stop. The data has no wheel speeds, so lock-ups are estimated. */
  private tyres(i: number, t: number, riding: boolean) {
    const tel = this.sampler.telemetry, STEP = 0.09, LIFE = 2.6, first = Math.ceil((t - LIFE) / STEP), last = Math.floor(t / STEP);
    const locks = this.listed.within('lockup', i, t - LIFE, t, this.one), slides = this.listed.within('smoke', i, t - LIFE, t, this.two), known = this.listed.has('lockup');
    for (let k = first; k <= last; k++) {
      const born = k * STEP, kph = tel.value(i, 'speed', born); if (kph > 330) continue;
      const age = t - born, gas = tel.value(i, 'throttle', born), brake = tel.value(i, 'brake', born); let power = 0, front = 0, wheels = 0;
      const lock = TrackEffects.strength(locks, born), slide = TrackEffects.strength(slides, born);
      if (lock > 0 || slide > 0) {
        // Bits: front left, front right, rear left, rear right.
        for (const e of lock > 0 ? locks : slides) if (born >= e.t && born <= e.tEnd) for (const w of e.wheels ?? (e.kind === 'lockup' ? ['FL', 'FR'] : ['RL', 'RR'])) wheels |= w === 'FL' ? 1 : w === 'FR' ? 2 : w === 'RL' ? 4 : 8;
        power = lock > 0 ? 0.25 + 0.75 * lock : 0.35 + 1.0 * slide;
      } else if (gas > 30 && kph < 95) { const push = (tel.value(i, 'speed', born + 0.25) - tel.value(i, 'speed', born - 0.25)) / 1.8; power = push > 5 ? clamp((95 - kph) / 60, 0, 1) * (Math.abs(born - 1.5) < 4 ? 1 : 0.6) * (0.55 + 0.45 * hash(i, k)) : 0; }
      else if (!known && brake > 50 && kph > 70 && kph < 290) {
        // One braking in about thirty: the same corner of the same lap always gives the same answer.
        const zone = Math.floor(tel.value(i, 'dist', born) / 400); if (hash(i, zone, 77) > 0.033) continue;
        const slow = (tel.value(i, 'speed', born - 0.2) - tel.value(i, 'speed', born + 0.2)) / 1.44; if (slow < 24) continue; power = 0.8 * clamp((slow - 24) / 12, 0, 1); front = hash(i, zone, 5) < 0.5 ? 1 : -1;
      }
      if (power < 0.05) continue;
      const p = this.sampler.pose(i, born, this.p), sx = Math.sin(p.yaw), sz = Math.cos(p.yaw), carried = (p.speed / 3.6) * 0.30 * (1 - Math.exp(-age * 1.4)) / 1.4, r = 0.28 + 0.95 * Math.sqrt(age), fade = Math.exp(-age / 0.8) * (1 - age / LIFE);
      if (!wheels) wheels = front ? (front > 0 ? 1 : 2) : 12;
      for (let w = 0; w < 4; w++) {
        if (!(wheels & (1 << w))) continue; const side = w % 2 ? -1 : 1, lz = w < 2 ? 1.55 : -1.95, lx = side * 0.78, x = p.x + sz * lx + sx * (lz + carried), z = p.z - sx * lx + sz * (lz + carried);
        this.put(x, p.y + 0.22 + 0.55 * age, z, r, sx * 0.4, sz * 0.4, 0.62 * power * fade / (0.5 + r), hash(i, k) * 7, side * 0.3 + age * 0.05, 1, 0.8);
      }
    }
  }
}
