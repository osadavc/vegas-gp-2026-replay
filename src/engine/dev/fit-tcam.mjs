// Solves the real T-cam / helmet camera (position, aim, lens) from measured silhouettes in broadcast stills, using the demo car's true-size geometry.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read('public/models/cars/demo_lod1.glb');
const pts = {}; const mul = (m, p) => [m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12], m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13], m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]];
for (const n of doc.getRoot().listNodes()) { const mesh = n.getMesh(); if (/^cam_/.test(n.getName())) console.log(n.getName(), n.getWorldTranslation().map((v) => +v.toFixed(3))); if (!mesh) continue; const w = n.getWorldMatrix(); const a = (pts[n.getName()] ??= []);
  for (const pr of mesh.listPrimitives()) { const p = pr.getAttribute('POSITION'), q = []; for (let i = 0; i < p.getCount(); i++) a.push(mul(w, p.getElement(i, q))); } }
const box = (a) => [0, 1, 2].map((k) => [Math.min(...a.map((p) => p[k])), Math.max(...a.map((p) => p[k]))].map((v) => +v.toFixed(3)));
for (const k in pts) if (/halo|wheel_F|mirror|tcam|nut_F/.test(k)) console.log(k, pts[k].length, JSON.stringify(box(pts[k])));
export { pts };
const tyre = (k) => pts[Object.keys(pts).find((n) => n.startsWith(k))];
const FL = tyre('wheel_FL'), FR = tyre('wheel_FR'), halo = pts.halo;
// camera: x,y,z (car frame, +x left), yaw (+ = left), pitch, fov (vertical), 1280x720
export const project = (c, p) => { const [x, y, z, yaw, pitch, fov] = c; const dx = p[0]-x, dy = p[1]-y, dz = p[2]-z; const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  const f = dx*sy*cp + dy*sp + dz*cy*cp, l = dx*cy - dz*sy, u = -dx*sy*sp + dy*cp - dz*cy*sp; const k = 360/Math.tan(fov/2); if (f < 0.02) return null; return [640 - k*l/f, 360 - k*u/f]; };
const ext = (c, a, f) => { let lo = 1e9, hi = -1e9, top = 1e9; for (const p of a) { if (f && !f(p)) continue; const q = project(c, p); if (!q) continue; if (q[0] < lo) lo = q[0]; if (q[0] > hi) hi = q[0]; if (q[1] < top) top = q[1]; } return { lo, hi, top }; };
const target = process.argv[2] ?? 't48';
const T = { t48: { vp: [605, 112], FL: [275, 455, 264], FR: [868, 1060, 265], haloTop: 296 }, a19: { vp: [635, 122], FL: [272, 462, 275], FR: [885, 1080, 272], haloTop: 298 } }[target];
const cost = (c) => { let e = 0; const a = (v, t, w = 1) => { e += w * (v - t) ** 2; };
  const vp = project(c, [c[0], c[1], c[2] + 1e5]); a(vp[0], T.vp[0], 1); a(vp[1], T.vp[1], 2);
  const l = ext(c, FL), r = ext(c, FR); a(l.lo, T.FL[0]); a(l.hi, T.FL[1]); a(l.top, T.FL[2]); a(r.lo, T.FR[0]); a(r.hi, T.FR[1]); a(r.top, T.FR[2]);
  const h = ext(c, halo, (p) => p[2] > 0.3); a(h.top, T.haloTop, 2);
  return e; };
let best = [0.15, 1.07, -0.05, -0.05, -0.33, 0.93], be = cost(best), step = [0.1, 0.05, 0.1, 0.05, 0.05, 0.1];
for (let i = 0; i < 6000; i++) { const k = Math.exp(-i / 1500); const c = best.map((v, j) => v + (Math.random() - 0.5) * 2 * step[j] * k); if (c[5] < 0.3 || c[5] > 2) continue; const e = cost(c); if (e < be) { be = e; best = c; } }
console.log('camera', best.map((v) => +v.toFixed(3)), 'yaw', (best[3]*57.3).toFixed(1), 'pitch', (best[4]*57.3).toFixed(1), 'vfov', (best[5]*57.3).toFixed(1), 'rms px', Math.sqrt(be / 11).toFixed(1));
console.log('FL', ext(best, FL), 'FR', ext(best, FR), 'halo', ext(best, halo, (p) => p[2] > 0.3));

// Second pass: is the halo in the right place? Camera set by tyres + vanishing point, halo free to slide, lift and widen.
const H = { t48: { top: 296, rows: [[350, 468, 1042], [420, 412, 1100], [500, 352, 1158]] }, a19: { top: 298, rows: [[350, 492, 1003], [420, 425, 1092], [500, 368, 1170]] } }[target];
const moved = (dz, dy, wx) => halo.filter((p) => p[2] > 0.3).map((p) => [p[0] * wx, p[1] + dy, p[2] + dz]);
const row = (c, a, y) => { let lo = 1e9, hi = -1e9; for (const p of a) { const q = project(c, p); if (q && Math.abs(q[1] - y) < 9) { lo = Math.min(lo, q[0]); hi = Math.max(hi, q[0]); } } return [lo, hi]; };
const cost2 = (v) => { const c = v.slice(0, 6), a = moved(v[6], v[7], v[8]); let e = 0; const add = (x, t, w = 1) => { e += w * Math.min(4e4, (x - t) ** 2); };
  const vp = project(c, [c[0], c[1], c[2] + 1e5]); add(vp[0], T.vp[0], 2); add(vp[1], T.vp[1], 3);
  const l = ext(c, FL), r = ext(c, FR); add(l.lo, T.FL[0]); add(l.hi, T.FL[1]); add(l.top, T.FL[2]); add(r.lo, T.FR[0]); add(r.hi, T.FR[1]); add(r.top, T.FR[2]);
  add(ext(c, a).top, H.top, 2); for (const [y, lo, hi] of H.rows) { const q = row(c, a, y); add(q[0], lo); add(q[1], hi); } return e; };
for (let seed = 0; seed < 4; seed++) {
  let b = [...best, 0, 0, 1], be2 = cost2(b); const st = [0.1, 0.08, 0.15, 0.04, 0.05, 0.12, 0.3, 0.08, 0.2];
  for (let i = 0; i < 6000; i++) { const k = Math.exp(-i / 1500); const c = b.map((v, j) => v + (Math.random() - 0.5) * 2 * st[j] * k); if (c[5] < 0.3 || c[8] < 0.7) continue; const e = cost2(c); if (e < be2) { be2 = e; b = c; } }
  const a = moved(b[6], b[7], b[8]); console.log('cam', b.slice(0, 3).map((v) => v.toFixed(3)).join(' '), 'yaw/pitch/fov', b.slice(3, 6).map((v) => (v * 57.3).toFixed(1)).join(' '), '| halo dz dy width', b.slice(6).map((v) => v.toFixed(3)).join(' '), 'front z', Math.max(...a.map((p) => p[2])).toFixed(2), 'top y', Math.max(...a.map((p) => p[1])).toFixed(3), 'half width', Math.max(...a.map((p) => p[0])).toFixed(3), 'rms', Math.sqrt(be2 / 18).toFixed(1));
}

// Mirrors: where do the housing ends sit, if they are at the demo's distance ahead?
if (target === 'a19') { const c = best, k = 360 / Math.tan(c[5] / 2); for (const [n, x, y] of [['left mirror outer', 92, 455], ['left mirror inner', 305, 435], ['right mirror inner', 1112, 420]]) for (const z of [0.5, 0.62, 0.75]) {
  const a = (640 - x) / k, b = (360 - y) / k, cp = Math.cos(c[4]), sp = Math.sin(c[4]), cy = Math.cos(c[3]), sy = Math.sin(c[3]);
  const d = [sy * cp + a * cy - b * sy * sp, sp + b * cp, cy * cp - a * sy - b * cy * sp], q = (z - c[2]) / d[2]; console.log(n, 'z', z, '-> x', (c[0] + d[0] * q).toFixed(3), 'y', (c[1] + d[1] * q).toFixed(3)); } }
