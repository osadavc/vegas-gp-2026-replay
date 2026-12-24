// node src/engine/dev/responsiveness.mjs [width height dpr]
// Keep the panels, small camera, sound and automatic quality on, like a normal laptop session.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const [width = 1600, height = 900, deviceScaleFactor = 2] = process.argv.slice(2).map(Number);
const browser = await chromium.launch({ channel: 'chrome', args: ['--use-angle=metal', '--enable-gpu', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor });
  await page.addInitScript(() => localStorage.setItem('vegas-sound', JSON.stringify({ radio: false })));
  page.on('pageerror', (err) => { console.error(err); process.exitCode = 1; });
  page.on('console', (m) => { if (m.type() === 'error') console.error(m.text().slice(0, 250)); });
  await page.goto('http://localhost:5199/?auto=1&t=1080&paused=1', { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__STREAMED__, null, { timeout: 60000 });
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Performance.enable');
  const cpu = async () => (await cdp.send('Performance.getMetrics')).metrics.find((m) => m.name === 'TaskDuration').value;
  async function measure(name, action) {
    const start = await cpu();
    await page.evaluate(() => {
      const e = window.__engine, tick = e.tick, t = e.lastT, before = performance.now(), intervals = [];
      let last, id;
      id = requestAnimationFrame(function sample(at) {
        if (last) intervals.push(at - last);
        last = at;
        id = requestAnimationFrame(sample);
      });
      window.finishSample = () => {
        cancelAnimationFrame(id);
        intervals.sort((a, b) => a - b);
        const ms = performance.now() - before;
        return {
          elapsed: Math.round(ms), draws: e.tick - tick, fps: +((e.tick - tick) * 1000 / ms).toFixed(1),
          p95: Math.round(intervals[Math.floor(intervals.length * 0.95)]), worst: Math.round(intervals.at(-1)),
          over50ms: intervals.filter((n) => n > 50).length, raceSeconds: +(e.lastT - t).toFixed(2),
          width: e.pipeline.width, tier: window.__stats?.tier ?? e.quality.tier, audio: e.sound.ctx?.state,
        };
      };
    });
    await action();
    const result = await page.evaluate(() => window.finishSample());
    console.log(name, { ...result, mainThreadPct: Math.round((await cpu() - start) * 100000 / result.elapsed) });
    return result;
  }
  await page.waitForTimeout(1500);
  const idle = await measure('paused', () => page.waitForTimeout(2000));
  assert.equal(idle.draws, 0);
  await page.keyboard.press('Space');
  await page.waitForTimeout(1200);
  const playing = await measure('playing', () => page.waitForTimeout(4500));
  assert.ok(playing.raceSeconds > 4 && playing.raceSeconds < 5, 'playback clock drifted');
  assert.equal(playing.audio, 'running');
  const box = await page.getByRole('slider', { name: 'Race timeline' }).boundingBox();
  await measure('scrub', async () => {
    const y = box.y + box.height * 0.6;
    await page.mouse.move(box.x + box.width * 0.21, y);
    await page.mouse.down();
    await page.mouse.move(box.x + box.width * 0.81, y, { steps: 50 });
    await page.mouse.up();
  });
  await page.waitForTimeout(1000);
  assert.ok(await page.evaluate(() => {
    const e = window.__engine, { tStart, tEnd } = e.sampler.race;
    return !e.preview && Math.abs(e.lastT - tStart - (tEnd - tStart) * 0.81) < 10;
  }), 'drag did not commit the final position');
  await page.keyboard.press('Space');
  await page.waitForTimeout(2000);
  const paused = await measure('paused after drag', () => page.waitForTimeout(1500));
  assert.equal(paused.draws, 0);
  assert.equal(paused.audio, 'suspended');

  // A sleeping scene must still respond to one-off changes and settle again.
  await page.keyboard.press('9');
  await page.waitForFunction(() => window.__engine.mode === 'orbit' && !window.__engine.needsFrame);
  const position = () => page.evaluate(() => window.__engine.camera.position.toArray());
  const before = await position();
  await page.mouse.move(width / 2, height / 2);
  await page.mouse.down();
  await page.mouse.move(width * 0.65, height * 0.45, { steps: 5 });
  await page.mouse.up();
  await page.waitForTimeout(200);
  const after = await position();
  assert.notDeepEqual(after, before, 'orbit did not move');
  await page.mouse.wheel(0, 300);
  await page.waitForTimeout(200);
  assert.notDeepEqual(await position(), after, 'zoom did not move');
  await page.setViewportSize({ width: 1000, height: 640 });
  await page.waitForFunction(() => window.__engine.camera.aspect === 1000 / 640);
  await page.keyboard.press('o');
  await page.waitForFunction(() => !document.querySelector('main canvas'));
  await page.keyboard.press('o');
  await page.waitForFunction(() => {
    const out = document.querySelector('main canvas');
    return out && out === window.__engine.smallOut && out.width === window.__engine.smallTarget.width;
  });
  await page.evaluate(() => { window.__replay.setFocus(44); window.__replay.setCamera('cockpit'); window.__replay.seek(4036); });
  await page.waitForFunction(() => {
    const e = window.__engine;
    return e.as === 'cockpit' && e.lastT === 4036 && e.field.cars[e.who].driver.number === 44 && !e.needsFrame;
  });
  console.log('Paused controls and car loading passed.');
} finally { await browser.close(); }
