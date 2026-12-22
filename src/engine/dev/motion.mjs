// Watches the race: plays a moment frame by frame at 60 per second and marks what blinks (gets brighter and darker again, over and over).
// node src/engine/dev/motion.mjs [--out dir] [--frames 30] "t=300&car=1&cam=tv" ...
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { writeFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }, out = opt('--out', null), frames = Number(opt('--frames', 30));
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await page.goto(`http://localhost:5199/?ui=0&paused=1&${args[0]}`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 });
  for (const [n, q] of args.entries()) {
    const p = Object.fromEntries(new URLSearchParams(q));
    await page.evaluate((p) => { const R = window.__replay; R.pause(); if (p.car) R.setFocus(Number(p.car)); if (p.cam) R.setCamera(p.cam); R.seek(Number(p.t)); }, p); await page.waitForTimeout(1200);
    const res = await page.evaluate(async ([t, frames]) => {
      const e = window.__engine, r = e.renderer, L = e.pipeline.ldr, w = L.width, h = L.height, buf = new Uint8Array(w * h * 4), next = () => new Promise((k) => requestAnimationFrame(k)); let a = null, b = null, last = null; const flips = new Uint8Array(w * h), seen = new Float32Array(w * h);
      for (let k = 0; k < frames; k++) {
        window.__replay.seek(t + k / 60); await next(); await next(); r.readRenderTargetPixels(L, 0, 0, w, h, buf); const g = new Float32Array(w * h); for (let q = 0; q < w * h; q++) g[q] = (buf[q * 4] * 0.3 + buf[q * 4 + 1] * 0.59 + buf[q * 4 + 2] * 0.11) / 255;
        if (a && b) for (let q = 0; q < w * h; q++) { const d1 = b[q] - a[q], d2 = g[q] - b[q]; if (d1 * d2 < 0 && Math.min(Math.abs(d1), Math.abs(d2)) > 0.045) { flips[q]++; seen[q] += Math.min(Math.abs(d1), Math.abs(d2)); } }
        a = b; b = g; last = buf.slice();
      }
      const need = Math.round((frames - 2) * 0.3), cv = document.createElement('canvas'); cv.width = w; cv.height = h; const c = cv.getContext('2d'), im = c.createImageData(w, h); let bad = 0;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const q = y * w + x, o = ((h - 1 - y) * w + x) * 4, z = flips[q] >= need; if (z) bad++; for (let i = 0; i < 3; i++) im.data[o + i] = z ? [255, 0, 220][i] : last[q * 4 + i]; im.data[o + 3] = 255; }
      c.putImageData(im, 0, 0); return { share: bad / (w * h), img: cv.toDataURL('image/jpeg', 0.88) };
    }, [Number(p.t), frames]);
    if (out) writeFileSync(`${out}/m${String(n).padStart(2, '0')}.jpg`, Buffer.from(res.img.split(',')[1], 'base64')); console.log(q.padEnd(28), 'blinking', (res.share * 100).toFixed(2), '%');
  }
} finally { await browser.close(); }
