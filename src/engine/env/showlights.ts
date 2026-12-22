import * as THREE from 'three';

/**
 * Every small light of the night in one draw: coloured lamp rows on stands and trusses, street lamps, aircraft warning lights, traffic, the light carpet of the valley.
 * File: public/models/env/city_lights.bin, written by blender/env/city/points.py. 16 bytes a light:
 *   int16 x, y, z (steps of 5 cm from (-150, 0, -750); 60 cm from the origin when bit 7 of mode is set), uint16 flux (log scale) | uint8 r, g, b, mode | uint8 radius (cm / 2), phase, yaw, extra
 * mode: 0 steady, 1 aircraft warning blink, 2 traffic (yaw = heading, extra = length of the run in 20 m), 3 slow swell, 4 lamp that looks along yaw, 5 as 4 and running in a wave, 6 street lamp that shines down.
 */
export class ShowLights {
  mesh: THREE.Points | null = null;
  private u = { uNow: { value: 0 }, uHalf: { value: 450 }, uAir: { value: 1 } };

  async load(url = '/models/env/city_lights.bin') {
    const r = await fetch(url); if (!r.ok || (r.headers.get('content-type') ?? '').includes('html')) return null;
    const raw = await r.arrayBuffer(), n = Math.floor(raw.byteLength / 16), i16 = new THREE.InterleavedBuffer(new Int16Array(raw), 8), u16 = new THREE.InterleavedBuffer(new Uint16Array(raw), 8), u8 = new THREE.InterleavedBuffer(new Uint8Array(raw), 16);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.InterleavedBufferAttribute(i16, 3, 0)); g.setAttribute('aFlux', new THREE.InterleavedBufferAttribute(u16, 1, 3, true));
    g.setAttribute('aTint', new THREE.InterleavedBufferAttribute(u8, 4, 8)); g.setAttribute('aExtra', new THREE.InterleavedBufferAttribute(u8, 4, 12)); g.setDrawRange(0, n);
    const material = new THREE.ShaderMaterial({
      name: 'M_ShowLights', transparent: true, depthWrite: false, uniforms: this.u,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      // Light is kept: a far lamp is drawn 2 to 2.4 pixels wide and as much dimmer as it is too large, so rows stay steady lines and nothing twinkles.
      vertexShader: /* glsl */ `
        attribute float aFlux; attribute vec4 aTint; attribute vec4 aExtra; uniform float uNow, uHalf, uAir; varying vec3 vC; varying float vCore;
        void main() {
          float far = step(127.5, aTint.w), mode = aTint.w - far * 128.0, phase = aExtra.y / 255.0, yaw = aExtra.z * 0.0246399, radius = aExtra.x * 0.02;
          vec3 p = far > 0.5 ? position * 0.6 : position * 0.05 + vec3(-150.0, 0.0, -750.0); float k = 1.0;
          if (mode > 1.5 && mode < 2.5) { float run = aExtra.w * 20.0; p += vec3(sin(yaw), 0.0, cos(yaw)) * (fract(phase + uNow * 14.0 / run) - 0.5) * run; }
          vec3 e = cameraPosition - p; float d = length(e); e /= d;
          // Head lamps are seen from the front, tail lamps from behind.
          if (mode > 1.5 && mode < 2.5) { float f = dot(vec2(sin(yaw), cos(yaw)), normalize(e.xz + 1e-4)); k = 0.12 + 0.88 * smoothstep(-0.1, 0.5, aTint.y > 90.0 ? f : -f); }
          if (mode > 0.5 && mode < 1.5) k = smoothstep(0.25, 0.6, sin((uNow * 0.62 + phase) * 6.2832)) * 0.95 + 0.05;
          if (mode > 2.5 && mode < 3.5) k = 0.62 + 0.38 * sin(uNow * 0.8 + phase * 6.2832);
          if (mode > 5.5) k = 1.0 - 0.80 * smoothstep(0.12, 0.75, e.y);
          else if (mode > 3.5) { float f = dot(vec2(sin(yaw), cos(yaw)), e.xz); k = 0.12 + 0.88 * smoothstep(-0.25, 0.5, f); if (mode > 4.5) k *= 0.45 + 0.55 * smoothstep(0.2, 0.8, 0.5 + 0.5 * sin(uNow * 2.1 - phase * 6.2832 * 3.0)); }
          vec4 c = viewMatrix * vec4(p + e * min(0.5, d * 0.25), 1.0); float px = projectionMatrix[1][1] * uHalf / max(0.5, -c.z), lamp = radius * px;
          // Total light in square pixels at unit brightness, then spread over the drawn point.
          float flux = (exp2(aFlux * 24.0 - 12.0)) * px * px * k * exp(-uAir * max(0.0, d - 200.0) / 7000.0), size = max(lamp, far > 0.5 ? 1.0 : 1.2), peak = flux / (size * size);
          // A lamp too bright for the picture grows a little instead, as on a real sensor. Close by it stays small, so onboard views stay clear.
          float grow = clamp(sqrt(peak / 6.0), 1.0, mode > 3.5 && mode < 5.5 ? clamp(3.0 - size * 0.05, 1.0, 3.0) : 1.7); size *= grow; peak = min(peak / (grow * grow), 7.0);
          float full = min(size * 2.2, 40.0); vCore = size / full; vC = aTint.rgb / 255.0 * peak; gl_PointSize = full * 2.0; gl_Position = projectionMatrix * c;
          if (peak < 0.012) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        }`,
      fragmentShader: /* glsl */ `
        varying vec3 vC; varying float vCore;
        void main() {
          float d = length(gl_PointCoord * 2.0 - 1.0); if (d > 1.0) discard; float q = d / vCore, point = exp(-q * q * 1.1), edge = (1.0 - d) * (1.0 - d);
          // The middle of a strong coloured lamp burns out towards white.
          float top = max(vC.r, max(vC.g, vC.b)); vec3 c = mix(vC, vec3(top), 0.10 * point * point * smoothstep(3.0, 7.0, top)); gl_FragColor = vec4(c * point + vC * 0.05 * edge, 0.0);
        }`,
    });
    const mesh = new THREE.Points(g, material); mesh.name = 'show lights'; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 3;
    mesh.onBeforeRender = (q) => { const t = q.getRenderTarget(); this.u.uHalf.value = (t ? t.height : q.domElement.height) / 2; material.uniformsNeedUpdate = true; };
    this.mesh = mesh; return mesh;
  }
  update(t: number) { this.u.uNow.value = t + 100; }
}
