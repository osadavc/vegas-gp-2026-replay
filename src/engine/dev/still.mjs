// The camera is nailed down while the race plays: whatever blinks without a car passing is a fault (shadows, reflections, lights, sorting).
// node src/engine/dev/still.mjs [--out dir] "t=300&car=1&cam=tv" ...   the camera stays where that moment puts it
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { writeFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), i = args.indexOf('--out'), out = i < 0 ? null : args.splice(i, 2)[1];
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await page.goto(`http://localhost:5199/?ui=0&paused=1&${args[0]}`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 });
  for (const [n, q] of args.entries()) {
    const p = Object.fromEntries(new URLSearchParams(q));
    await page.evaluate((p) => { const R = window.__replay; window.__engine.pose = null; R.pause(); if (p.car) R.setFocus(Number(p.car)); if (p.cam) R.setCamera(p.cam); R.seek(Number(p.t)); }, p); await page.waitForTimeout(1200);
    const res = await page.evaluate(async ([t]) => {
      const e = window.__engine, r = e.renderer, L = e.pipeline.ldr, next = () => new Promise((k) => requestAnimationFrame(k)), s = e.now, d = s.look.clone().sub(s.pos).normalize(), q = 180 / Math.PI;
      e.pose = [s.pos.x, s.pos.y, s.pos.z, Math.atan2(d.x, d.z) * q, Math.asin(d.y) * q, 0, s.fov]; await next(); await next(); await next();
      const w = L.width, h = L.height, buf = new Uint8Array(w * h * 4), F = 45; let a = null, b = null, last = null; const flips = new Uint8Array(w * h), lo = new Float32Array(w * h).fill(9), hi = new Float32Array(w * h).fill(-9);
      for (let k = 0; k < F; k++) { window.__replay.seek(t + k / 30); await next(); await next(); r.readRenderTargetPixels(L, 0, 0, w, h, buf); const g = new Float32Array(w * h); for (let q = 0; q < w * h; q++) { g[q] = (buf[q * 4] * .3 + buf[q * 4 + 1] * .59 + buf[q * 4 + 2] * .11) / 255; lo[q] = Math.min(lo[q], g[q]); hi[q] = Math.max(hi[q], g[q]); }
        if (a && b) for (let q = 0; q < w * h; q++) { const x = b[q] - a[q], y = g[q] - b[q]; if (x * y < 0 && Math.min(Math.abs(x), Math.abs(y)) > .02) flips[q]++; } a = b; b = g; last = buf.slice(); }
      e.pose = null; const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const c = cv.getContext('2d'), im = c.createImageData(w, h); let bad = 0; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const q = y * w + x, o = ((h - 1 - y) * w + x) * 4, z = flips[q] >= 6; if (z) bad++; for (let i = 0; i < 3; i++) im.data[o + i] = z ? [255, 0, 220][i] : last[q * 4 + i]; im.data[o + 3] = 255; }
      c.putImageData(im, 0, 0); return { share: bad / (w * h), img: cv.toDataURL('image/jpeg', .88) };
    }, [Number(p.t)]);
    if (out) writeFileSync(`${out}/s${n}.jpg`, Buffer.from(res.img.split(',')[1], 'base64')); console.log(q.padEnd(28), 'blinks with a still camera', (res.share * 100).toFixed(2), '%');
  }
} finally { await browser.close(); }
