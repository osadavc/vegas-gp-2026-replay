// Cost of every pass: that pass is drawn K extra times a frame, in turns with normal frames; the added frame time divided by K is its cost.
// (Timer queries are useless here: on Metal the passes overlap and each reports the whole wait.)
// node src/engine/dev/gpu.mjs [--size 1600x900] "t=700&cam=tv&car=1" ...
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { loadavg } from 'node:os';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), i = args.indexOf('--size'), [width, height] = (i < 0 ? '1600x900' : args.splice(i, 2)[1]).split('x').map(Number);
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-gpu-vsync', '--disable-frame-rate-limit', '--enable-webgl-developer-extensions', '--enable-webgl-draft-extensions'] });
try {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  for (const q of args) {
    await page.goto(`http://localhost:5199/?${q}&ui=0`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(1500);
    const out = await page.evaluate(async () => {
      const e = window.__engine, r = e.renderer, gl = r.getContext(), real = r.render.bind(r), P = e.pipeline; let which = null, K = 4, inside = false, cpu = 0, count = 0;
      const kind = (s, c) => { const t = r.getRenderTarget(); if (s === e.scene) return c === e.camera ? 'main' : c.layers.mask === 2 ? 'reflection probe' : c.layers.mask === 8 ? 'mirror' : 'other'; return s === P.smoke?.scene ? 'smoke' : s === P.sparks?.scene ? 'sparks' : t === P.shade || t === P.even ? 'corner shading' : t === P.air ? 'air' : t === P.misty ? 'merge' : P.near.includes(t) ? 'near blur' : t === P.blurred ? 'lens' : t === P.ldr ? 'grade' : t === null ? 'fxaa' : P.down.includes(t) || P.up.includes(t) ? 'bloom' : 'probe filter'; };
      r.render = (s, c) => { real(s, c); if (inside || !which) return; const k = kind(s, c), shadow = which === 'shadow maps' && k === 'main'; if (k !== which && !shadow) return; inside = true; const a = performance.now(); if (which === 'bloom' && r.getRenderTarget() === P.down[0]) count++; for (let i = 0; i < K; i++) { gl.flush(); if (shadow) r.shadowMap.needsUpdate = true; real(s, c); } cpu += performance.now() - a; inside = false; };
      const time = (d) => new Promise((ok) => { let n = 0, first = 0; const f = (now) => { if (!first) { if (n++ > 3) { first = now; n = 0; } } else n++; now - (first || now) < d ? requestAnimationFrame(f) : ok([(now - first) / n, n]); }; requestAnimationFrame(f); });
      const mid = (v) => [...v].sort((a, b) => a - b)[v.length >> 1], names = ['main', 'shadow maps', 'reflection probe', 'probe filter', 'mirror', 'corner shading', 'air', 'smoke', 'merge', 'near blur', 'lens', 'bloom', 'grade', 'fxaa'], rows = [], bases = [];
      for (const name of names) { const d = [], c = []; for (let k = 0; k < 5; k++) { which = null; const [x] = await time(170); which = name; cpu = 0; const [y, n] = await time(170); which = null; d.push((y - x) / K); c.push(cpu / (n + 4) / K); bases.push(x); } rows.push([name, mid(d), mid(c)]); }
      const main = rows[0][1]; rows[1][1] -= main; rows[1][2] -= rows[0][2]; const cost = {};
      const alt = async (label, off, on) => { const d = []; for (let k = 0; k < 5; k++) { on(); const [x] = await time(170); off(); const [y] = await time(170); d.push(x - y); } on(); cost[label] = mid(d); };
      await alt('all shadows off', () => { e.renderer.shadowMap.enabled = false; }, () => { e.renderer.shadowMap.enabled = true; });
      await alt('half the pixels', () => { e.scale = 0.707; }, () => { e.scale = 1; });
      const glare = e.scene.getObjectByName('lamp glare'); if (glare) await alt('no lamp glare', () => { glare.visible = false; }, () => { glare.visible = true; });
      r.render = real; return { rows, cost, frame: mid(bases), stats: window.__stats, size: [P.scene.width, P.scene.height] };
    });
    console.log(`\n== ${q}  ${out.size.join('x')}  load ${loadavg()[0].toFixed(1)}  frame ${out.frame.toFixed(1)} ms = ${(1000 / out.frame).toFixed(0)} fps, CPU ${out.stats.ms} ms, ${out.stats.calls} calls, ${(out.stats.triangles / 1e6).toFixed(2)}M tris`);
    console.log('  ' + out.rows.map(([k, v, c]) => `${k} ${v.toFixed(2)} (cpu ${c.toFixed(2)})`).join(', ')); console.log('  saved by: ' + Object.entries(out.cost).map(([k, v]) => `${k} ${v.toFixed(2)}`).join(', '));
  }
} finally { await browser.close(); }
