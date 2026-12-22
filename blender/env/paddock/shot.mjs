// Screenshots of the running app with the unpublished files of build/preview (--live = the published ones): node blender/env/paddock/shot.mjs out.png "t=100&cam=chase&car=3" [out2.png "t=..."]... [--size 1600x900] [--url http://localhost:5199/]
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process'; import { existsSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
if (!process.env.VEGAS_SLOT) {
  const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } });
  process.exit(r.status ?? 1);
}
const args = process.argv.slice(2); const live = args.includes('--live'); if (live) args.splice(args.indexOf('--live'), 1); const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }; const PREVIEW = opt('--from', fileURLToPath(new URL('./build/preview/', import.meta.url)));
const [w, h] = opt('--size', '1600x900').split('x').map(Number); const base = opt('--url', 'http://localhost:5199/'); const wait = Number(opt('--timeout', '90')) * 1000;
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
let bad = 0;
try {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  if (!live) await page.route(/\/models\/env\/(paddock|trackside|safetycar)[^/]*$/, (r) => { const f = PREVIEW + new URL(r.request().url()).pathname.split('/').pop(); return existsSync(f) ? r.fulfill({ path: f, contentType: f.endsWith('json') ? 'application/json' : 'model/gltf-binary' }) : r.continue(); });
  page.on('console', (m) => { if (m.type() === 'error') console.log('[console]', m.text().slice(0, 400)); });
  if (process.env.NET) page.on('response', (r) => /trackside|paddock|safetycar/.test(r.url()) && console.log(r.status(), r.url().slice(-60)));
  page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 400)));
  for (let i = 0; i + 1 < args.length; i += 2) {
    const started = Date.now();
    await page.goto(`${base}?paused=1&${args[i + 1]}`, { waitUntil: 'domcontentloaded' });
    try { await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: wait }); } catch { bad = 1; console.log('NOT READY after', wait / 1000, 's; capturing anyway'); }
    await page.waitForTimeout(Number(process.env.EXTRA ?? 600)); if (process.env.EVAL) console.log(await page.evaluate(process.env.EVAL)); await page.screenshot({ path: args[i] });
    console.log(args[i], `${((Date.now() - started) / 1000).toFixed(1)}s`, JSON.stringify(await page.evaluate(() => window.__stats ?? null)));
  }
} finally { await browser.close(); }
process.exit(bad);
