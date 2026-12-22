// What a frame is spent on: switches one part off at a time, frame limit off, and counts draw calls per pass and group.
// node src/engine/dev/costs.mjs [--secs 2] "t=700&cam=tv&car=1" ...
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { loadavg } from 'node:os';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }, secs = Number(opt('--secs', '2'));
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  for (const q of args) {
    await page.goto(`http://localhost:5199/?ui=0&${q}`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(1500);
    console.log(`\n== ${q}  load ${loadavg()[0].toFixed(1)}`);
    const out = await page.evaluate(async (ms) => {
      const e = window.__engine, r = e.renderer, info = r.info.render, rows = [];
      const run = (d) => new Promise((ok) => { let n = 0, s = 0, first = 0; const f = (now) => { if (!first) first = now; else n++; s = now - first; s < d ? requestAnimationFrame(f) : ok(s / n); }; requestAnimationFrame(f); });
      // Calls per pass: wrap render for a moment.
      const calls = {}, real = r.render.bind(r); let frames = 0; const name = (scene, cam) => (scene !== e.scene ? 'screen passes' : cam === e.camera ? 'main picture (with shadow maps)' : cam.layers.mask === 2 ? 'reflection probe' : cam.layers.mask === 8 ? 'mirrors' : 'other');
      r.render = (s, c) => { const a = info.calls, t = info.triangles; if (s === e.scene && c === e.camera) frames++; real(s, c); const k = name(s, c), o = (calls[k] ??= { calls: 0, tris: 0 }); o.calls += info.calls - a; o.tris += info.triangles - t; };
      await run(700); r.render = real; for (const k in calls) { calls[k].calls = Math.round(calls[k].calls / frames); calls[k].tris = Math.round(calls[k].tris / frames); }
      // Visible meshes per group on the main layer.
      const groups = {}, count = (o, key) => { if (!o.visible) return; if (o.isMesh && o.layers.mask & 1) groups[key] = (groups[key] ?? 0) + 1; for (const c of o.children) count(c, key); };
      for (const c of e.root.children) for (const d of c.children) count(d, `${c.name || c.type} / ${/^car_/.test(d.name) ? 'cars' : d.name || d.children[0]?.name || d.type}`);
      // On and off in quick turns, medians of single frames: whatever else the machine does hits both sides alike.
      const sample = (d) => new Promise((ok) => { const v = []; let last = 0, start = 0; const f = (now) => { if (!start) start = now; else v.push(now - last); last = now; now - start < d ? requestAnimationFrame(f) : ok(v.slice(4)); }; requestAnimationFrame(f); });
      const mid = (v) => v.sort((x, y) => x - y)[v.length >> 1]; const all = await sample(ms); const base = mid([...all]);
      const test = async (label, off, on) => { const A = [], B = [], diff = []; for (let k = 0; k < 8; k++) { on(); const x = await sample(260); off(); const y = await sample(260); A.push(...x); B.push(...y); if (x.length && y.length) diff.push(mid(x) - mid(y)); } on(); await sample(150); diff.sort((x, y) => x - y); rows.push([label, mid(A) - mid(B), diff[2], diff[5]]); };
      const noop = (o, k) => { const was = o[k]; return [() => { o[k] = () => {}; }, () => { o[k] = was; }]; };
      const shadows = e.lights.group.children.filter((l) => l.isDirectionalLight && l.castShadow).map((l) => l.shadow);
      await test('nothing (noise check)', () => {}, () => {});
      await test('reflection probe', ...noop(e.probe, 'update'));
      await test('mirrors', ...noop(e.mirrors, 'update'));
      await test('shadow maps', () => shadows.forEach((x) => { x.autoUpdate = false; x.needsUpdate = false; }), () => shadows.forEach((x) => { x.autoUpdate = true; }));
      await test('motion blur', () => { e.quality.motionBlur = false; }, () => { e.quality.motionBlur = true; });
      await test('all cars, all passes', () => { e.field.group.visible = false; }, () => { e.field.group.visible = true; });
      await test('environment (road, city, lamps)', () => { e.env.group.visible = false; }, () => { e.env.group.visible = true; });
      const crowd = e.scene.children.filter((o) => o !== e.root && !o.isCamera); await test('outside the engine root (crowd)', () => crowd.forEach((o) => { o.visible = false; }), () => crowd.forEach((o) => { o.visible = true; }));
      await test('half the pixels', () => { e.scale = 0.707; }, () => { e.scale = 1; });
      return { base, calls, groups, rows, stats: window.__stats };
    }, secs * 1000);
    console.log(`frame ${out.base.toFixed(2)} ms = ${(1000 / out.base).toFixed(0)} fps, CPU ${out.stats.ms} ms, ${out.stats.calls} calls, ${out.stats.triangles} triangles`);
    console.log('calls per frame:', Object.entries(out.calls).map(([k, v]) => `${k} ${v.calls} (${(v.tris / 1e6).toFixed(2)}M)`).join(', '));
    console.log('visible meshes:', Object.entries(out.groups).sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, v]) => `${k} ${v}`).join(', '));
    for (const [k, v, lo, hi] of out.rows) console.log(`  ${v.toFixed(2).padStart(6)} ms  (${lo.toFixed(1)} to ${hi.toFixed(1)})  ${k}`);
  }
} finally { await browser.close(); }
