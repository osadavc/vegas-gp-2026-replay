// Lists every pair of overlapping surfaces in the loaded scene that lie in the same plane, by geometry alone (no camera needed).
// node src/engine/dev/coplanar.mjs [--cars] [--gap 3]     gap in mm
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const a = process.argv.slice(2), cars = a.includes('--cars'), gap = Number(a[a.indexOf('--gap') + 1] && a.includes('--gap') ? a[a.indexOf('--gap') + 1] : cars ? 0.3 : 3) / 1000;
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: 640, height: 360 } }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  await page.goto('http://localhost:5199/?ui=0&paused=1&t=300&car=3&cam=chase', { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 });
  const scan = (which) => page.evaluate(([which, GAP]) => {
    const e = window.__engine, isCar = which !== null, CELL = isCar ? 0.25 : 6, MIN = isCar ? 4e-5 : 0.004, roots = isCar ? [e.field.cars.find((c) => c.team === which || c.driver.team === which)?.root] : [e.env.group];
    if (!roots[0]) return { error: 'no root for ' + which };
    const P = [], N = [], M = [], names = [], V3 = e.camera.position.constructor, v = [new V3(), new V3(), new V3()], ab = new V3(), ac = new V3(); let skipped = 0;
    const inv = isCar ? roots[0].matrixWorld.clone().invert() : null;
    roots[0].traverse((o) => {
      if (!o.isMesh || o.isInstancedMesh || !o.geometry.attributes.position || (isCar && !(o.layers.mask & 1))) return; for (let q = o; q; q = q.parent) if (!q.visible && !(!isCar)) return;
      const mats = Array.isArray(o.material) ? o.material : [o.material], m = mats[0]; if (!m.visible || (m.transparent && m.depthWrite === false)) return;
      const id = names.length; names.push({ label: `${(o.parent?.name || '?').slice(0, 28)}/${o.name || '?'}`, mat: m.name || '?', two: m.side === 2, off: m.polygonOffset ? m.polygonOffsetFactor : 0, cut: !!(m.alphaTest || m.alphaHash || m.alphaToCoverage) });
      const g = o.geometry, pos = g.attributes.position, ix = g.index, n = ix ? ix.count : pos.count, mw = o.matrixWorld;
      for (let k = 0; k + 2 < n; k += 3) {
        for (let c = 0; c < 3; c++) { v[c].fromBufferAttribute(pos, ix ? ix.getX(k + c) : k + c).applyMatrix4(mw); if (inv) v[c].applyMatrix4(inv); }
        ab.subVectors(v[1], v[0]); ac.subVectors(v[2], v[0]); const nn = ab.cross(ac), l = nn.length(); if (l / 2 < MIN) { skipped++; continue; }
        P.push(v[0].x, v[0].y, v[0].z, v[1].x, v[1].y, v[1].z, v[2].x, v[2].y, v[2].z); N.push(nn.x / l, nn.y / l, nn.z / l); M.push(id);
      }
    });
    const T = M.length, grid = new Map(), clampN = 400;
    for (let t = 0; t < T; t++) {
      const b = t * 9, lo = [0, 0, 0], hi = [0, 0, 0]; for (let c = 0; c < 3; c++) { lo[c] = Math.floor((Math.min(P[b + c], P[b + 3 + c], P[b + 6 + c]) - GAP) / CELL); hi[c] = Math.floor((Math.max(P[b + c], P[b + 3 + c], P[b + 6 + c]) + GAP) / CELL); }
      const big = (hi[0] - lo[0] + 1) * (hi[1] - lo[1] + 1) * (hi[2] - lo[2] + 1), nx = N[t * 3], ny = N[t * 3 + 1], nz = N[t * 3 + 2], d = nx * P[b] + ny * P[b + 1] + nz * P[b + 2], r = CELL * 0.5 * (Math.abs(nx) + Math.abs(ny) + Math.abs(nz)) + GAP;
      if (big > 250000) continue;
      for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let z = lo[2]; z <= hi[2]; z++) { if (big > 8 && Math.abs(nx * (x + 0.5) * CELL + ny * (y + 0.5) * CELL + nz * (z + 0.5) * CELL - d) > r) continue; const s = nx > 0.001 || (Math.abs(nx) <= 0.001 && (ny > 0.001 || (Math.abs(ny) <= 0.001 && nz > 0))) ? 1 : -1, key = `${x},${y},${z}`; let q = grid.get(key); if (!q) grid.set(key, q = []); q.push(t); }
    }
    // Area of the overlap of two triangles in one plane, clipped to the cell so nothing is counted twice.
    const clip = (poly, f) => { const out = []; for (let i = 0; i < poly.length; i++) { const p = poly[i], q = poly[(i + 1) % poly.length], a = f(p), b = f(q); if (a >= 0) out.push(p); if (a * b < 0) { const u = a / (a - b); out.push([p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u]); } } return out; };
    const tri = (t) => { const b = t * 9; return [[P[b], P[b + 1], P[b + 2]], [P[b + 3], P[b + 4], P[b + 5]], [P[b + 6], P[b + 7], P[b + 8]]]; }, pairs = new Map(); let tests = 0;
    for (const [key, list] of grid) {
      if (list.length < 2) continue; const [cx, cy, cz] = key.split(',').map(Number), o = [cx * CELL, cy * CELL, cz * CELL]; if (list.length > 6000) list.length = 6000;
      list.sort((a, b) => Math.abs(N[a * 3]) - Math.abs(N[b * 3]));
      for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
        const s = list[i], t = list[j]; if (Math.abs(N[t * 3]) - Math.abs(N[s * 3]) > 0.02) break; const dot = N[s * 3] * N[t * 3] + N[s * 3 + 1] * N[t * 3 + 1] + N[s * 3 + 2] * N[t * 3 + 2]; if (Math.abs(dot) < 0.9998) continue;
        const A = names[M[s]], B = names[M[t]]; if (dot < 0 && !(A.two || B.two)) continue; if (A.off !== B.off) continue;
        const bs = s * 9, bt = t * 9, h = N[s * 3] * (P[bt] - P[bs]) + N[s * 3 + 1] * (P[bt + 1] - P[bs + 1]) + N[s * 3 + 2] * (P[bt + 2] - P[bs + 2]); if (Math.abs(h) > GAP * 4) continue;
        tests++; let poly = tri(s); const w = tri(t), n = [N[t * 3], N[t * 3 + 1], N[t * 3 + 2]];
        for (let c = 0; c < 3 && poly.length > 2; c++) poly = clip(poly, (p) => p[c] - o[c]), poly = clip(poly, (p) => o[c] + CELL - p[c]);
        for (let c = 0; c < 3 && poly.length > 2; c++) { const p0 = w[c], p1 = w[(c + 1) % 3], ex = p1[0] - p0[0], ey = p1[1] - p0[1], ez = p1[2] - p0[2], kx = n[1] * ez - n[2] * ey, ky = n[2] * ex - n[0] * ez, kz = n[0] * ey - n[1] * ex; poly = clip(poly, (p) => kx * (p[0] - p0[0]) + ky * (p[1] - p0[1]) + kz * (p[2] - p0[2])); }
        if (poly.length < 3) continue; let ax = 0, ay = 0, az = 0, m = [0, 0, 0]; for (let c = 1; c + 1 < poly.length; c++) { const u = poly[c].map((x, q) => x - poly[0][q]), k = poly[c + 1].map((x, q) => x - poly[0][q]); ax += u[1] * k[2] - u[2] * k[1]; ay += u[2] * k[0] - u[0] * k[2]; az += u[0] * k[1] - u[1] * k[0]; } for (const p of poly) for (let c = 0; c < 3; c++) m[c] += p[c] / poly.length;
        const area = Math.hypot(ax, ay, az) / 2; if (area < MIN / 4) continue; const real = Math.abs(n[0] * (m[0] - P[bt]) + n[1] * (m[1] - P[bt + 1]) + n[2] * (m[2] - P[bt + 2])); if (real > GAP) continue;
        // The very same triangle twice in one material looks identical whichever wins.
        const same = M[s] === M[t], k = same ? `${A.mat} twice in ${A.label}` : [`${A.label}[${A.mat}]`, `${B.label}[${B.mat}]`].sort().join('  x  '), r = pairs.get(k) ?? { area: 0, n: 0, gap: 0, at: null, best: 0, same }; r.area += area; r.n++; r.gap += real * area; if (area > r.best) { r.best = area; r.at = m.map((x) => +x.toFixed(isCar ? 3 : 1)); } pairs.set(k, r);
      }
    }
    return { triangles: T, skipped, tests, pairs: [...pairs].map(([k, r]) => ({ k, area: r.area, n: r.n, gap: r.gap / r.area * 1000, at: r.at, same: r.same })).sort((a, b) => b.area - a.area).slice(0, isCar ? 9 : 45) };
  }, [which, gap]);
  const list = cars ? await page.evaluate(() => [...new Set(window.__engine.field.cars.map((c) => c.driver.team))]) : [null];
  for (const w of list) {
    if (w) await page.evaluate(async (w) => { const f = window.__engine.field, c = f.cars.find((c) => c.driver.team === w); window.__replay.setFocus(c.driver.number); window.__replay.setCamera('chase'); for (let k = 0; k < 300 && !c.has(0); k++) await new Promise((r) => setTimeout(r, 20)); await new Promise((r) => setTimeout(r, 300)); }, w);
    const r = await scan(w); if (r.error) { console.log(r.error); continue; } console.log(`\n${w ?? 'surroundings'}: ${r.triangles} triangles, ${r.skipped} tiny ones left out`); for (const p of r.pairs) console.log((p.area * (cars ? 1e4 : 1)).toFixed(cars ? 1 : 1).padStart(9), cars ? 'cm2' : 'm2', `gap ${p.gap.toFixed(2)} mm`, p.k, 'at', p.at.join(',')); }
} finally { await browser.close(); }
