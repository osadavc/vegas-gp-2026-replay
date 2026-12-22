// Finds surfaces that fight for the same depth. A frozen moment is drawn again and again with the same picture geometry but slightly different depth rounding
// (near plane) and sub-pixel shifts of a fiftieth of a pixel: only fighting surfaces change. Rays through the changed pixels name the two surfaces.
// node src/engine/dev/zfight.mjs [--out dir] [--fallback] "t=300&car=1&cam=tv" ...      --fallback: as in a browser without reversed depth
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { writeFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), i = args.indexOf('--out'), out = i < 0 ? null : args.splice(i, 2)[1], f = args.indexOf('--fallback'), fallback = f >= 0 && !!args.splice(f, 1);
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
const total = new Map();
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  if (fallback) await page.addInitScript(() => { const g = WebGL2RenderingContext.prototype, a = g.getExtension, b = g.getSupportedExtensions; g.getExtension = function (n) { return /clip_control/.test(n) ? null : a.call(this, n); }; g.getSupportedExtensions = function () { return b.call(this).filter((n) => !/clip_control/.test(n)); }; });
  await page.goto(`http://localhost:5199/?ui=0&paused=1&${args[0]}`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 });
  console.log('reversed depth:', await page.evaluate(() => window.__engine.renderer.state.buffers.depth.getReversed()));
  for (const [n, q] of args.entries()) {
    const p = Object.fromEntries(new URLSearchParams(q));
    await page.evaluate((p) => { const R = window.__replay; R.pause(); if (p.car) R.setFocus(Number(p.car)); if (p.cam) R.setCamera(p.cam); R.seek(Number(p.t)); }, p);
    await page.waitForTimeout(1300);
    const res = await page.evaluate(async () => {
      const e = window.__engine, r = e.renderer, c = e.camera, P = e.pipeline.scene, w = P.width, h = P.height, buf = new Uint16Array(w * h * 4);
      const half = new Float32Array(65536); for (let k = 0; k < 65536; k++) { const s = k >> 15 ? -1 : 1, x = (k >> 10) & 31, m = k & 1023; half[k] = x === 0 ? s * m * 2 ** -24 : x === 31 ? 8 : s * (1 + m / 1024) * 2 ** (x - 15); }
      const lo = new Float32Array(w * h).fill(9), hi = new Float32Array(w * h).fill(-9), near = c.near, tone = (x) => Math.sqrt(Math.min(1, Math.max(0, x) * 2.2)); let base = null;
      const old = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.shadowMap.needsUpdate = false;
      for (let k = 0; k < 9; k++) {
        c.near = near * (1 + k * 0.0137); const a = k * 2.4; if (k) c.setViewOffset(w, h, Math.cos(a) * 0.02, Math.sin(a) * 0.02, w, h); c.updateProjectionMatrix();
        r.setRenderTarget(P); r.clear(); r.render(e.scene, c); r.readRenderTargetPixels(P, 0, 0, w, h, buf);
        for (let q = 0; q < w * h; q++) { const v = tone((half[buf[q * 4]] + half[buf[q * 4 + 1]] + half[buf[q * 4 + 2]]) / 3); if (v < lo[q]) lo[q] = v; if (v > hi[q]) hi[q] = v; }
        if (!k) { base = new Uint8ClampedArray(w * h * 4); for (let q = 0; q < w * h * 4; q++) base[q] = q % 4 === 3 ? 255 : 255 * tone(half[buf[q]]); }
      }
      c.clearViewOffset(); c.near = near; c.updateProjectionMatrix(); r.shadowMap.autoUpdate = old; r.setRenderTarget(null);
      const bad = []; for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const q = y * w + x; if (hi[q] - lo[q] > 0.05) bad.push(q); }
      // Name the surfaces: everything the ray meets within a few centimetres of the first solid hit.
      const V3 = c.position.constructor, meshes = []; e.scene.traverseVisible((o) => { if (o.isMesh && !o.isInstancedMesh && o.layers.test(c.layers) && o.geometry.attributes.position && !/sky|valley|glare|map line/.test(o.name)) meshes.push(o); });
      const names = {}, name = (o) => { let g = o; while (g.parent && !/circuit|city|paddock|car|safety/i.test(g.name)) g = g.parent; const m = Array.isArray(o.material) ? o.material[0] : o.material; return `${o.name || '?'}[${m.name || '?'}]`; };
      const pick = bad.length > 60 ? Array.from({ length: 60 }, (_, k) => bad[Math.floor((k + 0.5) / 60 * bad.length)]) : bad;
      const ray = window.__ray ??= new (await import('/src/engine/dev/three.ts')).Raycaster(); ray.layers.mask = c.layers.mask;
      for (const q of pick) {
        const x = ((q % w) + 0.5) / w * 2 - 1, y = (Math.floor(q / w) + 0.5) / h * 2 - 1, d = new V3(x, y, 0.5).unproject(c).sub(c.position).normalize(); ray.set(c.position, d); ray.near = near; ray.far = 3000;
        const hits = ray.intersectObjects(meshes, false).filter((a) => { const m = Array.isArray(a.object.material) ? a.object.material[0] : a.object.material; return m.visible; });
        if (!hits.length) { names['(nothing solid)'] = (names['(nothing solid)'] ?? 0) + 1; continue; }
        let best = null; for (let a = 0; a + 1 < Math.min(hits.length, 12); a++) { const gap = hits[a + 1].distance - hits[a].distance, cos = Math.abs(d.dot(hits[a].face.normal.clone().transformDirection(hits[a].object.matrixWorld))), thick = gap * cos; if (thick < 0.03) { best = [hits[a], hits[a + 1], thick, hits[a].distance]; break; } }
        const label = best ? [name(best[0].object), name(best[1].object)].sort().join('  x  ') + `  gap ${best[2] < 0.0005 ? '0' : (best[2] * 1000).toFixed(0)} mm` : `edge or cut-out: ${name(hits[0].object)}`;
        names[label] = (names[label] ?? 0) + 1;
      }
      const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'), im = g.createImageData(w, h);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const q = y * w + x, o = ((h - 1 - y) * w + x) * 4, z = hi[q] - lo[q]; im.data[o] = z > 0.05 ? 255 : base[q * 4]; im.data[o + 1] = z > 0.05 ? 0 : base[q * 4 + 1]; im.data[o + 2] = z > 0.05 ? 220 : base[q * 4 + 2]; im.data[o + 3] = 255; }
      g.putImageData(im, 0, 0);
      return { n: bad.length, share: bad.length / (w * h), sampled: pick.length, names, near, img: cv.toDataURL('image/jpeg', 0.85) };
    });
    if (out) writeFileSync(`${out}/z${String(n).padStart(2, '0')}.jpg`, Buffer.from(res.img.split(',')[1], 'base64'));
    console.log(`\n${q}   ${res.n} px = ${(res.share * 100).toFixed(2)} %  near ${res.near}`);
    for (const [k, v] of Object.entries(res.names).sort((a, b) => b[1] - a[1]).slice(0, 6)) console.log('   ', String(Math.round(v / res.sampled * 100)).padStart(3), '%', k);
    for (const [k, v] of Object.entries(res.names)) total.set(k, (total.get(k) ?? 0) + v / res.sampled * res.n);
  }
  console.log('\nTOTAL'); for (const [k, v] of [...total].sort((a, b) => b[1] - a[1]).slice(0, 40)) console.log(String(Math.round(v)).padStart(7), 'px', k);
} finally { await browser.close(); }
