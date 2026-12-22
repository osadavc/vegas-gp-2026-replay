// Solves the helmet camera from research/video/stills/q2026_verstappen_helmet/0033.jpg and 0076.jpg (1280x720), one lens and one eye point, on the demo car. Car frame: +x left, +y up, +z ahead.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read('public/models/cars/demo_lod1.glb'), pts = {}; const mul = (m, p) => [m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12], m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13], m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]];
for (const n of doc.getRoot().listNodes()) { const mesh = n.getMesh(); if (!mesh) continue; const w = n.getWorldMatrix(), a = (pts[n.getName()] ??= []); for (const pr of mesh.listPrimitives()) { const p = pr.getAttribute('POSITION'), q = []; for (let i = 0; i < p.getCount(); i += 2) a.push(mul(w, p.getElement(i, q))); } }
const FL = pts.wheel_FL_mesh, FR = pts.wheel_FR_mesh, body = pts.body;
// Top of the bodywork on the centreline: the halo post stands on it.
for (const z of [0.7, 0.8, 0.9, 1.0, 1.1]) console.log('chassis top at z', z, Math.max(...body.filter((p) => Math.abs(p[0]) < 0.06 && Math.abs(p[2] - z) < 0.03).map((p) => p[1])).toFixed(3));
const proj = (c, p) => { const [x, y, z, yaw, pitch, roll, fov] = c, dx = p[0]-x, dy = p[1]-y, dz = p[2]-z, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  const f = dx*sy*cp + dy*sp + dz*cy*cp, r = -(dx*cy - dz*sy), u = -dx*sy*sp + dy*cp - dz*cy*sp, cr = Math.cos(roll), sr = Math.sin(roll); if (f < 0.05) return null;
  // Lens: a = 1 is a pinhole, towards 0 the picture scale follows the angle (action-camera wide angle).
  const X = (r*cr - u*sr)/f, Y = (u*cr + r*sr)/f, R = Math.hypot(X, Y) || 1e-9, A = c[7], R2 = Math.tan(A * Math.atan(R)) / A;
  const half = Math.tan(A * fov / 2) / A, K = 360 / half; return [640 + K * X * R2 / R, 360 - K * Y * R2 / R]; };
const ext = (c, a) => { let lo = 1e9, hi = -1e9, top = 1e9; for (const p of a) { const q = proj(c, p); if (!q) continue; lo = Math.min(lo, q[0]); hi = Math.max(hi, q[0]); top = Math.min(top, q[1]); } return { lo, hi, top }; };
// Silhouettes only need a few hundred points.
for (const a of [FL, FR]) { const k = Math.ceil(a.length / 500); a.splice(0, a.length, ...a.filter((_, i) => i % k === 0)); }
// Halo post and display on the model (src/engine/dev/halo.mjs). v: eye x y z | fov lens | yaw pitch roll of frame A | of frame B
const FOOT = [0, 0.688, 0.86], TOP = [0, 0.85, 0.70], DL = [0.05, 0.686, 0.585], DR = [-0.05, 0.686, 0.585];
const A = { vp: [695, 295], FLl: 95, FLt: 318, FRr: 1225, FRt: 285, foot: [553, 360], top: [530, 100], dl: [395, 425], dr: [580, 425] }, B = { vp: [660, 292], FLl: 130, FLt: 320, foot: [575, 365], top: [568, 135], dl: [415, 430], dr: [605, 430] };
const cost = (v, dbg) => { let e = 0; const add = (n, a, t, w = 1) => { if (dbg) console.log(n.padEnd(16), a.toFixed(0), 'real', t); e += w * Math.min(4e4, (a - t) ** 2); };
  for (const [F, o] of [[A, 5], [B, 8]]) { const c = [v[0], v[1], v[2], v[o], v[o + 1], v[o + 2], v[3], v[4]], P = (n, p, t, w) => { const q = proj(c, p); if (!q) { e += 1e5; return; } add(n + ' x', q[0], t[0], w); add(n + ' y', q[1], t[1], w); };
    P('horizon', [v[0], v[1], v[2] + 1e5], F.vp, 3); const l = ext(c, FL), r = ext(c, FR); add('FL left', l.lo, F.FLl, 0.5); add('FL top', l.top, F.FLt); if (F.FRr) { add('FR right', r.hi, F.FRr, 0.5); add('FR top', r.top, F.FRt); }
    P('post foot', FOOT, F.foot, 1.5); P('post top', TOP, F.top, 0.8); P('display L', DL, F.dl, 0.4); P('display R', DR, F.dr, 0.4); }
  return e + ((v[2] - 0.2) / 0.15) ** 2 * 80; };
let win = null; for (let seed = 0; seed < 6; seed++) { let b = [-0.08, 0.74, 0.2, 1.0, 0.7, 0.05, -0.08, 0.03, 0.02, -0.08, 0.02], be = cost(b); const st = [0.1, 0.06, 0.2, 0.4, 0.4, 0.1, 0.06, 0.05, 0.1, 0.06, 0.05];
  for (let i = 0; i < 6000; i++) { const k = Math.exp(-i / 1300), c = b.map((x, j) => (Math.random() < 0.45 ? x + (Math.random() - 0.5) * 2 * st[j] * k : x)); if (c[3] < 0.4 || c[3] > 2.6 || c[4] < 0.03 || c[4] > 1) continue; const e = cost(c); if (e < be) { be = e; b = c; } }
  const d = (x) => (x * 57.3).toFixed(1); console.log('eye', b.slice(0, 3).map((x) => x.toFixed(3)).join(' '), 'fov', d(b[3]), 'lens', b[4].toFixed(2), '| A', d(b[5]), d(b[6]), d(b[7]), '| B', d(b[8]), d(b[9]), d(b[10]), 'cost', be.toFixed(0)); if (!win || be < win[0]) win = [be, b]; }
cost(win[1], true);
