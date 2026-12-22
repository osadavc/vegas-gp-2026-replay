// How often cars are outside the walls: node src/engine/dev/outside.mjs
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const page = await browser.newPage({ viewport: { width: 640, height: 360 } }); await page.goto('http://localhost:5199/?paused=1&ui=0&cam=map&car=3&t=1000'); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 });
  console.log(await page.evaluate(() => { const e = window.__engine, tr = e.track, at = { s: 0, d: 0, dist: 0 }, p = { ...tr.at(0, { x: 0 }) }, out = {}; let n = 0, bad = 0, worst = 0; const o = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 };
    for (let t = 10; t < 5000; t += 2.3) for (let i = 0; i < e.sampler.count; i++) { const c = e.sampler.pose(i, t, o); if (!(c.flags & 4) || c.flags & 1) continue; tr.locate(c.x, c.z, at); tr.at(at.s, p); n++; const over = Math.abs(at.d) + 0.95 - (at.d > 0 ? p.wallL : p.wallR); if (over > 0) { bad++; worst = Math.max(worst, over); const k = Math.floor(at.s / 200) * 200; out[k] = (out[k] ?? 0) + 1; } }
    return JSON.stringify({ samples: n, bad, share: bad / n, worst, perStretch: out }); }));
} finally { await browser.close(); }
