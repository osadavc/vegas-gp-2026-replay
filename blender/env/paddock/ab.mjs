// What the paddock files cost per frame: the same view, uncapped, with and without them in turn (robust against other programs on the machine).
// python3 -I tools/slot.py browser 2 node blender/env/paddock/ab.mjs "t=1900&cam=tv" ...
import { chromium } from 'playwright';
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  for (const q of process.argv.slice(2)) {
    await page.goto(`http://localhost:5199/?${q}&ui=0`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 90000 }); await page.waitForTimeout(1500);
    const r = await page.evaluate(async (t0) => {
      const e = window.__engine, find = (o, d = 0) => { if (!o || typeof o !== 'object' || d > 2) return null; for (const k of Object.keys(o)) { const v = o[k]; if (v && v.chunks && Array.isArray(v.chunks) && v.chunks[0] && 'viewDistance' in v.chunks[0]) return v; } for (const k of Object.keys(o)) { if (/scene|renderer|camera/.test(k)) continue; const f = find(o[k], d + 1); if (f) return f; } return null; };
      const env = find(e); if (!env) return 'environment not found: ' + Object.keys(e).join(',');
      const names = (c) => { const n = []; c.group?.traverse((o) => n.push(o.name)); return n.join(' '); }, mine = env.chunks.filter((c) => /paddock_|trackside_|M_TrackArt|M_PadFlat/.test(names(c) + JSON.stringify(c.file ?? c.url ?? c.name ?? ''))), old = mine.map((c) => c.viewDistance);
      const run = (ms) => new Promise((k) => { const d = []; let l = performance.now(); const end = l + ms, f = (n) => { d.push(n - l); l = n; n < end ? requestAnimationFrame(f) : k(d.slice(2)); }; requestAnimationFrame(f); }), med = (a) => a.sort((x, y) => x - y)[a.length >> 1], on = [], off = [];
      for (let i = 0; i < 6; i++) { window.__replay.seek(t0); await run(200); on.push(med(await run(900))); mine.forEach((c) => c.viewDistance = -Infinity); window.__replay.seek(t0); await run(200); off.push(med(await run(900))); mine.forEach((c, j) => c.viewDistance = old[j]); }
      return { files: mine.length, with: +med(on).toFixed(2), without: +med(off).toFixed(2), on: on.map((x) => +x.toFixed(1)), off: off.map((x) => +x.toFixed(1)) };
    }, Number(new URLSearchParams(q).get('t')));
    console.log(q.padEnd(28), JSON.stringify(r));
  }
} finally { await browser.close(); }
