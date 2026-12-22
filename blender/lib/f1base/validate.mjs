#!/usr/bin/env node
// Contract check for one car. node blender/lib/f1base/validate.mjs <team> [--dir <folder>, default blender/cars/<team>/out] [--draft]
// Exit code 1 on any breach. --draft turns missing textures into warnings.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';
import path from 'node:path';

const argv = process.argv.slice(2), team = argv.find((a) => !a.startsWith('--')), draft = argv.includes('--draft');
const dir = argv.includes('--dir') ? argv[argv.indexOf('--dir') + 1] : team === 'demo' ? 'public/models/cars' : `blender/cars/${team}/out`;
const errors = [], warns = [], fail = (m) => errors.push(m), warn = (m) => warns.push(m), need = (c, m) => { if (!c) fail(m); return c; };
const BUDGET = [[220e3, 10e6], [40e3, 2.5e6], [6e3, 500e3]];
const ALL = ['body', 'halo', 'steer_FL', 'steer_FR', 'wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR', 'fw_flap_L', 'fw_flap_R', 'rw_flap', 'cam_cockpit', 'cam_tcam', 'cam_nose', 'cam_rear', 'cam_visor', 'tcam_housing'];
const LOD0 = ['steering_wheel', 'wheel_display', 'driver', 'driver_helmet', 'mirror_L', 'mirror_R', 'cockpit', 'shift_lights', 'grip_L', 'grip_R', 'upperarm_L', 'upperarm_R', 'forearm_L', 'forearm_R'];
const MATS = ['M_Livery', 'M_TCam', 'M_TyreWall', 'M_TyreTread', 'M_RainLight'], MATS0 = ['M_Helmet', 'M_BrakeDisc', 'M_Display'];

const sub = (a, b) => a.map((x, i) => x - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(...a);
const xf = (m, p) => [0, 1, 2].map((i) => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]);
const axis = (m, i) => { const v = [m[4 * i], m[4 * i + 1], m[4 * i + 2]], l = len(v); return v.map((x) => x / l); };
const points = (node, local) => { const out = [], base = node.getWorldMatrix(); node.traverse((n) => { const me = n.getMesh(); if (!me) return; const m = n.getWorldMatrix(); for (const p of me.listPrimitives()) { const a = p.getAttribute('POSITION'), v = [0, 0, 0]; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); const w = xf(m, v); out.push(local ? toLocal(base, w) : w); } } }); return out; };
// section of a node with the vertical plane car X = x (world space)
const slice = (node, x) => { const out = []; node.traverse((n) => { const me = n.getMesh(); if (!me) return; const m = n.getWorldMatrix(); for (const p of me.listPrimitives()) { const a = p.getAttribute('POSITION'), ix = p.getIndices(), N = (ix ?? a).getCount(), V = []; for (let i = 0; i < a.getCount(); i++) V.push(xf(m, a.getElement(i, []))); for (let i = 0; i < N; i += 3) for (let k = 0; k < 3; k++) { const u = V[ix ? ix.getScalar(i + k) : i + k], w = V[ix ? ix.getScalar(i + (k + 1) % 3) : i + (k + 1) % 3]; if ((u[0] - x) * (w[0] - x) < 0) { const t = (x - u[0]) / (w[0] - u[0]); out.push(u.map((c, j) => c + (w[j] - c) * t)); } } } }); return out; };
const uvRange = (p) => { const u = p.getAttribute('TEXCOORD_0'), ix = p.getIndices(), n = (ix ?? u).getCount(), v = []; let a = 1e9, b = -1e9; for (let i = 0; i < n; i++) { u.getElement(ix ? ix.getScalar(i) : i, v); a = Math.min(a, v[0], v[1]); b = Math.max(b, v[0], v[1]); } return [a, b]; };
const toLocal = (m, w) => { const d = sub(w, [m[12], m[13], m[14]]); return [dot(d, axis(m, 0)), dot(d, axis(m, 1)), dot(d, axis(m, 2))]; };
const bbox = (ps) => [0, 1, 2].map((i) => { let a = 1e9, b = -1e9; for (const p of ps) { a = Math.min(a, p[i]); b = Math.max(b, p[i]); } return [a, b]; });

function checkFlap(node, tag) {
  const name = node.getName(), ex = node.getExtras(), m = node.getWorldMatrix(), p = points(node, true);
  for (const k of ['closedDeg', 'openDeg']) need(typeof ex[k] === 'number' && Number.isFinite(ex[k]), `${tag} ${name}: extras.${k} missing or not a number`);
  need(ex.closedDeg !== ex.openDeg, `${tag} ${name}: closedDeg equals openDeg`);
  if (!need(p.length, `${tag} ${name}: no geometry`)) return;
  // the hinge must run along the element: slice by local x, the section must keep a constant offset from the axis over the span
  const b = bbox(p), span = b[0][1] - b[0][0], ext = [b[1][1] - b[1][0], b[2][1] - b[2][0]], n = 6, secs = [];
  need(span > .3 && span > Math.max(...ext), `${tag} ${name}: local X is not the long axis of the flap (span ${span.toFixed(2)} m, depth ${Math.max(...ext).toFixed(2)} m)`);
  const X = axis(m, 0), o = [m[12], m[13], m[14]], W = bbox(points(node, false))[0];
  for (let i = 0; i < n; i++) { const x = W[0] + (W[1] - W[0]) * (i + .5) / n + .0013, q = slice(node, x); /* 1.3 mm off the even spacing: a plane that runs exactly through a column of vertices loses most of the section */ if (q.length < 6) continue; const s = bbox(q), t = (x - o[0]) / X[0], y = o[1] + X[1] * t, z = o[2] + X[2] * t; secs.push([x, s[2][1] - z, Math.max(s[1][0] - y, y - s[1][1], s[2][0] - z, z - s[2][1], 0)]); }
  if (secs.length >= 3) {
    const xm = secs.reduce((s, v) => s + v[0], 0) / secs.length, zm = secs.reduce((s, v) => s + v[1], 0) / secs.length; const slope = secs.reduce((s, v) => s + (v[0] - xm) * (v[1] - zm), 0) / secs.reduce((s, v) => s + (v[0] - xm) ** 2, 0);
    need(Math.abs(slope) < .16, `${tag} ${name}: local X is not on the hinge line, the leading edge drifts ${(slope * 100).toFixed(0)}% along it (limit 16%)`);
    const off = Math.max(...secs.map((v) => v[2])); need(off < .06, `${tag} ${name}: hinge axis is ${(off * 1000).toFixed(0)} mm outside the flap section`);
  }
  need(X[0] > .6, `${tag} ${name}: local X must point to the car's left (+X), got ${X.map((v) => v.toFixed(2))}`);
  const h = (deg) => { const c = Math.cos(deg * Math.PI / 180), s = Math.sin(deg * Math.PI / 180), y = p.map((v) => v[1] * c - v[2] * s); return Math.max(...y) - Math.min(...y); };
  if (Math.abs(ex.openDeg) < 120 && h(ex.openDeg) >= h(ex.closedDeg)) fail(`${tag} ${name}: opening does not reduce the frontal height, openDeg has the wrong sign`);
  return { X, pos: [m[12], m[13], m[14]], ex };
}

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }); await MeshoptDecoder.ready;
const jf = path.join(dir, `${team}.json`); if (!fs.existsSync(jf)) { console.error(`missing ${jf}`); process.exit(1); }
const M = JSON.parse(fs.readFileSync(jf)); need(M.team === team, 'manifest: team'); need(M.lods?.length === 3, 'manifest: three lods'); let hinge0;
for (const k of ['wheelbase', 'length', 'width', 'height', 'tyreRadiusFront', 'tyreRadiusRear']) need(M[k] > 0, `manifest: ${k}`);
need(M.wheelbase <= 3.4001, `wheelbase ${M.wheelbase} m is over the 3.400 m limit`); need(M.width <= 1.93, `width ${M.width} m: the 1.900 m limit excludes tyres, but tyres reach 1.90 to 1.92 at most`); need(M.wheelbase > 3.0, 'wheelbase looks wrong (units are metres)');
for (let l = 0; l < 3; l++) {
  const f = path.join(dir, `${team}_lod${l}.glb`), tag = `lod${l}`; if (!need(fs.existsSync(f), `${tag}: file missing`)) continue;
  const size = fs.statSync(f).size, doc = await io.read(f), root = doc.getRoot(), nodes = new Map(root.listNodes().map((n) => [n.getName(), n])), scene = root.listScenes()[0]; let tris = 0;
  scene.traverse((n) => { for (const p of n.getMesh()?.listPrimitives() ?? []) tris += (p.getIndices() ?? p.getAttribute('POSITION')).getCount() / 3; });
  need(tris <= BUDGET[l][0], `${tag}: ${tris} triangles, budget ${BUDGET[l][0]}`); need(size <= BUDGET[l][1], `${tag}: ${(size / 1e6).toFixed(2)} MB, budget ${BUDGET[l][1] / 1e6}`);
  for (const n of [...ALL, ...(l ? [] : LOD0)]) need(nodes.has(n), `${tag}: node ${n} missing`);
  const mats = new Set(root.listMaterials().map((m) => m.getName())); for (const n of [...MATS, ...(l ? [] : MATS0)]) need(mats.has(n), `${tag}: material ${n} missing`);
  for (const m of root.listMaterials()) if (/\.\d{3}$/.test(m.getName())) fail(`${tag}: duplicate material ${m.getName()}`);
  const at = (n) => { const m = nodes.get(n)?.getWorldMatrix(); return m && [m[12], m[13], m[14]]; };
  const R = [M.tyreRadiusFront, M.tyreRadiusRear], half = M.wheelbase / 2;
  for (const [n, z, r, s] of [['wheel_FL', half, R[0], 1], ['wheel_FR', half, R[0], -1], ['wheel_RL', -half, R[1], 1], ['wheel_RR', -half, R[1], -1]]) {
    const p = at(n); if (!p) continue; need(Math.abs(p[2] - z) < .004 && Math.abs(p[1] - r) < .006 && p[0] * s > .6, `${tag} ${n}: pivot ${p.map((v) => v.toFixed(3))}, expected z ${z.toFixed(3)}, y ${r}, x side ${s}`);
    const b = bbox(points(nodes.get(n), true)); need(Math.abs(b[1][1] - r) < .012 && Math.abs(b[1][0] + r) < .012, `${tag} ${n}: tyre radius ${b[1].map((v) => v.toFixed(3))} does not match ${r}, or it is not centred on its axle`); need(b[0][1] - b[0][0] > .25 && b[0][1] - b[0][0] < .5, `${tag} ${n}: axle must be local X`);
    if (n.startsWith('wheel_F')) need(nodes.get(n).getParentNode()?.getName() === 'steer_' + n.slice(6), `${tag} ${n}: must be a child of steer_${n.slice(6)}`);
  }
  const fl = {}; for (const n of ['fw_flap_L', 'fw_flap_R', 'rw_flap']) if (nodes.has(n)) fl[n] = checkFlap(nodes.get(n), tag);
  if (fl.fw_flap_L && fl.fw_flap_R) { const a = fl.fw_flap_L, b = fl.fw_flap_R; need(Math.abs(a.pos[0] + b.pos[0]) < .003 && a.X[0] * b.X[0] > 0 && Math.abs(a.X[2] + b.X[2]) < .01, `${tag}: front flaps are not mirror images`); need(a.ex.openDeg === b.ex.openDeg, `${tag}: front flaps need the same openDeg`); }
  if (!l) hinge0 = fl; else for (const n in fl) if (hinge0?.[n] && fl[n]) need(len(sub(fl[n].pos, hinge0[n].pos)) < .002 && fl[n].ex.openDeg === hinge0[n].ex.openDeg, `${tag} ${n}: hinge differs from lod0`);
  const all = []; for (const c of scene.listChildren()) for (const q of points(c)) all.push(q); const b = bbox(all);
  need(b[1][0] > -.012, `${tag}: lowest point ${b[1][0].toFixed(3)} m is under the ground`); need(Math.abs(b[2][1] - b[2][0] - M.length) < .06, `${tag}: length ${(b[2][1] - b[2][0]).toFixed(3)} m, manifest says ${M.length}`); need(b[0][1] - b[0][0] < 1.94, `${tag}: width ${(b[0][1] - b[0][0]).toFixed(3)} m`);
  for (const me of root.listMeshes()) for (const p of me.listPrimitives()) { if (!p.getAttribute('NORMAL')) fail(`${tag}: ${me.getName()} has no normals`); const uv = p.getAttribute('TEXCOORD_0'); if (!uv) fail(`${tag}: ${me.getName()} has no UVs`); else if (p.getMaterial()?.getName() === 'M_Livery') { const [lo, hi] = uvRange(p); need(lo > -.001 && hi < 1.001, `${tag}: ${me.getName()} livery UVs leave 0..1`); } }
  if (!l) {
    const e = at('cam_cockpit'); if (e) need(Math.abs(e[0]) < .02 && e[1] > .62 && e[1] < .95, `lod0 cam_cockpit at ${e.map((v) => v.toFixed(2))} is not a driver's eye position`);
    const w = nodes.get('steering_wheel'); if (w) { const q = points(w, true), bb = bbox(q); need(bb[0][1] - bb[0][0] > .2 && bb[2][1] - bb[2][0] < .16, 'lod0 steering_wheel: local Z must be the rotation axis'); }
    const d = nodes.get('wheel_display'); if (d) { need(d.getParentNode()?.getName() === 'steering_wheel', 'lod0 wheel_display must be a child of steering_wheel'); const uv = d.getMesh()?.listPrimitives()[0]?.getAttribute('TEXCOORD_0'); if (uv) { const lo = uv.getMinNormalized([]), hi = uv.getMaxNormalized([]); need(lo[0] < .01 && lo[1] < .01 && hi[0] > .99 && hi[1] > .99, 'lod0 wheel_display UV must span 0..1'); } }
  }
  console.log(`${tag}: ${tris} tris, ${(size / 1e6).toFixed(2)} MB, ${nodes.size} nodes, ${mats.size} materials`);
}
for (const [n, d] of Object.entries(M.drivers ?? {})) for (const [k, want] of [['livery', 4096], ['liverySmall', 1024], ['helmet', 0]]) {
  if (!d[k]) { if (k !== 'helmet') fail(`driver ${n}: ${k} not set`); continue; }
  const f = path.join(dir, d[k]); if (!fs.existsSync(f)) { (draft ? warn : fail)(`driver ${n}: ${d[k]} missing`); continue; }
  const s = await sharp(f).metadata(); if (want) need(s.width === want && s.height === want, `${d[k]}: ${s.width}x${s.height}, expected ${want}`); need(s.format === 'webp', `${d[k]} is not webp`);
}
need(['black', 'yellow'].every((c) => Object.values(M.drivers ?? {}).some((d) => d.tcam === c)), 'manifest: one driver needs tcam black and one yellow'); need(M.sources?.length, 'manifest: sources empty');
for (const w of warns) console.log('  warning:', w); for (const e of errors) console.log('  BREACH:', e);
console.log(errors.length ? `FAIL ${team}: ${errors.length} breach(es)` : `PASS ${team}`); process.exit(errors.length ? 1 : 0);
