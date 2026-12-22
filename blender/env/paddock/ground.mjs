// Dumps the triangles of the circuit and city files near the track, for heights and collisions: node ground.mjs -> build/around.bin (float32 x,y,z * 3 per triangle, world axes)
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer'; import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), D = new URL('../../../public/models/env/', import.meta.url).pathname;
const T = JSON.parse(readFileSync(new URL('../../../public/data/track.json', import.meta.url))), CELL = 20, near = new Set();
for (let i = 0; i < T.count; i += 4) for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) near.add(`${Math.floor(T.x[i] / CELL) + a},${Math.floor(T.z[i] / CELL) + b}`);
const out = [], names = {};
for (const f of readdirSync(D).filter((f) => /^(circuit|city)_.*\.glb$/.test(f) && !/sphere/.test(f))) {
  const d = await io.read(D + f); let n0 = out.length;
  for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; const M = n.getWorldMatrix();
    for (const p of m.listPrimitives()) { const A = p.getAttribute('POSITION'), I = p.getIndices(); if (!A || !I || p.getMode() !== 4) continue; const mat = p.getMaterial()?.getName() ?? ''; if (/sky|glow/i.test(mat)) continue;
      const v = new Float32Array(A.getCount() * 3), e = []; for (let i = 0; i < A.getCount(); i++) { A.getElement(i, e); for (let k = 0; k < 3; k++) v[i * 3 + k] = M[k] * e[0] + M[4 + k] * e[1] + M[8 + k] * e[2] + M[12 + k]; }
      for (let k = 0; k < I.getCount(); k += 3) { const t = [0, 1, 2].map((j) => I.getScalar(k + j) * 3); const cx = (v[t[0]] + v[t[1]] + v[t[2]]) / 3, cz = (v[t[0] + 2] + v[t[1] + 2] + v[t[2] + 2]) / 3; const big = Math.max(...[0, 1, 2].map((j) => Math.hypot(v[t[j]] - cx, v[t[j] + 2] - cz))) > 60; if (!big && !near.has(`${Math.floor(cx / CELL)},${Math.floor(cz / CELL)}`)) continue; for (const q of t) out.push(v[q], v[q + 1], v[q + 2]); } } }
  names[f] = (out.length - n0) / 9; }
writeFileSync(new URL('./build/around.bin', import.meta.url), Buffer.from(new Float32Array(out).buffer)); console.log(names, out.length / 9);
