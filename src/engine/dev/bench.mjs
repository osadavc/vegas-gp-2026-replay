// Honest frame rates: node src/engine/dev/bench.mjs [--size 1600x900] [--dpr 1] [--secs 5] "t=100&cam=tv" "t=100&cam=cockpit" ...
// Headless Chrome with vsync and the frame limit off, replay running, real GPU (Metal). Reports the mean, the slowest 1% and draw statistics.
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; };
const [width, height] = opt('--size', '1600x900').split('x').map(Number), dpr = Number(opt('--dpr', '1')), secs = Number(opt('--secs', '5')), settle = Number(opt('--settle', '6'));
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
try {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: dpr });
  page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  for (const q of args) {
    await page.goto(`http://localhost:5199/?${q}&ui=0`, { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }).catch(() => console.log('not ready'));
    await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(Math.min(settle, 2) * 1000);
    const r = await page.evaluate((ms) => new Promise((done) => { const d = []; let last = performance.now(); const end = last + ms; const f = (n) => { d.push(n - last); last = n; n < end ? requestAnimationFrame(f) : done(d); }; requestAnimationFrame(f); }), secs * 1000);
    r.shift(); r.sort((a, b) => a - b); const mean = r.reduce((a, b) => a + b, 0) / r.length, p99 = r[Math.floor(r.length * 0.99)];
    console.log(q.padEnd(34), `${(1000 / mean).toFixed(0)} fps mean`, `${mean.toFixed(2)} ms`, `p99 ${p99.toFixed(1)} ms`, `worst ${r.at(-1).toFixed(0)} ms`, JSON.stringify(await page.evaluate(() => window.__stats)));
  }
} finally { await browser.close(); }
