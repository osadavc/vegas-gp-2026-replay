// See the UNPUBLISHED car in the running app: only this private browser gets blender/cars/redbull/out/ instead of public/models/cars. Nothing goes live.
// A query with photo=<key> puts the app's camera where the solved camera of that reference photo was (crop=x0,y0,x1,y1 in photo pixels, w=output width); photo keys as in match.py.
// node blender/cars/redbull/appshot.mjs out.png "t=100&cam=chase&car=3" [out2.png "..."] [--size 1600x900]
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '../../..');
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', path.join(root, 'tools/slot.py'), 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; }, [w, h] = opt('--size', '1600x900').split('x').map(Number);
const type = { '.json': 'application/json', '.glb': 'model/gltf-binary', '.webp': 'image/webp' }, served = new Set();
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] }); let bad = 0;
try {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  await page.route(/\/models\/cars\/redbull[^/]*$/, (r) => { const f = path.basename(new URL(r.request().url()).pathname), p = path.join(here, 'out', f); if (!fs.existsSync(p)) return r.fulfill({ status: 404, body: '' }); served.add(f); return r.fulfill({ body: fs.readFileSync(p), contentType: type[path.extname(f)] ?? 'application/octet-stream' }); });
  page.on('console', (m) => { if (m.type() === 'error') console.log('[console]', m.text().slice(0, 300)); }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
  const M = path.join(root, 'research/cars/redbull/measure'), rd = (f) => JSON.parse(fs.readFileSync(path.join(M, f))), C = { ...rd('cameras.json'), rear34L: rd('rear34L_camera.json'), baku: rd('baku_camera.json') }, wb = JSON.parse(fs.readFileSync(path.join(here, 'out/redbull.json'))).wheelbase * 1000;
  // at=x,y,z,tx,ty,tz,fov : free camera in the car's design frame, mm and degrees
  const look = ([x, y, z, a, b, d, fov]) => { const n = (v) => { const l = Math.hypot(...v); return v.map((q) => q / l); }, f = n([a - x, b - y, d - z]), g = [f[1], f[0], f[2]], rt = n([g[1], -g[0], 0]), dn = [g[1] * rt[2] - g[2] * rt[1], g[2] * rt[0] - g[0] * rt[2], g[0] * rt[1] - g[1] * rt[0]], bk = (v) => [v[1], v[0], v[2]]; return { wh: [w, h], f: h / 2 / Math.tan(fov * Math.PI / 360), pos: [x, y, z], R: [bk(rt), bk(dn), f] }; };
  for (let i = 0; i + 1 < args.length; i += 2) {
    const Q = new URLSearchParams(args[i + 1]), c = Q.get('at') ? look(Q.get('at').split(',').map(Number)) : C[Q.get('photo')]; let clip;
    if (Q.get('photo') && !c) throw new Error('photo keys: ' + Object.keys(C));
    if (c) { const [W, H] = c.wh, cr = (Q.get('crop') ?? `0,0,${W},${H}`).split(',').map(Number), k = Math.min(Number(Q.get('w') ?? 1500) / (cr[2] - cr[0]), 3000 / W); await page.setViewportSize({ width: Math.round(W * k), height: Math.round(H * k) }); clip = { x: cr[0] * k, y: cr[1] * k, width: (cr[2] - cr[0]) * k, height: (cr[3] - cr[1]) * k }; }
    else await page.setViewportSize({ width: w, height: h });
    await page.goto(`http://localhost:5199/?paused=1&${args[i + 1]}`, { waitUntil: 'domcontentloaded' });
    try { await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); } catch { bad = 1; console.log('NOT READY, capturing anyway'); }
    if (c) console.log('camera', await page.evaluate(([c, wb, n]) => {
      const e = window.__engine, car = e.field.cars.find((q) => q.root.name === `car_${n}`), T = car.root.matrixWorld.elements, D = (v) => { const a = [v[1], v[2], -v[0]]; return [0, 1, 2].map((j) => T[j] * a[0] + T[4 + j] * a[1] + T[8 + j] * a[2]); }, dot = (a, b) => a.reduce((s, v, j) => s + v * b[j], 0), X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
      const o = D([(c.pos[0] - wb / 2) / 1000, c.pos[1] / 1000, c.pos[2] / 1000]), pos = o.map((v, j) => v + T[12 + j]), f = D(c.R[2]), up = D(c.R[1]).map((v) => -v), q = 180 / Math.PI, y0 = [0, 1, 0].map((v, j) => v - f[1] * f[j]), roll = Math.atan2(dot(X(y0, up), f), dot(y0, up)) * q, dist = Math.hypot(...o);
      e.pose = [...pos, Math.atan2(f[0], f[2]) * q, Math.asin(Math.max(-1, Math.min(1, f[1]))) * q, roll, 2 * Math.atan(c.wh[1] / 2 / c.f) * q]; const near = Math.max(.1, dist > 12 ? dist - 9 : .1); Object.defineProperty(e.now, 'near', { get: () => near, set() {}, configurable: true }); return e.pose.map((v) => +v.toFixed(2)).join(' ');
    }, [c, wb, Q.get('car') ?? '3']));
    // tweak=<js> : runs with m(name, fn) over the materials of this car, for lighting tests only
    if (Q.get('tweak')) await page.evaluate(([n, js]) => { const car = window.__engine.field.cars.find((q) => q.root.name === `car_${n}`), m = (re, f) => car.root.traverse((o) => { for (const k of [o.material].flat()) if (k && new RegExp(re).test(k.name)) f(k); }); new Function('m', 'e', 'car', js)(m, window.__engine, car); }, [Q.get('car') ?? '3', Q.get('tweak')]);
    await page.waitForTimeout(c ? 2500 : 900); await page.screenshot({ path: args[i], ...(clip ? { clip } : {}) }); console.log(args[i]);
  }
  console.log('served from out/:', [...served].join(' ') || 'NOTHING: the app did not ask for this car');
} finally { await browser.close(); }
process.exit(bad);
