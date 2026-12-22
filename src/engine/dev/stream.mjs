// How long loading takes and how much the graphics card holds: node src/engine/dev/stream.mjs "t=8&car=87&cam=chase" [car to cut to]
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 } }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 200)));
  const t0 = Date.now(), at = () => ((Date.now() - t0) / 1000).toFixed(1) + ' s'; await page.goto(`http://localhost:5199/?ui=0&${process.argv[2]}`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 40000 }); console.log('first picture', at());
  await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 40000 }).then(() => console.log('everything loaded', at()), () => console.log('still loading after', at()));
  const heroes = () => page.evaluate(() => { const f = window.__engine.field; return { fullCars: f.cars.filter((c) => c.has(0)).map((c) => c.driver.number), textures: window.__engine.renderer.info.memory.textures, geometries: window.__engine.renderer.info.memory.geometries }; });
  console.log(JSON.stringify(await heroes()));
  // Cut to cars that are not loaded in full detail and watch the picture: node stream.mjs "<query>" 3,44,1,55
  for (const n of (process.argv[3] ?? '').split(',').filter(Boolean).map(Number)) {
    const r = await page.evaluate((n) => new Promise((done) => {
      const f = window.__engine.field, i = f.cars.findIndex((c) => c.driver.number === n), had = f.cars[i].has(0), t0 = performance.now(), g = []; let last = t0, full = had ? 0 : null;
      window.__replay.setFocus(n); const tick = (t) => { g.push(t - last); last = t; if (full === null && f.cars[i].has(0)) full = Math.round(t - t0); t - t0 < 2500 ? requestAnimationFrame(tick) : done({ car: n, wasLoaded: had, fullDetailAfterMs: full, worstFrameMs: Math.round(Math.max(...g.slice(1))), over40: g.slice(1).filter((x) => x > 40).length }); }; requestAnimationFrame(tick);
    }), n); console.log(JSON.stringify(r));
  }
  console.log(JSON.stringify(await heroes()));
} finally { await browser.close(); }
