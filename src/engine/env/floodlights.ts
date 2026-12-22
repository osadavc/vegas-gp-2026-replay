import * as THREE from 'three';
import { trackPoint, type TrackMath } from '../core/track';
import { LAMPS, shared } from '../render/shading';
import { clamp, smooth } from '../core/math';

export interface Lamp { x: number; y: number; z: number; s: number; side: 'L' | 'R'; tx: number; tz: number; fx: number; fz: number; height: number; reach: number }

/** Sets the whole scale: floodlit asphalt (albedo 0.13) comes out at 0.20 scene-linear, the value everyone calibrates to. Checked with src/engine/dev/asphalt.mjs. */
const FLOOD = 1.7;

export const LAYER = { MAIN: 0, REFLECT: 1, SHADOW: 2, MIRROR: 3 } as const;

async function loadLamps(track: TrackMath): Promise<{ lamps: Lamp[]; real: boolean }> {
  const p = trackPoint();
  const make = (x: number, y: number, z: number, s: number, side: 'L' | 'R'): Lamp => {
    track.at(s, p);
    const sign = side === 'L' ? -1 : 1;
    const lateral = Math.abs((x - p.x) * p.lx + (z - p.z) * p.lz);
    return { x, y, z, s, side, tx: p.tx, tz: p.tz, fx: p.lx * sign, fz: p.lz * sign, height: Math.max(4, y - p.y), reach: clamp(lateral, 5, 22) };
  };
  try {
    const r = await fetch('/data/floodlights.json');
    if (r.ok && (r.headers.get('content-type') ?? '').includes('json')) {
      const { lights } = (await r.json()) as { lights: { x: number; y: number; z: number; s?: number; side?: 'L' | 'R' }[] };
      if (lights?.length) {
        return { real: true, lamps: lights.map((l) => { const at = track.locate(l.x, l.z); return make(l.x, l.y, l.z, l.s ?? at.s, l.side ?? (at.d > 0 ? 'L' : 'R')); }) };
      }
    }
  } catch { /* fall through to generated lamps */ }
  // Stand-in until the circuit delivers its own: one continuous string on a truss along the right-hand side, as in the footage.
  const lamps: Lamp[] = [], count = Math.round(track.length / 7), gap = track.length / count;
  for (let i = 0; i < count; i++) {
    const s = i * gap; track.at(s, p);
    const off = -(Math.min(p.wallR, p.wr + 6) + 1.6);
    lamps.push(make(p.x + p.lx * off, p.y + 11, p.z + p.lz * off, s, 'R'));
  }
  return { lamps, real: false };
}

const lobe = (l: Lamp, x: number, y: number, z: number) => {
  const dx = x - l.x, dy = y - l.y, dz = z - l.z, r2 = dx * dx + dy * dy + dz * dz, r = Math.sqrt(r2);
  const am = Math.hypot(l.reach, l.height);
  const cos = Math.max(0, (dx * l.fx * l.reach + dz * l.fz * l.reach - dy * l.height) / (r * am));
  return (cos * cos * Math.max(0, -dy)) / (r2 * r);
};

/** Owns the floodlights: the baked light field, the moving key lights and the reflection uniforms. */
export class Floodlights {
  lamps: Lamp[] = [];
  real = false;
  readonly group = new THREE.Group();
  private byS: Lamp[] = [];
  private keys: THREE.DirectionalLight[] = [];
  private fill: THREE.DirectionalLight;
  private hemi: THREE.HemisphereLight;
  private target: THREE.WebGLRenderTarget | null = null;

  constructor(private track: TrackMath, shadowSize: number) {
    for (let i = 0; i < 2; i++) {
      const light = new THREE.DirectionalLight(0xffffff, 1);
      light.castShadow = true;
      light.shadow.mapSize.set(shadowSize, shadowSize);
      const c = light.shadow.camera;
      c.left = c.bottom = -13; c.right = c.top = 13; c.near = 1; c.far = 60;
      c.layers.set(LAYER.SHADOW);
      light.shadow.bias = -0.0006; light.shadow.normalBias = 0.012; light.shadow.radius = shadowSize / 700;
      this.keys.push(light);
      this.group.add(light, light.target);
    }
    this.fill = new THREE.DirectionalLight(0xf2f5ff, 1);
    this.hemi = new THREE.HemisphereLight(0x8c8c90, 0x6a645c, 0.12);
    this.group.add(this.fill, this.fill.target, this.hemi);
    this.group.traverse((o) => { if ((o as THREE.Light).isLight) o.layers.enableAll(); });
  }

  async load() {
    const { lamps, real } = await loadLamps(this.track);
    this.lamps = lamps; this.real = real;
    this.byS = [...lamps].sort((a, b) => a.s - b.s);
  }

  /** Top-down irradiance map: rgb = light on the ground (1 = normal track level), a = light times ground height. */
  bake(renderer: THREE.WebGLRenderer) {
    const { track } = this, pad = 60;
    const x0 = track.min[0] - pad, z0 = track.min[1] - pad, w = track.max[0] - track.min[0] + pad * 2, d = track.max[1] - track.min[1] + pad * 2;
    const max = 2048, res = Math.max(w, d) / max;
    this.target?.dispose();
    this.target = new THREE.WebGLRenderTarget(Math.round(w / res), Math.round(d / res), { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    // Normalise so that the average on the centreline is 1.
    const p = trackPoint(); let sum = 0, n = 0;
    for (let s = 0; s < track.length; s += 37) {
      track.at(s, p);
      for (const l of this.lamps) if (Math.abs(l.x - p.x) < 80 && Math.abs(l.z - p.z) < 80) sum += lobe(l, p.x, p.y, p.z);
      n++;
    }
    const gain = n && sum ? n / sum : 1;
    shared.uLampI.value = gain * Math.PI * FLOOD;
    const quad = new THREE.InstancedBufferGeometry();
    quad.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1], 3));
    quad.setIndex([0, 2, 1, 0, 3, 2]);
    const a = new Float32Array(this.lamps.length * 4), b = new Float32Array(this.lamps.length * 4);
    this.lamps.forEach((l, i) => { a.set([l.x, l.y - l.height, l.z, l.height], i * 4); b.set([l.fx, l.fz, l.reach, 0], i * 4); });
    quad.setAttribute('aPos', new THREE.InstancedBufferAttribute(a, 4));
    quad.setAttribute('aAim', new THREE.InstancedBufferAttribute(b, 4));
    quad.instanceCount = this.lamps.length;
    const material = new THREE.ShaderMaterial({
      uniforms: { gain: { value: gain }, rect: { value: new THREE.Vector4(x0, z0, 1 / w, 1 / d) } },
      vertexShader: `attribute vec4 aPos; attribute vec4 aAim; uniform vec4 rect; varying vec2 vO; varying vec4 vAim; varying vec2 vH;
        void main(){ vO = position.xz * 70.0; vAim = aAim; vH = vec2(aPos.w, aPos.y); vec2 q = (aPos.xz + vO - rect.xy) * rect.zw; gl_Position = vec4(q * 2.0 - 1.0, 0.0, 1.0); }`,
      fragmentShader: `uniform float gain; varying vec2 vO; varying vec4 vAim; varying vec2 vH;
        void main(){ float h = vH.x; float r = sqrt(dot(vO, vO) + h * h); vec3 aim = normalize(vec3(vAim.x * vAim.z, -h, vAim.y * vAim.z));
          float c = max(0.0, dot(vec3(vO.x, -h, vO.y) / r, aim));
          float e = gain * c * c * h / (r * r * r) * smoothstep(70.0, 45.0, length(vO));
          gl_FragColor = vec4(vec3(e), e * vH.y); }`,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor,
      depthTest: false, depthWrite: false, side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(quad, material); mesh.frustumCulled = false;
    const scene = new THREE.Scene(); scene.add(mesh);
    const old = renderer.getRenderTarget(), clear = renderer.getClearColor(new THREE.Color()), alpha = renderer.getClearAlpha();
    renderer.setRenderTarget(this.target); renderer.setClearColor(0, 0); renderer.clear();
    renderer.render(scene, new THREE.OrthographicCamera());
    renderer.setRenderTarget(old); renderer.setClearColor(clear, alpha);
    quad.dispose(); material.dispose();
    shared.uLightField.value = this.target.texture;
    shared.uLightRect.value.set(x0, z0, 1 / w, 1 / d);
  }

  private near: { l: Lamp; w: number }[] = [];
  private sum = new Float64Array(8);
  private tp = trackPoint();

  /** Light the area round `x, z` (the subject). Pure function of position. */
  update(x: number, y: number, z: number, s: number, flicker = 1) {
    if (!this.byS.length) return;
    const near = this.near; near.length = 0;
    for (const l of this.byS) {
      const ds = Math.abs(this.track.delta(l.s, s));
      if (ds > 150) continue;
      const d = Math.hypot(l.x - x, l.z - z);
      if (d < 150) near.push({ l, w: d });
    }
    near.sort((a, b) => a.w - b.w);
    const edge = near.length > LAMPS ? near[LAMPS].w : 150;
    for (let i = 0; i < LAMPS; i++) {
      const pos = shared.uLampPos.value[i], dir = shared.uLampDir.value[i], item = near[i];
      if (!item) { pos.set(0, -1000, 0, 0); continue; }
      const { l, w } = item;
      pos.set(l.x, l.y, l.z, smooth(edge, edge * 0.75, w) * flicker);
      dir.set(l.tx, l.tz, l.fx, l.fz);
    }
    // Two shadow casters stand in for the whole string: with lamps on both sides one key each, otherwise the lamps ahead and the lamps behind.
    // Both are averages with smooth weights, so shadows swing past instead of popping from lamp to lamp.
    let left = 0, right = 0;
    for (const { l } of near) { const w = lobe(l, x, y, z); if (l.side === 'L') left += w; else right += w; }
    const both = smooth(0.12, 0.45, Math.min(left, right) / Math.max(1e-9, left, right)), sum = this.sum; sum.fill(0);
    for (const { l } of near) {
      const w = lobe(l, x, y, z), ahead = smooth(-14, 14, this.track.delta(s, l.s)), k = ahead + ((l.side === 'L' ? 1 : 0) - ahead) * both, r = Math.hypot(l.x - x, l.y - y, l.z - z);
      // The light vector: `w` is the light on flat ground, so the cosine comes out again. Otherwise the average leans overhead and upright surfaces stay dark.
      const cos = Math.max(0.06, (l.y - y) / r);
      for (let i = 0; i < 2; i++) { const e = w * (i ? 1 - k : k), q = e / cos, o = i * 4; sum[o] += (q * (l.x - x)) / r; sum[o + 1] += (q * (l.y - y)) / r; sum[o + 2] += (q * (l.z - z)) / r; sum[o + 3] += e; }
    }
    const total = sum[3] + sum[7]; let mx = 0, mz = 0;
    // Light on upright faces that look along the road, from the lamps ahead and from those behind. With lamps on both sides the two keys lose it: ahead and behind cancel out.
    this.track.at(s, this.tp); const { tx, tz } = this.tp; let front = 0, back = 0;
    for (const { l } of near) { const r = Math.hypot(l.x - x, l.y - y, l.z - z), e = (lobe(l, x, y, z) / Math.max(0.06, (l.y - y) / r)) * (((l.x - x) * tx + (l.z - z) * tz) / r); if (e > 0) front += e; else back -= e; }
    for (let i = 0; i < 2; i++) {
      const light = this.keys[i], o = i * 4, w = sum[o + 3];
      if (!(w > 1e-9)) { light.intensity = 0; continue; }
      const r = Math.hypot(sum[o], sum[o + 1], sum[o + 2]), dx = sum[o] / r, dy = Math.max(0.35, sum[o + 1] / r), dz = sum[o + 2] / r, along = ((dx * tx + dz * tz) * w) / dy; if (along > 0) front -= along; else back += along;
      light.target.position.set(x, y, z); light.position.set(x + dx * 30, y + dy * 30, z + dz * 30);
      light.intensity = ((Math.PI * 0.8 * FLOOD * w) / total / dy) * flicker; mx += (dx * w) / total; mz += (dz * w) / total;
    }
    const unit = total > 1e-9 ? (Math.PI * 0.8 * FLOOD * flicker) / total : 0; shared.uEnds.value.set(tx, tz, Math.max(0, front) * unit, Math.max(0, back) * unit);
    const h = Math.hypot(mx, mz) || 1;
    this.fill.target.position.set(x, y, z); this.fill.position.set(x - (mx / h) * 16, y + 24, z - (mz / h) * 16);
    this.fill.intensity = ((Math.PI * 0.2 * FLOOD) / 0.8) * flicker;
  }

  /**
   * Lamp faces only: the circuit model brings the towers and trusses. Size and tilt measured on daylight stills of the 2026 trusses
   * (walk_full_track 0364, 0412, 0556) against the known 3.57 m spacing: flat LED panels, about 0.42 x 0.55 m, 20 degrees off horizontal.
   */
  faces() {
    const material = new THREE.ShaderMaterial({
      name: 'M_Floodlight_live', side: THREE.DoubleSide, uniforms: { uHalfHeight: { value: 450 } },
      // Never smaller than about two pixels, with the light spread out accordingly, so far lamps stay a steady line instead of flickering.
      // The dark backs keep their real size: enlarged, they were a row of black squares over the road from the helicopter.
      vertexShader: `uniform float uHalfHeight; varying float vK; varying vec3 vN; varying vec3 vE;
        void main(){ vec4 c = modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); vec4 cv = viewMatrix * c;
          float px = 0.48 * projectionMatrix[1][1] * uHalfHeight / max(0.5, -cv.z), k = dot(mat3(modelMatrix) * mat3(instanceMatrix) * vec3(0.0, 0.0, 1.0), cameraPosition - c.xyz) > 0.0 ? max(1.0, 2.2 / px) : 1.0; vK = 1.0 / k;
          vec4 w = modelMatrix * instanceMatrix * vec4(position * k, 1.0); vN = mat3(modelMatrix) * mat3(instanceMatrix) * vec3(0.0, 0.0, 1.0); vE = cameraPosition - w.xyz;
          gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `varying float vK; varying vec3 vN; varying vec3 vE;
        void main(){ float f = dot(normalize(vN), normalize(vE)); vec3 c = f > 0.0 ? vec3(1.0, 0.985, 0.95) * 10.0 * (0.4 + 0.6 * f) * mix(vK * vK, vK, 0.5) : vec3(0.07); gl_FragColor = vec4(c, 1.0); }`,
    });
    const heads = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.42, 0.55), material, this.lamps.length), m = new THREE.Matrix4(), x = new THREE.Vector3(), y = new THREE.Vector3(), z = new THREE.Vector3(), tilt = 0.35;
    this.lamps.forEach((l, i) => { z.set(l.fx * Math.sin(tilt), -Math.cos(tilt), l.fz * Math.sin(tilt)); x.set(l.tx, 0, l.tz); y.crossVectors(z, x).normalize(); heads.setMatrixAt(i, m.makeBasis(x, y, z).setPosition(l.x, l.y, l.z)); });
    heads.onBeforeRender = (r) => { const t = r.getRenderTarget(); material.uniforms.uHalfHeight.value = (t ? t.height : r.domElement.height) / 2; material.uniformsNeedUpdate = true; };
    heads.name = 'lamp heads'; heads.frustumCulled = false; heads.matrixAutoUpdate = false; heads.layers.enable(LAYER.MIRROR); return heads;
  }

  /**
   * The glare round every lamp, one instanced draw. On the broadcast the heads are white points with a small halo from any trackside camera,
   * also from a little above them; straight above or behind only the housing shows. Point 0.3 m across, halo 1.5 m, both by eye from tsn 0660 and 0520.
   */
  glare() {
    const g = new THREE.InstancedBufferGeometry(), at = new Float32Array(this.lamps.length * 3), aim = new Float32Array(this.lamps.length * 2);
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.lamps.forEach((l, i) => { at.set([l.x, l.y, l.z], i * 3); aim.set([l.fx, l.fz], i * 2); });
    g.setAttribute('aAt', new THREE.InstancedBufferAttribute(at, 3)); g.setAttribute('aAim', new THREE.InstancedBufferAttribute(aim, 2)); g.instanceCount = this.lamps.length;
    const material = new THREE.ShaderMaterial({
      name: 'M_Floodlight_glare', transparent: true, depthWrite: false, uniforms: { uHalfHeight: { value: 450 } },
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      // Drawn half a metre in front of the lamp, so the housing and the truss do not cut it. At least 4 pixels, at most 26, and dimmer close by, so the onboard views stay clear.
      vertexShader: `attribute vec3 aAt; attribute vec2 aAim; uniform float uHalfHeight; varying vec2 vP; varying float vK; varying float vCore;
        void main(){ vec3 e = cameraPosition - aAt; float far = length(e); e /= far; float f = dot(vec3(aAim.x * 0.342, -0.94, aAim.y * 0.342), e);
          vec4 c = viewMatrix * vec4(aAt + e * min(0.55, far * 0.3), 1.0); float px = projectionMatrix[1][1] * uHalfHeight / max(0.5, -c.z), r = clamp(0.75 * px, 4.0, 26.0);
          vK = smoothstep(-0.36, 0.04, f) * smoothstep(3.0, 30.0, far) * exp(-far / 900.0) * min(1.0, 0.75 * px / r * 1.6); vCore = max(0.15 * px, 0.9) / r; vP = position.xy;
          if (vK < 0.01) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; } c.xy += position.xy * r / px; gl_Position = projectionMatrix * c; }`,
      fragmentShader: `varying vec2 vP; varying float vK; varying float vCore;
        void main(){ float d = length(vP); if (d > 1.0) discard; float edge = (1.0 - d) * (1.0 - d), point = exp(-d * d / (vCore * vCore)); gl_FragColor = vec4(vec3(1.0, 0.985, 0.95) * vK * (6.0 * point + 0.22 * edge), 0.0); }`,
    });
    const mesh = new THREE.Mesh(g, material); mesh.onBeforeRender = (r) => { const t = r.getRenderTarget(); material.uniforms.uHalfHeight.value = (t ? t.height : r.domElement.height) / 2; material.uniformsNeedUpdate = true; };
    mesh.name = 'lamp glare'; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 3; return mesh;
  }
}
