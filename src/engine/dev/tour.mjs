// Many moments from one page load: node src/engine/dev/tour.mjs outdir "t=1000&cam=tv&car=12" t:car[:mode] ... or @lapdistance:car, first time after FROM=1000   (writes 00.png, 01.png, ... and prints the camera in use)
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { mkdirSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const [dir, first, ...stops] = process.argv.slice(2); mkdirSync(dir, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: Number(process.env.W ?? 960), height: Math.round(Number(process.env.W ?? 960) * 9 / 16) } }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  await page.goto(`http://localhost:5199/?${first}&paused=1&ui=0`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(1500);
  for (const [i, stop] of stops.entries()) {
    const [at, car, mode] = stop.split(':'); const t = at[0] !== '@' ? at : await page.evaluate(([s, car, from]) => { const e = window.__engine, i = e.field.race.drivers.findIndex((d) => d.number === car); let was = 1e9; for (let t = from; t < from + 200; t += 0.05) { const p = e.sampler.pose(i, t, { x: 0, y: 0, z: 0 }), a = { s: 0, d: 0, dist: 0 }; e.track.locate(p.x, p.z, a); if (was < s && a.s >= s && a.s - s < 60) return t; was = a.s; } return from; }, [Number(at.slice(1)), Number(car), Number(process.env.FROM ?? 1000)]); await page.evaluate(([t, car, mode]) => { window.__replay.setCamera(mode ?? 'tv'); window.__replay.setFocus(Number(car)); window.__replay.seek(Number(t)); }, [t, car, mode]); await page.waitForTimeout(1300);
    const info = await page.evaluate(() => { const e = window.__engine, f = e.field.states[e.focus], [, k] = e.now.cut.split(':'); return `${e.now.cut} ${e.director.tv[+k]?.name ?? ''} s=${Math.round(f.s)} dist=${e.now.pos.distanceTo(e.field.cars[e.focus].root.position).toFixed(0)} fov=${e.now.fov.toFixed(1)}`; });
    await page.screenshot({ path: `${dir}/${String(i).padStart(2, '0')}.png` }); console.log(String(i).padStart(2, '0'), stop, info);
  }
} finally { await browser.close(); }
