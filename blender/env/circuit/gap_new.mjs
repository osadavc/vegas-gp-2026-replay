// Smallest gap between every car (half width 0.95 m, pit visits included) and the walls that track.json does not hold: node blender/env/circuit/gap_new.mjs   (lines from build/new_walls.json)
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { readFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const W = JSON.parse(readFileSync(new URL('./build/new_walls.json', import.meta.url), 'utf8'));
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const page = await browser.newPage({ viewport: { width: 640, height: 360 } }); await page.goto('http://localhost:5199/?paused=1&ui=0&cam=map&car=3&t=1000'); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 });
  console.log(await page.evaluate((W) => { const e = window.__engine, at = { s: 0, d: 0, dist: 0 }, o = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 }, m = {}; let n = 0; const box = {};
    for (const [k, q] of Object.entries(W)) box[k] = [Math.min(...q.map(p => p[0])) - 6, Math.max(...q.map(p => p[0])) + 6, Math.min(...q.map(p => p[1])) - 6, Math.max(...q.map(p => p[1])) + 6];
    const cross = (a, b, p, q) => { const f = (u, v, w) => (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0]); return f(a, b, p) * f(a, b, q) < 0 && f(p, q, a) * f(p, q, b) < 0; };
    const last = [];
    for (let t = 10; t < 5600; t += .4) for (let i = 0; i < e.sampler.count; i++) { const c = e.sampler.pose(i, t, o), P = [c.x, c.z], prev = last[i]; last[i] = P; if (!(c.flags & 4)) continue; n++;
      for (const k in W) { const b = box[k]; if (P[0] < b[0] || P[0] > b[1] || P[1] < b[2] || P[1] > b[3]) continue; const q = W[k], r = m[k] ??= { gap: 99, crossings: 0, samples: 0 }; r.samples++;
        for (let j = 0; j < q.length - 1; j++) { const [x0, z0] = q[j], dx = q[j + 1][0] - x0, dz = q[j + 1][1] - z0, u = Math.max(0, Math.min(1, ((P[0] - x0) * dx + (P[1] - z0) * dz) / (dx * dx + dz * dz || 1))), g = Math.hypot(P[0] - x0 - u * dx, P[1] - z0 - u * dz) - .95; if (g < r.gap) { r.gap = +g.toFixed(2); r.at = [Math.round(P[0]), Math.round(P[1]), Math.round(t), i, c.flags]; }
          if (prev && Math.hypot(P[0] - prev[0], P[1] - prev[1]) < 45 && cross(prev, P, q[j], q[j + 1])) { r.crossings++; r.first ??= [Math.round(P[0]), Math.round(P[1]), Math.round(t), i, c.flags]; } } } }
    return JSON.stringify({ samples: n, walls: m }); }, W));
} finally { await browser.close(); }
