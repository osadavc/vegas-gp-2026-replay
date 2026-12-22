// Can the television cameras see their car? Rays from the real shots to the middle, the nose and the tail of the followed car, against everything that stands round the circuit
// (walls, fence mesh and posts, boards, trusses, buildings, vehicles; not cars and not people).
// node src/engine/camera/check.mjs [--cars 3,63,1,44,18] [--step 0.5] [--mode tv] [--keep file]      --keep: also store the scene and the shots for a search
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { writeFileSync } from 'node:fs'; import * as THREE from 'three'; import { MeshBVH } from 'three-mesh-bvh';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const cars = opt('--cars', '3,63,1,44,18').split(',').map(Number), step = Number(opt('--step', '0.5')), mode = opt('--mode', 'tv'), keep = opt('--keep', '');
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
let names, bytes = [], shots;
try {
  const page = await browser.newPage({ viewport: { width: 480, height: 270 } }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  await page.goto('http://localhost:5199/?paused=1&ui=0&t=300&car=3&cam=map', { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 90000 }); await page.waitForTimeout(800);
  // Every triangle that stands still, in world metres.
  const info = await page.evaluate(() => {
    const e = window.__engine, parts = [], names = []; let total = 0; const V = e.camera.position.constructor, v = new V(), M = e.camera.matrixWorld.constructor, m = new M(), im = new M();
    e.scene.updateMatrixWorld(true);
    e.scene.traverse((o) => {
      if (!o.isMesh || o.geometry.isInstancedBufferGeometry || !o.geometry.attributes.position) return; let skip = false; for (let q = o; q; q = q.parent) { if (/^cars$|^sky$|valley|map line|glare|contact|crowd|pit-crews/.test(q.name)) skip = true; if (!q.visible && q !== o) skip = true; } if (skip) return;
      const g = o.geometry, pos = g.attributes.position, idx = g.index, n = idx ? idx.count : pos.count, k = o.isInstancedMesh ? o.count : 1, mats = Array.isArray(o.material) ? o.material : [o.material], groups = g.groups.length && mats.length > 1 ? g.groups : [{ start: 0, count: n, materialIndex: 0 }];
      for (const s of groups) {
        const mat = mats[s.materialIndex ?? 0]; if (!mat || mat.visible === false) continue; const c = Math.min(s.count, n - s.start), out = new Float32Array(c * 3 * k); let w = 0;
        for (let a = 0; a < k; a++) { m.copy(o.matrixWorld); if (o.isInstancedMesh) { o.getMatrixAt(a, im); m.multiply(im); } for (let b = 0; b < c; b++) { const i = idx ? idx.getX(s.start + b) : s.start + b; v.fromBufferAttribute(pos, i).applyMatrix4(m); out[w++] = v.x; out[w++] = v.y; out[w++] = v.z; } }
        names.push([`${o.name || o.parent?.name || '?'} [${mat.name || '?'}]`, w / 9]); parts.push(out); total += w;
      }
    });
    const all = new Float32Array(total); let at = 0; for (const p of parts) { all.set(p, at); at += p.length; } window.__tri = new Uint8Array(all.buffer); return { names, size: window.__tri.length };
  });
  names = info.names; const part = 12e6; for (let a = 0; a < info.size; a += part) bytes.push(Buffer.from(await page.evaluate(([a, b]) => { const u = window.__tri.subarray(a, b); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); }, [a, Math.min(info.size, a + part)]), 'base64'));
  shots = await page.evaluate(({ cars, step, mode }) => {
    const e = window.__engine, d = e.director, out = [], copy = (v) => [v.x, v.y, v.z]; d.aspect = 16 / 9;
    for (const n of cars) { const i = e.field.race.drivers.findIndex((r) => r.number === n); for (let t = 1; t < e.field.race.tEnd - 1; t += step) { const p = e.sampler.pose(i, t, { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 }); if (!(p.flags & 4)) continue; const s = d.shot(mode, i, t, null, e.now), a = d.track.locate(p.x, p.z, { s: 0, d: 0, dist: 0 }); out.push([n, Math.round(t * 100) / 100, s.cut, ...copy(s.pos), p.x, p.y, p.z, p.yaw, a.s, a.d, s.fov, p.flags & 1, ...copy(s.look)]); } }
    return { out, cams: d.tv.map((c) => c.name ?? c.id) };
  }, { cars, step, mode });
} finally { await browser.close(); }
const buf = Buffer.concat(bytes), pos = new Float32Array(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length)), geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const start = []; let sum = 0; for (const [, n] of names) { start.push(sum); sum += n; }
if (keep) { writeFileSync(keep + '.bin', Buffer.from(pos.buffer)); writeFileSync(keep + '.json', JSON.stringify({ names, shots })); }
const bvh = new MeshBVH(geo, { indirect: true, maxLeafSize: 12, maxLeafTris: 12 }), ray = new THREE.Ray(), to = new THREE.Vector3(), from = new THREE.Vector3();
const nameOf = (f) => { let a = 0, b = start.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (start[m] <= f) a = m; else b = m - 1; } return names[a][0]; };
const R = new Map(), runs = new Map();
for (const r of shots.out) {
  const [n, t, cut, x, y, z, cx, cy, cz, yaw, s, d, fov, pit] = r, id = cut.split(':'), key = id[1] === 'on' ? 'on board' : /^\d+$/.test(id[1]) ? (cut.endsWith('grid') ? 'grid' : `${id[1].padStart(2)} ${shots.cams[Number(id[1])]}`) : id[1]; if (id[1] === 'on') { const q = R.get(key) ?? { n: 0, ok: 0, by: {}, bad: [] }; q.n++; q.ok++; R.set(key, q); continue; }
  let free = 0, first = null; from.set(x, y, z);
  for (const a of [0, 2.4, -2.4]) { to.set(cx + Math.sin(yaw) * a, cy + 0.55, cz + Math.cos(yaw) * a); const l = to.distanceTo(from); ray.origin.copy(from); ray.direction.copy(to).sub(from).divideScalar(l); const h = bvh.raycastFirst(ray, THREE.DoubleSide, 0.02, l - 0.1); if (!h) free++; else first ??= [nameOf(h.faceIndex), h.distance, l]; }
  const q = R.get(key) ?? { n: 0, ok: 0, by: {}, bad: [] }; q.n++; if (free === 3) q.ok++; else { q.by[first[0]] = (q.by[first[0]] ?? 0) + 1; q.bad.push([Math.round(s), n, t, first[0], first[1].toFixed(1), first[2].toFixed(0)]); } R.set(key, q);
  const run = `${n}|${cut}`, u = runs.get(run) ?? { n: 0, ok: 0, t, key, car: n }; u.n++; if (free === 3) u.ok++; runs.set(run, u);
}
let N = 0, K = 0; for (const [k, q] of [...R].sort((a, b) => a[0].localeCompare(b[0]))) { N += q.n; K += q.ok; q.bad.sort((a, b) => a[0] - b[0]); const at = [0.05, 0.5, 0.95].map((u) => q.bad[Math.floor(u * q.bad.length)]).filter(Boolean); console.log(`${k.padEnd(30)} ${String(q.n).padStart(6)}  free ${(100 * q.ok / q.n).toFixed(1).padStart(5)} %  ${Object.entries(q.by).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([a, b]) => `${a} ${(100 * b / q.n).toFixed(0)}%`).join(', ')}${q.bad.length ? `  | at s ${at.map((b) => `${b[0]} (car ${b[1]} t ${b[2]}, ${b[4]} m of ${b[5]})`).join(', ')}` : ''}`); }
const all = [...runs.values()].filter((u) => u.n * step >= 1), low = all.filter((u) => u.ok / u.n < 0.8); console.log(`\n${N} moments, ${(100 * K / N).toFixed(2)} % with the middle and both ends of the car in sight; ${all.length} shots of at least 1 s, ${low.length} of them free for less than 80 % of their time`);
const c2 = {}; for (const u of low) c2[u.key] = (c2[u.key] ?? 0) + 1; console.log(Object.entries(c2).sort((a, b) => b[1] - a[1]).map(([a, b]) => `${a}: ${b}`).join('\n')); low.slice(0, 12).forEach((u) => console.log(`  car ${u.car} t ${u.t} ${u.key} ${(100 * u.ok / u.n).toFixed(0)} %`));
