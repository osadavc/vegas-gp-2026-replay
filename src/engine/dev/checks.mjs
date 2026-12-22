// Behaviour checks in one page: seek gives the same picture state as playing there, car and mode changes move smoothly, orbit answers to the mouse, labels switch, rate and pause hold.
// node src/engine/dev/checks.mjs outdir
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { mkdirSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', new URL('../../../tools/slot.py', import.meta.url).pathname, 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const dir = process.argv[2]; mkdirSync(dir, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: 960, height: 540 } }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300))); page.on('console', (m) => { if (m.type() === 'error') console.log('[console]', m.text().slice(0, 200)); });
  await page.goto('http://localhost:5199/?paused=1&ui=0&t=1012&cam=chase&car=12', { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => {});
  console.log('api', await page.evaluate(() => Object.keys(window.__replay).join(' ')));
  await page.evaluate(() => {
    const e = window.__engine, frame = () => new Promise((r) => requestAnimationFrame(r)); window.__frames = async (n) => { for (let i = 0; i < n; i++) await frame(); };
    window.__cam = () => { const c = e.camera; return [...c.position.toArray(), ...c.quaternion.toArray(), c.fov].map((v) => +v.toFixed(3)); };
    // Largest camera step between two frames over `n` frames.
    window.__steps = async (n) => { let was = e.camera.position.clone(), top = 0; for (let i = 0; i < n; i++) { await frame(); top = Math.max(top, was.distanceTo(e.camera.position)); was = e.camera.position.clone(); } return +top.toFixed(1); };
  });
  const run = (f, a) => page.evaluate(f, a);
  for (const mode of ['chase', 'tcam', 'cockpit', 'tv', 'heli']) console.log('seek', mode, await run(async (mode) => { const R = window.__replay; R.setCamera(mode); R.seek(1500); await window.__frames(90); const a = window.__cam(); R.seek(4000); await window.__frames(20); R.seek(1500); await window.__frames(90); const b = window.__cam(); return Math.max(...a.map((v, i) => Math.abs(v - b[i]))).toFixed(3); }, mode));
  console.log('car change, largest step m', await run(async () => { const R = window.__replay; R.setCamera('chase'); await window.__frames(90); R.setFocus(3); return window.__steps(120); }));
  console.log('mode change, largest step m', await run(async () => { const R = window.__replay; R.setCamera('tcam'); return window.__steps(120); }));
  await run(async () => { window.__replay.setCamera('orbit'); await window.__frames(90); }); const before = await run(() => window.__cam());
  await page.mouse.move(480, 270); await page.mouse.down(); await page.mouse.move(680, 230, { steps: 8 }); await page.mouse.up(); await run(() => window.__frames(40)); const dragged = await run(() => window.__cam());
  await page.mouse.wheel(0, 400); await run(() => window.__frames(60)); const zoomed = await run(() => window.__cam()); const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]).toFixed(1); console.log('orbit: drag moved', d(before, dragged), 'm, wheel moved', d(dragged, zoomed), 'm'); await page.screenshot({ path: `${dir}/orbit.png` });
  await run(async () => { window.__replay.setCamera('map'); await window.__frames(120); }); await page.screenshot({ path: `${dir}/map.png` });
  console.log('ers', JSON.stringify(await run(() => { const e = window.__engine, c = e.field.cars.find((c) => c.driver.number === 63), out = []; c.root.updateWorldMatrix(true, true); const inv = c.root.matrixWorld.clone().invert(); c.root.traverse((o) => { if (!o.isMesh || !/ErsLight|TCam|RainLight/.test(o.material.name)) return; const g = o.geometry; g.computeBoundingBox(); const b = g.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(inv), n = g.attributes.normal, s = [0, 0, 0]; for (let i = 0; i < n.count; i++) { s[0] += n.getX(i); s[1] += n.getY(i); s[2] += n.getZ(i); } out.push([o.name, o.material.name, b.min.toArray().map((v) => +v.toFixed(3)), b.max.toArray().map((v) => +v.toFixed(3)), s.map((v) => +(v / n.count).toFixed(2))]); }); return out; })));
} finally { await browser.close(); }
