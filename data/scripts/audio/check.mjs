/** Integration smoke test. Start the replay, then run node data/scripts/audio/check.mjs.
 * Measures the real post-compressor output, including crowd and scheduled effects.
 * Radio streams are external, so skip them for this local test.
 */
import assert from 'node:assert/strict';
import { chromium } from 'playwright';

const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'],
});
try {
  const page = await browser.newPage({ viewport: { width: 1024, height: 640 } });
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.addInitScript(() => localStorage.setItem('vegas-sound', JSON.stringify({ radio: false })));
  await page.goto((process.argv[2] ?? 'http://localhost:5199/') + '?paused=1&t=0&cam=tv', { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__READY__, null, { timeout: 60000 });
  await page.mouse.click(350, 340);
  await page.waitForFunction(() => window.__sound?.stats?.t != null);
  await page.evaluate(() => {
    const s = window.__sound;
    window.faults = 0;
    s.node.addEventListener('processorerror', () => window.faults++);
    window.meter = s.ctx.createAnalyser();
    window.meter.fftSize = 2048;
    s.limiter.connect(window.meter);
    window.effectsMeter = s.ctx.createAnalyser();
    window.effectsMeter.fftSize = 4096;
    s.scene.fx.connect(window.effectsMeter);
  });
  const loaded = await page.evaluate(() => [...window.__sound.scene.buffers.keys()]);
  for (const name of ['latch', 'wheel', 'hub', 'release', 'drop', 'reaction', 'shell1', 'shell2']) {
    assert.ok(loaded.includes(name), 'Missing effect ' + name);
  }

  const check = async (label, audible) => {
    await page.waitForTimeout(700);
    const { peak, t, faults } = await page.evaluate(async () => {
      const samples = new Float32Array(window.meter.fftSize);
      let peak = 0;
      for (let i = 0; i < 10; i++) {
        window.meter.getFloatTimeDomainData(samples);
        for (const s of samples) peak = Math.max(peak, Math.abs(s));
        await new Promise((resolve) => setTimeout(resolve, 40));
      }
      return { peak, t: window.__sound.stats.t, faults: window.faults };
    });
    console.log(label, 't', t.toFixed(2), 'peak', peak.toFixed(4));
    assert.equal(faults, 0, 'worklet failed');
    assert.ok(Number.isFinite(peak) && peak < 1, label + ' invalid audio or overload');
    assert.ok(audible ? peak > 0.003 : peak < 0.0001, label + ' unexpected signal level');
    return t;
  };

  await check('paused on grid', false);
  await page.evaluate(() => window.__replay.play());
  await check('TV launch', true);
  await page.keyboard.press('m');
  await check('mute', false);
  await page.keyboard.press('m');
  await check('unmute', true);
  // Lawson stops at 1878.98. Measure the effects bus separately so an
  // audible engine cannot disguise a silent wheel change.
  await page.evaluate(() => {
    const r = window.__replay;
    r.setCamera('cockpit');
    r.setFocus(30);
    r.seek(1878.45);
  });
  const pitPeak = await page.evaluate(async () => {
    const samples = new Float32Array(window.effectsMeter.fftSize);
    let peak = 0;
    const until = performance.now() + 3100;
    do {
      window.effectsMeter.getFloatTimeDomainData(samples);
      for (const v of samples) peak = Math.max(peak, Math.abs(v));
      await new Promise((resolve) => setTimeout(resolve, 40));
    } while (performance.now() < until);
    return peak;
  });
  assert.ok(pitPeak > 0.01 && Number.isFinite(pitPeak), 'pit crew effects missing');
  await page.evaluate(() => {
    const r = window.__replay;
    r.setCamera('cockpit');
    r.setFocus(44);
    r.seek(4036);
  });
  const t = await check('seek to Ferrari', true);
  assert.ok(t > 4036 && t < 4039);
  await page.evaluate(() => window.__replay.pause());
  await check('pause near contact', false);
  await page.evaluate(() => {
    const r = window.__replay;
    r.setCamera('chase');
    r.seek(35);
    r.setRate(8);
    r.play();
  });
  await check('fast forward', false);
  await page.evaluate(() => window.__replay.setRate(1));
  await check('chase after fast forward', true);
  await page.evaluate(() => {
    const r = window.__replay;
    r.setCamera('tv');
    r.setFocus(3);
    r.seek(5262);
  });
  await check('finish', true);
  await page.evaluate(() => window.__replay.pause());
  await check('pause during fireworks', false);
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
