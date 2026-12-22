// Pictures of the running app with unpublished circuit files: node blender/env/circuit/preview.mjs out.png "t=..&pose=.." [...] [--size 1600x900] ; files build/test_<part>.glb replace /models/env/circuit_<part>.glb
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { existsSync, readFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }; const [width, height] = opt('--size', '1600x900').split('x').map(Number), B = new URL('./build/', import.meta.url).pathname;
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const page = await browser.newPage({ viewport: { width, height } }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  await page.route(/\/models\/env\/circuit[^/]*\.(glb|json|webp|png)/, (r) => { const n = r.request().url().split('/').pop().split('?')[0], f = B + n.replace(/^circuit/, 'test'); return existsSync(f) ? r.fulfill({ body: readFileSync(f), contentType: n.endsWith('json') ? 'application/json' : n.endsWith('glb') ? 'model/gltf-binary' : 'image/' + n.split('.').pop() }) : r.continue(); });
  const G = new URL('../../../data/geo/', import.meta.url).pathname;   // unpublished track and lamps
  await page.route(/\/data\/(track|floodlights|crowd_zones)\.json/, (r) => { const n = r.request().url().split('/').pop().split('?')[0].replace('.json', '_draft.json'); return existsSync(G + n) ? r.fulfill({ body: readFileSync(G + n), contentType: 'application/json' }) : r.continue(); });
  // trial of a shader line in this preview only: build/try_shader.json = [[part of the file name, text, new text], ...]
  const T = B + 'try_shader.json'; if (existsSync(T)) for (const [file, from, to] of JSON.parse(readFileSync(T))) await page.route((u) => u.pathname.endsWith(file), async (r) => { const q = await r.fetch(), t = await q.text(); if (!t.includes(from)) console.log('[try_shader] text not found in', file); await r.fulfill({ response: q, body: t.replace(from, () => to) }); });
  for (let i = 0; i + 1 < args.length; i += 2) {
    await page.goto(`http://localhost:5199/?paused=1&ui=0&${args[i + 1]}`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 60000 }).catch(() => console.log('not ready')); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 25000 }).catch(() => {});
    await page.waitForTimeout(700); await page.screenshot({ path: args[i] }); console.log(args[i].split('/').pop(), JSON.stringify(await page.evaluate(() => window.__stats ?? null)));
  }
} finally { await browser.close(); }
