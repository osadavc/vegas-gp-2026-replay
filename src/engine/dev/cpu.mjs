// CPU profile of the running replay, self time per function in ms per frame. node src/engine/dev/cpu.mjs "t=1012&cam=tcam&car=12"
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { loadavg } from 'node:os';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 }), cdp = await page.context().newCDPSession(page); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 });
  for (const q of process.argv.slice(2)) {
    await page.goto(`http://localhost:5199/?${q}&ui=0`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(1500);
    await page.evaluate(() => { window.__n = 0; const f = () => { window.__n++; requestAnimationFrame(f); }; requestAnimationFrame(f); }); await cdp.send('Profiler.start'); await page.waitForTimeout(3000); const { profile } = await cdp.send('Profiler.stop'), n = await page.evaluate(() => window.__n);
    const self = new Map(), total = new Map(), by = new Map(profile.nodes.map((x) => [x.id, x])), up = new Map(); for (const x of profile.nodes) for (const c of x.children ?? []) up.set(c, x.id);
    const name = (x) => `${x.callFrame.functionName || '(anonymous)'} ${x.callFrame.url.split('/').pop().split('?')[0]}:${x.callFrame.lineNumber + 1}`;
    profile.samples.forEach((id, i) => { const d = profile.timeDeltas[i] / 1000 / n, x = by.get(id); self.set(name(x), (self.get(name(x)) ?? 0) + d); const seen = new Set(); for (let c = id; c !== undefined; c = up.get(c)) { const k = name(by.get(c)); if (!seen.has(k)) { seen.add(k); total.set(k, (total.get(k) ?? 0) + d); } } });
    const top = (m, k) => [...m].sort((a, b) => b[1] - a[1]).filter(([x]) => !/^\((root|program|idle)\)/.test(x)).slice(0, k).map(([x, v]) => `${v.toFixed(2)} ${x}`).join('\n  ');
    console.log(`\n== ${q}  load ${loadavg()[0].toFixed(1)}  ${(n / 3).toFixed(0)} fps, idle ${(self.get('(idle) :0') ?? 0).toFixed(2)} program ${(self.get('(program) :0') ?? 0).toFixed(2)} ms\nself:\n  ${top(self, 24)}\nwith callees:\n  ${top(total, 30)}`);
  }
} finally { await browser.close(); }
