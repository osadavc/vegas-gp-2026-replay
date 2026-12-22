// Smallest gap between a car (half width 0.95 m) and the walls: node blender/env/circuit/gap.mjs [track.json]   (telemetry from the running site, walls from the given file)
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { readFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const T = JSON.parse(readFileSync(process.argv[2] ?? new URL('../../../public/data/track.json', import.meta.url), 'utf8'));
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const page = await browser.newPage({ viewport: { width: 640, height: 360 } }); await page.goto('http://localhost:5199/?paused=1&ui=0&cam=map&car=3&t=1000'); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 });
  console.log(await page.evaluate(({ L, R, st, len }) => { const e = window.__engine, tr = e.track, at = { s: 0, d: 0, dist: 0 }, o = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 }, w = (a, s) => { const j = ((s % len) + len) % len / st, i = Math.floor(j), f = j - i; return a[i % a.length] * (1 - f) + a[(i + 1) % a.length] * f; }; let n = 0, bad = 0; const m = {};
    for (let t = 10; t < 5000; t += 2.3) for (let i = 0; i < e.sampler.count; i++) { const c = e.sampler.pose(i, t, o); if (!(c.flags & 4) || c.flags & 1) continue; tr.locate(c.x, c.z, at); n++; const g = (at.d > 0 ? w(L, at.s) - at.d : w(R, at.s) + at.d) - 0.95; if (g < 0) bad++; const k = Math.floor(at.s / 200) * 200 + (at.d > 0 ? 'L' : 'R'); if (!m[k] || g < m[k][0]) m[k] = [+g.toFixed(2), Math.round(at.s)]; }
    return JSON.stringify({ samples: n, inWall: bad, smallest: Object.entries(m).sort((a, b) => a[1][0] - b[1][0]).slice(0, 10).map(([k, v]) => `${k} ${v[0]} m at ${v[1]}`) }); }, { L: T.wallLeft, R: T.wallRight, st: T.step, len: T.length }));
} finally { await browser.close(); }
