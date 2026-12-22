// Screenshots of the running app: node tools/shot.mjs out.png "t=100&cam=chase&car=3" [out2.png "t=..."]... [--size 1600x900] [--url http://localhost:5199/]
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process';
if (!process.env.VEGAS_SLOT) {
  const r = spawnSync('python3', ['-I', new URL('./slot.py', import.meta.url).pathname, 'browser', '3', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } });
  process.exit(r.status ?? 1);
}
const args = process.argv.slice(2); const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; };
const [w, h] = opt('--size', '1600x900').split('x').map(Number); const base = opt('--url', 'http://localhost:5199/'); const wait = Number(opt('--timeout', '90')) * 1000;
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
let bad = 0;
try {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  page.on('console', (m) => { if (m.type() === 'error') console.log('[console]', m.text().slice(0, 400)); });
  page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 400)));
  for (let i = 0; i + 1 < args.length; i += 2) {
    const started = Date.now();
    await page.goto(`${base}?paused=1&${args[i + 1]}`, { waitUntil: 'domcontentloaded' });
    try { await page.waitForFunction(() => window.__READY__ === true, null, { timeout: wait }); } catch { bad = 1; console.log('NOT READY after', wait / 1000, 's; capturing anyway'); }
    // Complete picture: everything streamed in and the car whose camera fills the picture at full detail.
    try { await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }); } catch { bad = 1; console.log('NOT COMPLETE after 60 s; capturing anyway'); }
    await page.waitForTimeout(600); await page.screenshot({ path: args[i] });
    console.log(args[i], `${((Date.now() - started) / 1000).toFixed(1)}s`, JSON.stringify(await page.evaluate(() => window.__stats ?? null)));
  }
} finally { await browser.close(); }
process.exit(bad);
