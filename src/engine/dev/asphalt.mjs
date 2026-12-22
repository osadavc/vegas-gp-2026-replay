// Mean scene-linear asphalt under the floodlights along one lap (target 0.20): node src/engine/dev/asphalt.mjs
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { readFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const probe = readFileSync(new URL('./asphalt.js', import.meta.url), 'utf8');
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const page = await browser.newPage({ viewport: { width: 960, height: 540 } }); await page.goto('http://localhost:5199/?paused=1&ui=0&cam=chase&car=3&t=1000');
  await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 }); const all = [];
  for (let k = 0; k < 16; k++) { await page.evaluate((t) => window.__replay.seek(t), 1000 + k * 6); await page.waitForTimeout(250); const r = await page.evaluate(probe); const v = r.slice(0, 3).map((x) => +x.split(' ')[2]); all.push(...v.filter((x) => x < 0.6)); console.log(1000 + k * 6, v.join(' '), 'sky', r[5].split(' ')[2]); }
  all.sort((a, b) => a - b); console.log('mean', (all.reduce((a, b) => a + b, 0) / all.length).toFixed(3), 'median', all[all.length >> 1], 'p10', all[Math.floor(all.length * 0.1)], 'p90', all[Math.floor(all.length * 0.9)]);
} finally { await browser.close(); }
