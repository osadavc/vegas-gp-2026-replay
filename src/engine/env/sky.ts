import * as THREE from 'three';
import { HAZE_GLSL, shared } from '../render/shading';

const RAD = Math.PI / 180;
/** Low-precision Sun and Moon positions (Meeus, about 0.5 degree): enough to put the real Moon in the right part of the sky. */
export function moonAt(date: Date, lat = 36.115, lon = -115.17) {
  const d = date.getTime() / 86400000 - 10957.5; // days from J2000
  const e = 23.439 * RAD, sin = Math.sin, cos = Math.cos;
  const L = (218.316 + 13.176396 * d) * RAD, M = (134.963 + 13.064993 * d) * RAD, F = (93.272 + 13.22935 * d) * RAD, Ms = (357.529 + 0.98560028 * d) * RAD, D = (297.85 + 12.190749 * d) * RAD;
  const l = L + RAD * (6.289 * sin(M) - 1.274 * sin(M - 2 * D) + 0.658 * sin(2 * D) + 0.214 * sin(2 * M) - 0.186 * sin(Ms)), b = RAD * (5.128 * sin(F) + 0.28 * sin(M + F));
  const ls = (280.459 + 0.98564736 * d) * RAD + RAD * (1.915 * sin(Ms) + 0.02 * sin(2 * Ms));
  const eq = (lam: number, bet: number) => ({ ra: Math.atan2(sin(lam) * cos(e) - Math.tan(bet) * sin(e), cos(lam)), dec: Math.asin(sin(bet) * cos(e) + cos(bet) * sin(e) * sin(lam)) });
  const lst = ((280.46061837 + 360.98564736629 * d + lon) % 360) * RAD, phi = lat * RAD;
  const horiz = ({ ra, dec }: { ra: number; dec: number }) => {
    const H = lst - ra, alt = Math.asin(sin(phi) * sin(dec) + cos(phi) * cos(dec) * cos(H));
    const az = Math.atan2(-cos(dec) * sin(H), sin(dec) * cos(phi) - cos(dec) * sin(phi) * cos(H)); // from north, towards east
    return new THREE.Vector3(sin(az) * cos(alt), sin(alt), -cos(az) * cos(alt)); // +X east, -Z north
  };
  const moon = horiz(eq(l, b)), sun = horiz(eq(ls, 0));
  return { moon, sun, lit: (1 - moon.dot(sun)) / 2 };
}

export class Sky {
  readonly mesh: THREE.Mesh;
  private u = { moon: { value: new THREE.Vector3(0, 1, 0) }, sun: { value: new THREE.Vector3(0, -1, 0) }, moonOn: { value: 1 }, uHaze: shared.uHaze };
  constructor(private t0: Date) {
    const material = new THREE.ShaderMaterial({
      uniforms: this.u, side: THREE.BackSide, depthWrite: false, depthTest: false,
      vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.0); gl_Position = p; }',
      fragmentShader: /* glsl */ `
        varying vec3 vD; uniform vec3 moon; uniform vec3 sun; uniform float moonOn; ${HAZE_GLSL}
        float h13(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
        float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); }
        void main(){
          vec3 d = normalize(vD); float y = max(d.y, 0.0);
          vec3 c = horizonGlow(d);
          float cloud = smoothstep(0.52, 0.82, n3(vec3(d.xz / (y + 0.16) * 1.3, 3.0)) * 0.65 + n3(vec3(d.xz / (y + 0.16) * 3.6, 9.0)) * 0.35) * smoothstep(0.03, 0.25, y);
          c += vec3(0.0030, 0.0026, 0.0026) * cloud;
          vec3 q = floor(d * 260.0); float st = h13(q); c += vec3(0.9, 0.95, 1.1) * step(0.9988, st) * smoothstep(0.12, 0.5, y) * fract(st * 7919.0) * 0.012 * (1.0 - cloud);
          float a = acos(clamp(dot(d, moon), -1.0, 1.0)); const float R = 0.0062;
          if (moonOn > 0.5) {
            c += vec3(0.020, 0.021, 0.024) * exp(-a * 26.0) * (1.0 - 0.5 * cloud);
            if (a < R) {
              vec3 u = normalize(cross(vec3(0,1,0), moon)), v = cross(moon, u); vec2 p = vec2(dot(d, u), dot(d, v)) / R;
              vec3 n = normalize(u * p.x + v * p.y - moon * sqrt(max(0.0, 1.0 - dot(p, p))));
              float lit = smoothstep(-0.06, 0.12, dot(n, sun)); float sea = 0.72 + 0.28 * smoothstep(0.35, 0.65, n3(vec3(p * 2.4, 1.0)));
              c = mix(c, vec3(1.75, 1.7, 1.55) * lit * sea + 0.01, smoothstep(R, R * 0.94, a));
            }
          }
          // The desert ranges round the valley: a slightly darker edge under the glow.
          float az = atan(d.z, d.x); float ridge = 0.016 + 0.030 * n3(vec3(cos(az) * 3.0, sin(az) * 3.0, 1.0)) + 0.012 * n3(vec3(cos(az) * 11.0, sin(az) * 11.0, 4.0));
          c = mix(c, horizonGlow(vec3(d.x, 0.0, d.z)) * 0.55, smoothstep(ridge + 0.0015, ridge - 0.0015, d.y));
          gl_FragColor = vec4(c, 1.0);
        }`,
    });
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(60, 32, 20), material);
    this.mesh.frustumCulled = false; this.mesh.renderOrder = -10; this.mesh.name = 'sky'; this.mesh.layers.enableAll();
    this.update(0);
  }
  /** The Moon drifts about 20 degrees during the race. */
  update(t: number) {
    const { moon, sun } = moonAt(new Date(this.t0.getTime() + t * 1000));
    this.u.moon.value.copy(moon); this.u.sun.value.copy(sun); this.u.moonOn.value = moon.y > 0 ? 1 : 0;
  }
}
