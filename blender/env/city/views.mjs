// Many camera poses from one page load: node views.mjs poses.json outdir [--size 1280x720]   poses: [{id, t, pose:[x,y,z,yaw,pitch,roll,fov], car, cam}]
import { chromium } from 'playwright'; import { spawnSync } from 'node:child_process'; import { mkdirSync, readFileSync } from 'node:fs';
if (!process.env.VEGAS_SLOT) { const r = spawnSync('python3', ['-I', '/Users/osadavc/Documents/Projects/randoms/f1-explore/tools/slot.py', 'browser', '2', process.execPath, ...process.argv.slice(1)], { stdio: 'inherit', env: { ...process.env, VEGAS_SLOT: '1' } }); process.exit(r.status ?? 1); }
const args = process.argv.slice(2), i = args.indexOf('--size'), [w, h] = (i < 0 ? '1280x720' : args.splice(i, 2)[1]).split('x').map(Number), [file, dir] = args, list = JSON.parse(readFileSync(file, 'utf8')); mkdirSync(dir, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: { width: w, height: h } }); page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300))); page.on('console', (m) => { if (m.type() === 'error') console.log('[console]', m.text().slice(0, 300)); });
  // The dev server reloads the page when anybody saves an engine file: every view checks for that and prepares the page again.
  const prepare = async () => {
    await page.goto(`http://localhost:5199/?paused=1&ui=0&t=${list[0].t ?? 300}&cam=tcam&pose=0,20,0,0,0,0,50`, { waitUntil: 'domcontentloaded' }); await page.waitForFunction(() => window.__READY__ === true, null, { timeout: 90000 }); await page.waitForFunction(() => window.__STREAMED__ === true, null, { timeout: 60000 }).catch(() => console.log('not streamed')); await page.waitForTimeout(2500);
  // TRY="glb,lights": show unpublished files (paths from the project root) before they go live
  if (process.env.TRY) console.log(await page.evaluate(async ([glbs, lights]) => {
    const e = window.__engine, out = [];
    for (const file of glbs) { const c = { file, base: 'city', priority: 0, viewDistance: Infinity, group: null, sphere: e.env.chunks[0].sphere.clone(), receive: false }; e.env.chunks.push(c); await e.env.loadChunk(c); out.push(file + ' ' + !!c.group); }
    if (lights) { const m = await import(/* @vite-ignore */ '/blender/env/city/engine/showlights.ts'), s = new m.ShowLights(), o = await s.load(lights); e.env.group.add(o); s.update(300); window.__lights = s; out.push('lights ' + o.geometry.drawRange.count); }
    if (lights) { const m = await import(/* @vite-ignore */ '/blender/env/city/engine/fireworks.ts'), f = new m.Fireworks(); e.env.group.add(f.mesh); window.__fire = f; }
    return out.join(', ');
  }, [process.env.TRY.split(',').filter((f) => f.endsWith('.glb')), process.env.TRY.split(',').find((f) => f.endsWith('.bin'))]));
    await page.evaluate(() => { window.__engine.__prepared = true; });
  };
  await prepare();
  console.log('chunks not loaded:', JSON.stringify(await page.evaluate(() => window.__engine.env.chunks.filter((c) => !c.group).map((c) => c.file))));
  let was = null;
  for (const v of list) {
    for (let go = 0; go < 4; go++) {
      try {
        if (!await page.evaluate(() => window.__engine?.__prepared === true)) { console.log('page was reloaded, preparing again'); await prepare(); was = null; }
        const jump = await page.evaluate(async ([v, was]) => { const e = window.__engine; e.pose = v.pose ?? null; if (v.sphere) { const a = await import(/* @vite-ignore */ '/src/engine/cars/assets.ts'), f = '/models/env/city_sphere_' + v.sphere + '.webp', x = await a.loadTexture(f, 2048); x.wrapS = 1000; e.env.show.pictures.set(f, x); e.env.show.programme = { scenes: [{ t: -100, kind: 'picture', file: f }] }; } window.__fire?.update(v.t ?? 0); window.__lights?.update(v.t ?? 0); if (v.cam) window.__replay.setCamera(v.cam); if (v.car) window.__replay.setFocus(v.car); if (v.t !== undefined && v.t !== was) { window.__replay.seek(v.t); return true; } return false; }, [v, was]); was = v.t ?? was;
        await page.waitForTimeout(jump ? 1300 : 500); await page.screenshot({ path: `${dir}/${v.id}.jpg`, type: 'jpeg', quality: 92 });
        if (await page.evaluate(() => window.__engine?.__prepared === true)) break;
      } catch (e) { console.log('again:', String(e).slice(0, 120)); await page.waitForTimeout(1500); was = null; }
    }
  }
  console.log(list.length, 'views', JSON.stringify(await page.evaluate(() => window.__stats ?? null)));
} finally { await browser.close(); }
