import * as THREE from 'three';

/**
 * The fireworks over the hotel roofs when the winner takes the chequered flag (race video 884 to 891 s). Everything follows from race time, so seeking and pausing just work.
 * One draw call of points: stars with short trails, rockets, roof mines, smoke lit by the bursts. Built the first time it is needed; hidden, and free, at every other moment.
 *   const f = new Fireworks(5258.7); group.add(f.mesh); f.update(t);   f.light = colour and strength of the flash right now, for the haze.
 */
type V3 = [number, number, number];
interface Site { a: V3; b: V3; n: number; high: number; size: number; every: number; colours: V3[] }
const PINK: V3 = [1, 0.42, 0.34], ORANGE: V3 = [1, 0.36, 0.05], GOLD: V3 = [1, 0.55, 0.16], GREEN: V3 = [0.12, 1, 0.22], RED: V3 = [1, 0.05, 0.04], WHITE: V3 = [1, 0.86, 0.72];
/** Roof lines (x, height, z in world metres): places from the map, seen in the video over the same roofs. */
const SITES: Site[] = [
  { a: [-603, 129, 14], b: [-606, 129, -134], n: 7, high: 112, size: 46, every: 1.5, colours: [ORANGE, GOLD, GOLD, RED] },          // Planet Hollywood
  { a: [-536, 110, -373], b: [-534, 110, -278], n: 7, high: 112, size: 46, every: 1.6, colours: [ORANGE, GOLD, GREEN, GOLD] },      // Paris
  { a: [-877, 196, -67], b: [-834, 196, -67], n: 2, high: 96, size: 40, every: 2.4, colours: [PINK, RED, PINK] },                    // Cosmopolitan
  { a: [-493, 70, -979], b: [-624, 70, -980], n: 5, high: 158, size: 74, every: 2.0, colours: [PINK, WHITE, ORANGE, RED] },           // LINQ
];
const LENGTH = 96;                         // seconds of show; the race data end 141 s after the flag

export class Fireworks {
  readonly mesh = new THREE.Points(new THREE.BufferGeometry(), new THREE.ShaderMaterial());
  readonly light = new THREE.Color(0, 0, 0);
  private u = { uT: { value: 0 }, uHalf: { value: 450 } };
  private bursts: { t: number; colour: V3; power: number; at: V3 }[] = [];
  private built = false;

  constructor(private start = 5258.7) { this.mesh.name = 'fireworks'; this.mesh.visible = false; this.mesh.frustumCulled = false; this.mesh.matrixAutoUpdate = false; this.mesh.renderOrder = 3; }

  /** Fills the buffers (about 50 ms): call it once while the page is still streaming, so nothing stutters at the flag. */
  prepare() { if (!this.built) this.build(); return this.mesh; }
  /** When (race time), where and how big: for the sound. */
  bangs() { this.prepare(); return this.bursts.map((b) => ({ t: this.start + b.t, x: b.at[0], y: b.at[1], z: b.at[2], power: b.power })); }
  update(t: number) {
    const now = t - this.start; this.light.setRGB(0, 0, 0);
    if (now < 0 || now > LENGTH + 30) { this.mesh.visible = false; return; }
    if (!this.built) this.build();
    this.mesh.visible = true; this.u.uT.value = now;
    for (const b of this.bursts) { const age = now - b.t; if (age > 0 && age < 2) { const k = b.power * Math.exp(-age * 2.4); this.light.r += b.colour[0] * k; this.light.g += b.colour[1] * k; this.light.b += b.colour[2] * k; } }
  }

  private build() {
    this.built = true; let seed = 20261121; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }, spread = (a: number, b: number) => a + (b - a) * rnd();
    const P: number[] = [], V: number[] = [], T: number[] = [], C: number[] = [];                          // origin; velocity; start, life, drag, kind; colour x flux (m2)
    const add = (p: V3, v: V3, t: number, life: number, drag: number, kind: number, c: V3, flux: number) => { P.push(...p); V.push(...v); T.push(t, life, drag, kind); C.push(c[0] * flux, c[1] * flux, c[2] * flux); };
    const star = (p: V3, v: V3, t: number, life: number, drag: number, kind: number, c: V3, flux: number, tail: number, gap: number) => { for (let j = 0; j < tail; j++) add(p, v, t + j * gap, life, drag, kind, c, flux * 0.66 ** j); };
    const ball = (): V3 => { const z = spread(-1, 1), a = spread(0, 6.2832), r = Math.sqrt(1 - z * z); return [r * Math.cos(a), z, r * Math.sin(a)]; };
    const smoke = (p: V3, t: number, c: V3, k: number) => add(p, [spread(1.5, 4), spread(1.5, 4), spread(-1.5, 1)], t, spread(16, 26), 0.02, 3, c, k);
    for (const s of SITES) {
      const at = (f: number): V3 => [s.a[0] + (s.b[0] - s.a[0]) * f, s.a[1], s.a[2] + (s.b[2] - s.a[2]) * f];
      for (let t = 0.1, n = 0; t < LENGTH; n++, t += n < 3 ? 0.25 : s.every * spread(0.6, 1.4) * (t < 22 ? 0.75 : t < 70 ? 1.9 : 0.9)) {
        const p = at(rnd()), c = s.colours[Math.floor(rnd() * s.colours.length)], up = s.high * spread(0.8, 1.2), q: V3 = [p[0] + spread(-14, 14), p[1] + up, p[2] + spread(-14, 14)], kind = rnd(), size = s.size * spread(0.75, 1.2), boom = t + 1.5;
        for (let j = 0; j < 9; j++) add(p, [(q[0] - p[0]) * 1.27, up * 1.27, (q[2] - p[2]) * 1.27], t + j * 0.045, 1.5, 0.9, 4, GOLD, 9 * 0.72 ** j);             // the rocket and its tail
        if (kind < 0.45) for (let i = 0; i < 130; i++) { const d = ball(), v = size * 1.7 * spread(0.9, 1.06); star(q, [d[0] * v, d[1] * v, d[2] * v], boom, spread(1.9, 2.7), 1.7, 0, c, 60, 5, 0.06); }
        else if (kind < 0.75) for (let i = 0; i < 26; i++) { const d = ball(), v = size * 1.05 * spread(0.8, 1.15); star(q, [d[0] * v, Math.abs(d[1]) * v * 0.9 + 6, d[2] * v], boom, spread(2.8, 3.8), 0.75, 1, GOLD, 40, 9, 0.075); }
        else for (let i = 0; i < 80; i++) { const d = ball(), v = size * 1.5 * spread(0.35, 1); star(q, [d[0] * v, d[1] * v, d[2] * v], boom, spread(1.9, 3), 1.5, 2, i % 3 ? c : GREEN, 34, 1, 0.05); }
        this.bursts.push({ t: boom, colour: c, power: size / 60, at: q });
        smoke(q, boom + 0.2, c, 0.16); smoke([q[0] + 9, q[1] - 22, q[2] - 7], boom + 0.5, c, 0.14); smoke([p[0], p[1] + up * 0.35, p[2]], boom, RED, 0.10);
      }
      // Mines from the roof itself: a row of red flares, and smoke that stays red while they burn
      for (let t = 0.2; t < LENGTH; t += t < 22 ? 2.6 : 6.5) for (let k = 0; k < s.n; k++) {
        const p = at(s.n > 1 ? k / (s.n - 1) : 0.5), t0 = t + k * 0.09;
        for (let i = 0; i < 9; i++) { const a = spread(0, 6.2832), w = spread(1, 9), v = spread(24, 52); star(p, [Math.cos(a) * w, v, Math.sin(a) * w], t0, spread(1.1, 2.1), 0.9, 1, rnd() < 0.7 ? RED : WHITE, 34, 4, 0.05); }
        if (k % 2 === 0) smoke([p[0] + spread(-6, 6), p[1] + 8, p[2] + spread(-6, 6)], t0 + 0.3, [1, 0.10, 0.06], 0.42);
      }
    }
    const g = this.mesh.geometry, f = (name: string, a: number[], n: number) => g.setAttribute(name, new THREE.BufferAttribute(new Float32Array(a), n)); f('position', P, 3); f('aV', V, 3); f('aT', T, 4); f('aC', C, 3);
    this.mesh.material = new THREE.ShaderMaterial({
      name: 'M_Fireworks', transparent: true, depthWrite: false, uniforms: this.u, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      vertexShader: /* glsl */ `
        attribute vec3 aV; attribute vec4 aT; attribute vec3 aC; uniform float uT, uHalf; varying vec3 vC; varying float vCore, vSoft;
        void main() {
          float age = uT - aT.x, life = aT.y, drag = aT.z, kind = aT.w; vC = vec3(0.0); vCore = 1.0; vSoft = 0.0; gl_PointSize = 1.0; gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
          if (age < 0.0 || age > life) return;
          float go = (1.0 - exp(-drag * age)) / drag, fall = kind > 3.5 ? 0.0 : kind > 2.5 ? 0.0 : 9.8 / drag * (age - go), left = 1.0 - age / life; vec4 c = viewMatrix * vec4(position + aV * go - vec3(0.0, fall, 0.0), 1.0); if (c.z > -1.0) return;
          float px = projectionMatrix[1][1] * uHalf / -c.z;
          if (kind > 2.5 && kind < 3.5) {                                        // smoke: lit by the burst for two seconds, then only by the city below
            float r = 9.0 + 26.0 * (1.0 - exp(-age * 0.16)); gl_PointSize = clamp(r * px * 2.0, 2.0, 320.0); vC = (aC * (exp(-age * 0.75) + 0.10) + vec3(0.0075, 0.006, 0.0058)) * smoothstep(0.0, 0.7, age) * smoothstep(0.0, 0.5, left); vSoft = 1.0;
          } else {
            float k = kind < 0.5 ? pow(left, 1.3) : kind < 1.5 ? left * left : kind < 2.5 ? left * (0.25 + 0.75 * step(0.45, fract(sin(dot(aV.xy, vec2(12.9, 78.2)) + floor(uT * 13.0)) * 437.5))) : 1.0;
            float flux = px * px * k, size = max(0.16 * px, 1.25), top = max(aC.r, max(aC.g, aC.b)) * flux / (size * size), grow = clamp(sqrt(top / 9.0), 1.0, 2.2); size *= grow; float cut = min(1.0, 9.0 * size * size / max(1e-6, max(aC.r, max(aC.g, aC.b)) * flux));
            vC = aC * flux / (size * size) * cut; float full = min(size * 2.2, 40.0); vCore = size / full; gl_PointSize = full * 2.0; if (max(vC.r, vC.g) < 0.012) return;
          }
          gl_Position = projectionMatrix * c;
        }`,
      fragmentShader: /* glsl */ `
        varying vec3 vC; varying float vCore, vSoft;
        void main() {
          float d = length(gl_PointCoord * 2.0 - 1.0); if (d > 1.0) discard; float e = 1.0 - d * d, q = d / vCore; gl_FragColor = vec4(vC * (vSoft > 0.5 ? e * e : exp(-q * q * 1.1)), 0.0);
        }`,
    });
    this.mesh.onBeforeRender = (q) => { const t = q.getRenderTarget(); this.u.uHalf.value = (t ? t.height : q.domElement.height) / 2; (this.mesh.material as THREE.ShaderMaterial).uniformsNeedUpdate = true; };
  }
}
