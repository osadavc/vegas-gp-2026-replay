import * as THREE from 'three';
import { patchMaterial } from '../render/shading';

/**
 * Real wheels blur at speed; a spinning mesh at 60 pictures a second only flickers. For every wheel this photographs the outer face once,
 * averages colour and depth round the axle, and lathes a smooth "already blurred" face that fades in over the spinning one.
 */
interface Profile { geometry: THREE.BufferGeometry; map: THREE.Texture; side: number }
const cache = new Map<string, Profile>();
const SIZE = 192, RINGS = 96;
/** Covers whose colour changes round the axle (the McLaren rainbow) stay readable as soft arcs in the race video (frames 60, 664, 772): averaged over about 110 degrees instead of the whole turn. */
const ARCS = /^mclaren\|/, STEPS = 64;

export function buildWheelBlur(renderer: THREE.WebGLRenderer, id: string, wheels: THREE.Object3D[], envMap: THREE.Texture): THREE.Mesh[] {
  const out: THREE.Mesh[] = [];
  for (const wheel of wheels) {
    try {
      const key = `${id}|${wheel.name}`;
      let p = cache.get(key);
      if (!p) { p = profile(renderer, wheel, ARCS.test(id)); cache.set(key, p); }
      const material = new THREE.MeshStandardMaterial({ map: p.map, roughness: 0.55, metalness: 0.1, transparent: true, opacity: 0, envMap, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
      patchMaterial(material, { car: true, key: 'blur' });
      const mesh = new THREE.Mesh(p.geometry, material);
      mesh.name = 'blur'; mesh.userData.arcs = ARCS.test(id); mesh.visible = false; mesh.receiveShadow = true; mesh.renderOrder = 2;
      out.push(mesh);
    } catch (e) { console.warn('wheel blur skipped', e); }
  }
  return out;
}

/** Flat materials are kept and refilled: throwing them away would compile their shaders again for every wheel. */
const pool = new Map<string, THREE.MeshBasicMaterial[]>();
/** Average round the axle, done on the graphics card: reading pixels back would stop the picture for a tenth of a second. */
const spin = new THREE.ShaderMaterial({
  uniforms: { t: { value: null }, side: { value: 1 }, arc: { value: 6.2831853 } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending,
  vertexShader: 'varying vec2 vR; void main(){ vR = uv; gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }',
  fragmentShader: `uniform sampler2D t; uniform float side, arc; varying vec2 vR; void main(){ vec4 s = vec4(0.0); for (int i = 0; i < 96; i++) { float a = vR.y * 6.2831853 + ((float(i) + 0.5) / 96.0 - 0.5) * arc; vec4 c = texture2D(t, vec2(-side * sin(a), cos(a)) * vR.x * 0.5 + 0.5); s += vec4(c.rgb * c.a, c.a); } gl_FragColor = vec4(s.rgb / max(s.a, 0.01), 1.0); }`,
});
const sheet = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), spin); sheet.frustumCulled = false;
const page = new THREE.Scene(); page.add(sheet);

const shapes = new Map<string, THREE.BufferGeometry>();
/** Mean depth of the outer face for every ring, from a small depth buffer drawn on the processor; the same for all tyres of one model. */
function shape(wheel: THREE.Object3D, face: number, side: number, radius: number): THREE.BufferGeometry {
  const N = 112, key: string[] = [], parts: { p: THREE.BufferAttribute | THREE.InterleavedBufferAttribute; i: THREE.BufferAttribute | null; m: THREE.Matrix4 }[] = [];
  wheel.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh || m.name === 'blur') return; key.push(m.geometry.uuid); parts.push({ p: m.geometry.getAttribute('position'), i: m.geometry.index, m: m.matrixWorld }); });
  const old = shapes.get(key.join()); if (old) return old;
  const z = new Float32Array(N * N).fill(-1e9), v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], q = N / 2 / radius;
  for (const { p, i, m } of parts) for (let k = 0, n = i ? i.count : p.count; k < n; k += 3) {
    for (let c = 0; c < 3; c++) { v[c].fromBufferAttribute(p, i ? i.getX(k + c) : k + c).applyMatrix4(m); v[c].set(v[c].z * q + N / 2, v[c].y * q + N / 2, v[c].x * side); }
    const [a, b, c] = v, det = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y); if (Math.abs(det) < 1e-6) continue;
    const x0 = Math.max(0, Math.floor(Math.min(a.x, b.x, c.x))), x1 = Math.min(N - 1, Math.ceil(Math.max(a.x, b.x, c.x))), y0 = Math.max(0, Math.floor(Math.min(a.y, b.y, c.y))), y1 = Math.min(N - 1, Math.ceil(Math.max(a.y, b.y, c.y)));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const px = x + 0.5, py = y + 0.5, s = ((px - a.x) * (c.y - a.y) - (c.x - a.x) * (py - a.y)) / det, t = ((b.x - a.x) * (py - a.y) - (px - a.x) * (b.y - a.y)) / det;
      if (s < 0 || t < 0 || s + t > 1) continue; const d = a.z + (b.z - a.z) * s + (c.z - a.z) * t; if (d > z[y * N + x]) z[y * N + x] = d;
    }
  }
  const sum = new Float32Array(RINGS), count = new Float32Array(RINGS), low = face * side - 0.22;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const d = z[y * N + x], k = Math.floor((Math.hypot(x + 0.5 - N / 2, y + 0.5 - N / 2) / (N / 2)) * RINGS); if (k < RINGS && d > low) { sum[k] += d; count[k]++; } }
  let last = face * side - 0.05; const depths = Array.from(sum, (d, k) => (count[k] ? (last = d / count[k]) : last)), points: THREE.Vector2[] = [];
  for (let k = 0; k < RINGS - 1; k++) { const mean = (depths[Math.max(0, k - 1)] + depths[k] * 2 + depths[Math.min(RINGS - 1, k + 1)]) / 4; points.push(new THREE.Vector2(((k + 0.5) / RINGS) * radius, side * (mean + 0.003))); }
  const g = lathe(points, radius, side); shapes.set(key.join(), g); return g;
}

function profile(renderer: THREE.WebGLRenderer, wheel: THREE.Object3D, arcs: boolean): Profile {
  const copy = wheel.clone(true);
  for (const o of [...copy.children]) if (o.name === 'blur') copy.remove(o);
  copy.position.set(0, 0, 0); copy.quaternion.identity(); copy.scale.set(1, 1, 1); copy.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(copy);
  const side = wheelSide(wheel);
  const radius = Math.max(box.max.y, -box.min.y, box.max.z, -box.min.z), face = side > 0 ? box.max.x : box.min.x, depth = 0.22;
  const geometry = shape(copy, face, side, radius);
  const scene = new THREE.Scene();
  const colour = new Map<THREE.Material, THREE.Material>(), used = new Map<string, number>();
  const flat = (m: THREE.Material) => {
    let b = colour.get(m); const s = m as THREE.MeshStandardMaterial;
    if (!b) {
      const kind = `${!!s.map}|${!!s.vertexColors}`, list = pool.get(kind) ?? [], n = used.get(kind) ?? 0; pool.set(kind, list); used.set(kind, n + 1);
      const f = (list[n] ??= new THREE.MeshBasicMaterial({ map: s.map ?? null, vertexColors: s.vertexColors, side: THREE.DoubleSide }));
      f.map = s.map ?? null; if (s.color) f.color.copy(s.color); else f.color.setScalar(1); if ((s.metalness ?? 0) > 0.6) f.color.multiplyScalar(0.55); b = f; colour.set(m, b);
    }
    return b;
  };
  copy.traverse((o) => { o.layers.mask = 1; o.visible = true; const m = o as THREE.Mesh; if (m.isMesh) { m.frustumCulled = false; m.material = Array.isArray(m.material) ? m.material.map(flat) : flat(m.material); } });
  scene.add(copy);
  const camera = new THREE.OrthographicCamera(-radius, radius, radius, -radius, 0.001, depth + 0.02);
  camera.position.set(face + side * 0.01, 0, 0); camera.up.set(0, 1, 0); camera.lookAt(0, 0, 0); camera.updateMatrixWorld();
  const photo = new THREE.WebGLRenderTarget(SIZE, SIZE, { type: THREE.HalfFloatType }), rings = new THREE.WebGLRenderTarget(RINGS, arcs ? STEPS : 1, { type: THREE.HalfFloatType, depthBuffer: false, wrapT: THREE.RepeatWrapping });
  const old = renderer.getRenderTarget(), alpha = renderer.getClearAlpha(), clear = renderer.getClearColor(new THREE.Color());
  const auto = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
  renderer.setRenderTarget(photo); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, camera);
  spin.uniforms.t.value = photo.texture; spin.uniforms.side.value = side; spin.uniforms.arc.value = arcs ? 1.92 : Math.PI * 2; renderer.setRenderTarget(rings); renderer.render(page, camera);
  renderer.setRenderTarget(old); renderer.setClearColor(clear, alpha); renderer.shadowMap.autoUpdate = auto;
  photo.dispose();
  return { geometry, map: rings.texture, side };
}

/** Outer side of a wheel: its world x sign inside the car. */
function wheelSide(wheel: THREE.Object3D) { return /L$/.test(wheel.name) ? 1 : -1; }

function lathe(points: THREE.Vector2[], radius: number, side: number) {
  const seg = 56, pos: number[] = [], uv: number[] = [], idx: number[] = [];
  points.forEach((p) => { for (let i = 0; i <= seg; i++) { const a = (i / seg) * Math.PI * 2; pos.push(p.y, Math.cos(a) * p.x, Math.sin(a) * p.x); uv.push(p.x / radius, i / seg); } });
  const row = seg + 1;
  for (let j = 0; j < points.length - 1; j++) for (let i = 0; i < seg; i++) { const a = j * row + i, b = a + row; if (side > 0) idx.push(a, b, a + 1, a + 1, b, b + 1); else idx.push(a, a + 1, b, a + 1, b + 1, b); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
