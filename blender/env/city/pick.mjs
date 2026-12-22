// What stands at a pixel: node pick.mjs picks.json    [{id, t, pose, at: [[x, y], ...]}]  x, y as fractions of the picture. Prints every surface along the ray, up to 4.
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { readFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', '/Users/osadavc/Documents/Projects/randoms/f1-explore/tools/slot.py', 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: 640, height: 360 } }); await page.goto('http://localhost:5199/?paused=1&ui=0&t=300&cam=tv&pose=0,20,0,0,0,0,50', { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 90000 });
  for (const v of JSON.parse(readFileSync(process.argv[2], 'utf8'))) console.log(v.id + '\n' + await page.evaluate(async (v) => {
    const e = window.__engine; e.pose = v.pose; await new Promise((r) => setTimeout(r, 700)); const c = e.camera, ray = new (await import('/src/engine/dev/three.ts')).Raycaster(); ray.layers.mask = c.layers.mask; c.updateMatrixWorld(true);
    return v.at.map(([x, y]) => { ray.setFromCamera({ x: x * 2 - 1, y: 1 - y * 2 }, c); const seen = new Set(), out = []; for (const h of ray.intersectObjects(e.env.group.children, true)) { const k = h.object.name + '[' + (h.object.material.name ?? '?') + ']'; if (h.object.isPoints || seen.has(k)) continue; seen.add(k); out.push(`${k} ${h.distance.toFixed(0)} m at ${h.point.toArray().map((q) => q.toFixed(1))}`); if (out.length > 3) break; } return `  ${x},${y}: ${out.join(' | ')}`; }).join('\n');
  }, v));
} finally { await browser.close(); }
