// What the city's own pieces cost: the light points are drawn 24 extra times a frame, the two chunks with 6 extra full pictures with and without them; added time divided by the count, middle of nine. node cost.mjs "t=1080&cam=tv" ...
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { loadavg } from 'node:os';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', '/Users/osadavc/Documents/Projects/randoms/f1-explore/tools/slot.py', 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  for (const q of process.argv.slice(2)) {
    await page.goto(`http://localhost:5199/?${q}&ui=0`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 90000 }).catch(() => console.log('not streamed')); await page.waitForTimeout(1500);
    const o = await page.evaluate(async () => {
      const e = window.__engine, r = e.renderer, real = r.render.bind(r), wait = (d) => new Promise((ok) => { let n = 0, first = 0; const f = (now) => { if (!first) { if (n++ > 3) { first = now; n = 0; } } else n++; now - (first || now) < d ? requestAnimationFrame(f) : ok((now - first) / n); }; requestAnimationFrame(f); }), mid = (v) => [...v].sort((a, b) => a - b)[v.length >> 1];
      const lights = e.env.group.getObjectByName('show lights'), chunk = (n) => e.env.chunks.filter((c) => c.file === n && c.group).map((c) => c.group), only = e.scene.clone(false); only.background = null;
      let job = null, inside = false; const K = { 'light points': 24, 'show structures': 6, 'far skyline': 6 }, sets = { 'light points': [lights], 'show structures': chunk('city_show.glb'), 'far skyline': chunk('city_far.glb') };
      r.render = (s, c) => { real(s, c); if (inside || !job || s !== e.scene || c !== e.camera) return; inside = true; const clear = r.autoClear, shadow = r.shadowMap.enabled; r.autoClear = false; for (let i = 0; i < K[job]; i++) { if (job === 'light points') { const l = sets[job][0], p = l.parent; only.children = [l]; only.matrixWorldAutoUpdate = false; real(only, c); only.children = []; l.parent = p; } else { real(s, c); } } r.autoClear = clear; r.shadowMap.enabled = shadow; inside = false; };
      const out = {}, all = [];
      for (const k of Object.keys(sets)) { const d = []; for (let i = 0; i < 9; i++) {
        if (k === 'light points') { job = null; const x = await wait(260); job = k; const y = await wait(260); job = null; all.push(x); d.push((y - x) / K[k]); }
        else { const show = (v) => sets[k].forEach((g) => { g.traverse((m) => { if (m.isMesh) m.layers.mask = v ? m.userData.keep ?? m.layers.mask : (m.userData.keep = m.layers.mask, 0); }); }); job = k; const x = await wait(320); show(false); const y = await wait(320); show(true); job = null; d.push((x - y) / (K[k] + 1)); } }
        out[k] = +mid(d).toFixed(3); out[k + ' spread'] = [Math.min(...d), Math.max(...d)].map((v) => +v.toFixed(2)); }
      r.render = real; return { frame: +mid(all).toFixed(2), out, stats: window.__stats };
    });
    console.log(q, 'load', loadavg()[0].toFixed(1), 'frame', o.frame, 'ms =', (1000 / o.frame).toFixed(0), 'fps; cost in ms:', JSON.stringify(o.out), JSON.stringify(o.stats));
  }
} finally { await browser.close(); }
