// What blocks long frames: plays a stretch and lists the functions inside frames over 40 ms. node src/engine/dev/hitch.mjs [--secs 8] "t=1076&cam=tv&car=12"
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), i = args.indexOf('--secs'), secs = i < 0 ? 8 : Number(args.splice(i, 2)[1]);
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 }), cdp = await page.context().newCDPSession(page); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
  await page.goto(`http://localhost:5199/?ui=0&paused=1&${args[0]}`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(1500);
  await page.evaluate(() => { window.__f = []; let l = performance.now(); const f = (n) => { window.__f.push(n - l); l = n; requestAnimationFrame(f); }; requestAnimationFrame(f); window.__replay.play(); });
  await cdp.send('Profiler.start'); await page.waitForTimeout(secs * 1000); const { profile } = await cdp.send('Profiler.stop'), f = await page.evaluate(() => window.__f);
  const by = new Map(profile.nodes.map((x) => [x.id, x])), up = new Map(); for (const x of profile.nodes) for (const c of x.children ?? []) up.set(c, x.id);
  const name = (x) => `${x.callFrame.functionName || '(anon)'} ${x.callFrame.url.split('/').pop().split('?')[0]}:${x.callFrame.lineNumber + 1}`; let run = 0, chain = new Map(); const blocks = [];
  const end = () => { if (run > 12) blocks.push([run, [...chain].sort((a, b) => b[1] - a[1])]); run = 0; chain = new Map(); };
  profile.samples.forEach((id, k) => { const d = profile.timeDeltas[k] / 1000, n = by.get(id).callFrame.functionName; if (n === '(idle)' || n === '(program)') return end(); run += d; const seen = new Set(); for (let c = id; c !== undefined; c = up.get(c)) { const q = name(by.get(c)); if (!seen.has(q)) { seen.add(q); chain.set(q, (chain.get(q) ?? 0) + d); } } }); end();
  const g = f.slice(2).sort((a, b) => a - b); console.log(`${g.length} frames, p50 ${g[g.length >> 1].toFixed(1)}, p99 ${g[Math.floor(g.length * 0.99)].toFixed(1)}, over 25 ms: ${g.filter((x) => x > 25).length}, worst ${g.at(-1).toFixed(0)} ms`);
  for (const [ms, list] of blocks.sort((a, b) => b[0] - a[0]).slice(0, 9)) console.log(`${ms.toFixed(0)} ms: ` + list.filter(([q]) => !/^\((root|program)/.test(q)).slice(0, 14).map(([q, v]) => `${v.toFixed(0)} ${q}`).join(' | '));
} finally { await browser.close(); }
