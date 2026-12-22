// node src/engine/dev/dbg.mjs out.png "t=..&cam=.." "js run in the page before the picture (window.__engine is there)" [--size 1280x720] [--free: no 60 Hz cap] [--early: do not wait for the complete picture]
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2).filter((a) => a !== '--free' && a !== '--early'), free = process.argv.includes('--free') ? ['--disable-gpu-vsync', '--disable-frame-rate-limit'] : [], i = args.indexOf('--size'), [width, height] = (i < 0 ? '1280x720' : args.splice(i, 2)[1]).split('x').map(Number);
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', ...free] });
try {
  const page = await browser.newPage({ viewport: { width, height } });
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) console.log('[console]', m.text().slice(0, 300)); }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  for (let k = 0; k + 2 < args.length + 1 && args[k + 1] !== undefined; k += 3) {
    await page.goto(`http://localhost:5199/?${args[k + 1]}&paused=1&ui=0`, { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 }).catch(() => console.log('not ready'));
    if (!process.argv.includes('--early')) await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => console.log('not complete'));
    await page.waitForTimeout(500); if (args[k + 2]) console.log(JSON.stringify(await page.evaluate(args[k + 2])));
    await page.waitForTimeout(500); await page.screenshot({ path: args[k] }); console.log(args[k]);
  }
} finally { await browser.close(); }
