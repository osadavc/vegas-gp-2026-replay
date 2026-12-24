import { bigPicture, smallPicture } from '../onboard';
import * as THREE from 'three';
import { advanceClock, clock, useReplay } from '../store';
import type { CameraMode } from '../types';
import { copyShot, Director, makeShot, type Shot } from './camera/director';
import { uploadInStrips } from './cars/assets';
import { CarField } from './cars/field';
import { CarSampler } from './cars/state';
import { clamp, smooth } from './core/math';
import { EASE, pickQuality, type Quality } from './core/quality';
import { TrackMath } from './core/track';
import { skipRepeatedArrays } from './core/uniforms';
import { Environment } from './env/environment';
import { Floodlights, LAYER } from './env/floodlights';
import { addRoadAttribute, placeholderCircuit, RacingLine } from './env/road';
import { Sky } from './env/sky';
import { mapLine, valley } from './env/ground';
import { Fireworks } from './env/fireworks';
import { LightPanels } from './env/panels';
import { ShowLights } from './env/showlights';
import { Labels } from './labels';
import { Mirrors } from './render/mirrors';
import { MOVERS, Pipeline } from './render/pipeline';
import { Smoke } from './render/smoke';
import { RaceSound } from '../audio';
import { makeAmbientMap, ReflectionProbe } from './render/probe';
import { film, makeGrainTexture, shared, TAILS } from './render/shading';

/** Read off the streaks in the onboard footage: wall lettering at 196 km/h smears by about 40 px. */
const SHUTTER = 1 / 100;
/** Trackside cameras: point lights behind a panned car (tsn_extended 812, 435) draw streaks of about 40 px in 1280, a metre of travel at 200 km/h. */
const SHUTTER_TV = 1 / 60;

/** Opening of a broadcast zoom in metres by its angle of view: 2/3 inch camera, wide open (f/1.8 to f/3). Estimated from lens data, checked against the soft backgrounds of tsn_extended 850 and 780. */
const opening = (fov: number) => { const focal = 0.0027 / Math.tan((fov * Math.PI) / 360); return focal / (focal < 0.03 ? 1.8 : focal < 0.1 ? 1.9 : 1.9 + (focal - 0.1) * 11); };

/** `?pose=x,y,z,yaw,pitch,roll,fov` pins the camera: metres and degrees, yaw 0 = +Z and turning left (towards +X), pitch up, roll clockwise, fov vertical. */
function pinned() {
  const v = new URLSearchParams(location.search).get('pose')?.split(',').map(Number);
  return v && v.length >= 5 && v.every(Number.isFinite) ? v : null;
}

const v3 = new THREE.Vector3();

declare global {
  interface Window {
    __READY__?: boolean;
    __replay?: Record<string, unknown>;
    __sound?: RaceSound;
    __stats?: { fps: number; calls: number; triangles: number; ms: number; scale: number; tier: string };
  }
}

/** Show light seen in the race video behind the fences: green at the Heineken stands, magenta round the Sphere, violet towards the Strip. x, road height, z, reach, colour. */
const ON_CAR_MODE = /tcam|nose|rear|visor|cockpit/;
const MAGENTA = [1, 0.06, 0.62], VIOLET = [0.50, 0.12, 1];
function setZoneGlow() {
  const G = [0.05, 1, 0.16], M = MAGENTA, V = [0.45, 0.16, 1], P = [1, 0.18, 0.62], H = VIOLET;
  const zones: [number, number, number, number, number[], number][] = [
    [30, 5, -200, 130, G, 0.90], [25, 5, -350, 130, G, 0.75], [160, 7, -90, 110, G, 0.40], [180, 3, -1070, 150, M, 0.34], [375, 2, -1160, 130, M, 0.40], [312, 2, -1300, 120, M, 0.34], [-420, 8, -1290, 220, V, 0.28],
    // The Strip: pink from the casino fronts and screens.
    // Harmon: violet flood from the right after turn 16, purple on the left before the last corner (city agent, versus.py against the pole lap).
    [-595, 16, 214, 95, H, 1.1], [-115, 12, 128, 100, H, 0.6], [-25, 11, 124, 100, H, 0.6],
    [-790, 14, -620, 330, P, 0.42], [-790, 14, -60, 330, P, 0.42],
  ];
  zones.forEach(([x, y, z, reach, c, k], i) => { shared.uGlowPos.value[i].set(x, y, z, reach); shared.uGlowCol.value[i].setRGB(c[0] * k, c[1] * k, c[2] * k); });
}

/** White balance measured on the road surface: on the car about 127/128/130, trackside about 119/117/110. */
const ON_CAR = new THREE.Color(0.99, 1, 1.03), TRACKSIDE = new THREE.Color(1.02, 1, 0.91);
/** Shape of the small picture, as on television. */
const SMALL_ASPECT = 2.12;

export class Engine {
  readonly quality: Quality;
  readonly track: TrackMath;
  readonly root = new THREE.Group();
  readonly labels: Labels;
  private pipeline: Pipeline; private probe!: ReflectionProbe; private lights: Floodlights; private sky: Sky; private mirrors: Mirrors;
  private field: CarField; private env!: Environment; private director: Director; private sampler: CarSampler; private panels: LightPanels; private showLights = new ShowLights(); private fireworks = new Fireworks(5258.7); readonly sound = new RaceSound(() => this.fireworks.bangs()); private screens: THREE.MeshStandardMaterial[] = []; private smoke!: Smoke; private shutterTime = SHUTTER;
  private now = makeShot(); private from = makeShot(); private prev = makeShot(); private mix = makeShot();
  private mode: CameraMode; private focus: number; private old: { mode: CameraMode; focus: number } | null = null; private blend = 1;
  private lastT = 0; private first = true; private running = false; private disposed = false;
  private scale = 1; private fixed: boolean; private acc = 0; private frames = 0; private good = 0; private cpu = 0;
  private toPrev = new THREE.Matrix4(); private a = new THREE.PerspectiveCamera(); private blurOn = 1; private shutter = false; private jumped = true;
  private line: THREE.Group;
  private pose = pinned();
  private tick = 0;
  private cleanup: (() => void)[] = [];

  constructor(private renderer: THREE.WebGLRenderer, private scene: THREE.Scene, private camera: THREE.PerspectiveCamera, private element: HTMLElement, private invalidate: () => void) {
    const { race, track, telemetry, focus, camera: mode } = useReplay.getState();
    const gl = renderer.getContext(), info = gl.getExtension('WEBGL_debug_renderer_info');
    skipRepeatedArrays(gl as WebGL2RenderingContext);
    const picked = pickQuality(info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '');
    this.fixed = !/[?&]auto=1/.test(location.search) && (picked.forced || navigator.webdriver);
    // Leave some GPU time for input and compositing even on fast laptops. Keep the full preset for explicit quality and capture tools.
    this.quality = !this.fixed && picked.quality.tier === 'high'
      ? { ...picked.quality, maxDpr: 1.25, shadow: 1536, probeSize: 128, ease: 1 }
      : picked.quality;
    this.track = new TrackMath(track!); this.sampler = new CarSampler(race!, telemetry!, this.track);
    this.mode = mode; this.focus = this.indexOf(focus);
    renderer.info.autoReset = false; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
    renderer.toneMapping = THREE.NoToneMapping;
    scene.matrixWorldAutoUpdate = false; camera.far = 14000;
    this.pipeline = new Pipeline(renderer, this.quality);
    this.ease(this.quality.ease);
    this.lights = new Floodlights(this.track, this.quality.shadow);
    this.sky = new Sky(new Date(race!.t0Iso));
    this.mirrors = new Mirrors(renderer, this.quality.mirrors);
    this.field = new CarField(race!, this.sampler, this.quality, renderer, (o) => this.compile(o));
    this.panels = new LightPanels(race!);
    this.director = new Director(this.track, this.sampler);
    // Television cuts to an onboard camera now and then; the director needs the cars' anchor points for that.
    (this.director as unknown as { cars: ((i: number) => unknown) | null }).cars = (i) => this.carOf(i);
    this.labels = new Labels(race!.drivers, (n) => useReplay.getState().setFocus(n));
    this.root.add(this.sky.mesh, this.lights.group, this.field.group);
    this.root.add(valley((this.track.min[0] + this.track.max[0]) / 2, Math.min(...track!.y) - 1.2, (this.track.min[1] + this.track.max[1]) / 2));
    this.line = mapLine(this.track); this.root.add(this.line);
    scene.add(this.root);
    shared.uGrain.value = makeGrainTexture(this.quality.anisotropy);
    this.controls();
    const s = useReplay.getState();
    window.__sound = this.sound; window.__replay = { seek: s.seek, setCamera: s.setCamera, setFocus: s.setFocus, setRate: s.setRate, play: s.play, pause: s.pause };
  }

  private indexOf(n: number) { const i = useReplay.getState().race!.drivers.findIndex((d) => d.number === n); return i < 0 ? 0 : i; }

  private async compile(o: THREE.Object3D) {
    const old = this.renderer.getRenderTarget();
    this.renderer.setRenderTarget(this.pipeline.scene);
    // The scene already holds the lights: compiling its own root as a guest would count them twice and build the wrong shaders.
    const done = o === this.root ? this.renderer.compileAsync(this.scene, this.camera) : this.renderer.compileAsync(o, this.camera, this.scene);
    this.renderer.setRenderTarget(old);
    // Never let a stuck driver hold the show up.
    await Promise.race([done, new Promise((r) => setTimeout(r, 8000))]);
    // Upload every picture now, one per frame once the race runs; otherwise each would stop the first frame that shows it.
    const list = new Set<THREE.Texture>();
    o.traverse((x) => { const m = (x as THREE.Mesh).material; if (m) for (const one of Array.isArray(m) ? m : [m]) for (const v of Object.values(one)) if (v instanceof THREE.Texture && !(v as THREE.CubeTexture).isCubeTexture && !v.isRenderTargetTexture && !this.uploaded.has(v)) list.add(v); });
    for (const x of list) {
      if (!x.image || this.uploaded.has(x)) continue;
      this.uploaded.add(x);
      if (this.running) {
        await new Promise((r) => requestAnimationFrame(r));
        await uploadInStrips(this.renderer, x);
      } else this.renderer.initTexture(x);
    }
    if (this.running && !this.disposed) this.invalidate();
  }
  private uploaded = new WeakSet<THREE.Texture>();

  async start() {
    const say = (f: number, label: string) => { if (!this.disposed) useReplay.setState({ loadProgress: 0.25 + 0.75 * f, loadLabel: label }); };
    say(0, 'Switching on the floodlights');
    await Promise.all([this.lights.load(), this.panels.load()]); this.lights.bake(this.renderer); setZoneGlow();
    this.probe = new ReflectionProbe(this.renderer, this.quality.probeSize, this.quality.probeFacesPerFrame);
    const far = makeAmbientMap(this.renderer, this.sky.mesh); this.scene.environment = far;
    const { race, telemetry } = useReplay.getState();
    const line = new RacingLine(this.track, race, telemetry);
    this.smoke = new Smoke(this.sampler, line); this.pipeline.smoke = this.smoke; this.pipeline.sparks = this.field.sparks;
    this.env = new Environment(this.track, line, this.probe.texture, far, this.quality.anisotropy, (o) => this.compile(o));
    let a = 0, b = 0; const both = () => say(0.05 + a * 0.45 + b * 0.42, a < 1 ? 'Building the Las Vegas Strip' : 'Rolling out the cars');
    both();
    await Promise.all([this.env.init((f) => { a = f; both(); }), this.field.init(this.probe.texture, (f) => { b = f; both(); }, useReplay.getState().focus, this.lensAtStart())]);
    if (this.disposed) return;
    if (!this.env.has.circuit) {
      const stand = placeholderCircuit(this.track); stand.updateMatrixWorld(true);
      stand.traverse((o) => {
        const m = o as THREE.Mesh; if (!m.isMesh) return;
        m.layers.enable(LAYER.REFLECT); m.layers.enable(LAYER.MIRROR);
        const mat = m.material as THREE.MeshStandardMaterial;
        if (/^M_Asphalt/.test(mat.name)) addRoadAttribute(m.geometry, m.matrixWorld, this.track, line);
        this.env.prepare(mat, m);
      });
      this.env.group.add(stand);
    }
    this.env.group.add(this.lights.faces(), this.lights.glare(), this.panels.group);
    this.root.add(this.env.group);
    say(0.93, 'Warming up the tyres');
    this.sound.prepare();
    await Promise.all([this.compile(this.root), this.pipeline.warm()]);
    this.running = true; this.invalidate();
    // Open the curtain only when frames really run: three quick ones in a row.
    const until = performance.now() + 12000;
    for (let quick = 0, last = performance.now(); quick < 3 && performance.now() < until && !this.disposed;) {
      await new Promise((r) => requestAnimationFrame(r)); const now = performance.now(); quick = now - last < 45 ? quick + 1 : 0; last = now;
    }
    if (this.disposed) return;
    useReplay.setState({ loadProgress: 1, loadLabel: 'Ready', ready: true });
    window.__READY__ = true;
    await this.field.stream();
    await this.env.stream();
    // The night lights of the city and the finish show come last, ready before anybody needs them.
    const lamps = await this.showLights.load().catch(() => null), show = this.fireworks.prepare(); if (this.disposed) return;
    if (lamps) { await this.compile(lamps); this.env.group.add(lamps); }
    show.visible = true; await this.compile(show); show.visible = false; this.env.group.add(show);
    this.env.group.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m?.name === 'M_LedLive' && !this.screens.includes(m)) this.screens.push(m); });
    this.streamed = true; this.jumped ||= !clock.playing; this.invalidate();
  }

  /** Whose camera the very first picture looks through. */
  private lensAtStart() { this.director.shot(this.mode, this.focus, clock.t, null, this.next); return this.next.attached ? this.next.who : this.focus; }

  /** Mouse and touch: orbit round the car, or a quick look around from the attached cameras. */
  private controls() {
    const el = this.element; let id = -1, x = 0, y = 0; el.style.touchAction = 'none';
    const down = (e: PointerEvent) => { if (id !== -1) return; id = e.pointerId; x = e.clientX; y = e.clientY; el.setPointerCapture?.(id); };
    const move = (e: PointerEvent) => {
      if (e.pointerId !== id) return; const dx = e.clientX - x, dy = e.clientY - y; x = e.clientX; y = e.clientY; const d = this.director;
      if (this.mode === 'orbit') { d.orbit.yaw -= dx * 0.0055; d.orbit.pitch = clamp(d.orbit.pitch + dy * 0.004, 0.015, 1.45); }
      else { d.peek.yaw = clamp(d.peek.yaw - dx * 0.0032, -2.6, 2.6); d.peek.pitch = clamp(d.peek.pitch - dy * 0.0024, -0.6, 0.6); }
      this.invalidate();
    };
    const up = (e: PointerEvent) => { if (e.pointerId === id) { id = -1; this.invalidate(); } };
    const wheel = (e: WheelEvent) => { if (this.mode !== 'orbit') return; e.preventDefault(); this.director.orbit.dist = clamp(this.director.orbit.dist * Math.exp(e.deltaY * 0.0011), 1.7, 34); this.invalidate(); };
    el.addEventListener('pointerdown', down); el.addEventListener('pointermove', move); el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('wheel', wheel, { passive: false });
    this.dragging = () => id !== -1;
    this.cleanup.push(() => { el.removeEventListener('pointerdown', down); el.removeEventListener('pointermove', move); el.removeEventListener('pointerup', up); el.removeEventListener('pointercancel', up); el.removeEventListener('wheel', wheel); });
  }
  private smallCamera = new THREE.PerspectiveCamera(50, 2, 0.1, 14000);
  private smallTarget = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4, generateMipmaps: false });
  private smallShot = makeShot();
  private dragging = () => false;
  /** For tools that take pictures: everything streamed in, the lens car complete and, in a paused picture, every car close to the lens as well. */
  private get complete() { return this.streamed && this.lacking < 0 && (clock.playing || this.field.wanting === 0); }
  private lacking = -1; private streamed = false; private next = makeShot();
  /** The director's shot, but never from on board a car that is still loading: until model and paint are complete the followed car is shown from behind. Returns the car that is missing, or -1. */
  private aim(mode: CameraMode, i: number, t: number, out: Shot): number {
    this.director.shot(mode, i, t, this.carOf(i), out);
    const who = out.who ?? i; if (!out.attached || !ON_CAR_MODE.test(out.as) || this.field.complete(who)) return -1;
    this.director.shot('chase', i, t, this.carOf(i), out); out.cut = `wait:${i}`; return who;
  }
  /** Cars that television will look out of within the next ten seconds of watching, with the race time until which that is known. */
  private soon = new Map<number, number>();
  /** The director is a function of time, so the next cuts are known: their cars are fetched before they are needed and kept until then. One look ahead every third frame. */
  private ahead(t: number, jumped: boolean) {
    if (jumped || this.mode !== 'tv' || !clock.playing) this.soon.clear();
    if (this.mode !== 'tv' || !clock.playing) return;
    if (this.tick % 3 === 0) {
      const at = t + (1 + (this.tick / 3) % 10) * clock.rate, n = this.next; this.director.shot('tv', this.focus, at, this.carOf(this.focus), n);
      if (n.attached && ON_CAR_MODE.test(n.as)) this.soon.set(n.who, Math.max(at + clock.rate, this.soon.get(n.who) ?? 0));
    }
    for (const [i, until] of this.soon) if (t > until) this.soon.delete(i);
    [...this.soon].filter(([i]) => !this.field.held.has(i)).sort((a, b) => a[1] - b[1]).slice(0, Math.max(1, this.field.limit - 5)).forEach(([i]) => { this.field.held.add(i); void this.field.fetch(i, 1); });
  }
  /** What kind of picture the current shot really is: television may cut to an onboard or the helicopter. And the car its lens rides on. */
  private get as(): CameraMode { return (this.now as { as?: CameraMode }).as ?? this.mode; }
  private get who() { const w = (this.now as { who?: number }).who; return this.now.attached && w !== undefined ? w : this.focus; }
  private carOf(i: number) { return this.field.cars[i] ?? null; }

  get automatic() { return !this.fixed; }

  /** Keep the canvas and all HDR passes within the same pixel budget. The HTML controls stay native resolution. */
  pixelRatio(width: number, height: number) {
    const max = this.automatic ? Math.sqrt((1920 * 1080) / (width * height)) : 1.5;
    return Math.min(this.quality.maxDpr, window.devicePixelRatio || 1, max);
  }

  private preview = false;
  /** Paused pictures can sleep once the camera, shutter and newly loaded cars have settled. */
  get needsFrame() {
    if (!this.running) return false;
    const { yaw, pitch } = this.director.peek;
    return clock.playing || !useReplay.getState().ready || this.blend < 1 || this.pipeline.dissolving ||
      (!this.dragging() && (yaw !== 0 || pitch !== 0)) ||
      Math.abs(this.blurOn - (this.mode === 'orbit' ? 0 : 1)) > 0.001 ||
      (!this.preview && (this.lacking >= 0 || this.field.wanting > 0 || this.field.settling));
  }

  /** Step 1 of a frame: time, camera, cars. */
  update(dt: number) {
    if (!this.running) { advanceClock(0); return; }
    dt = Math.min(dt, 0.1); advanceClock(dt);
    const t = clock.t, state = useReplay.getState(), wantMode = state.camera, wantFocus = this.indexOf(state.focus);
    const jumped = this.first || (this.preview && !state.scrubbing) || Math.abs(t - this.lastT - clock.dt) > 0.6, d = this.director, c = this.camera;
    this.preview = state.scrubbing;
    d.aspect = c.aspect;
    if (wantMode !== this.mode || wantFocus !== this.focus) {
      const was = { mode: this.mode, focus: this.focus }; this.mode = wantMode; this.focus = wantFocus; d.peek.yaw = d.peek.pitch = 0;
      if (!jumped) {
        this.aim(was.mode, was.focus, t, this.from); this.aim(this.mode, this.focus, t, this.now);
        // Close by: fly there. Far away: melt into the new picture instead of racing through buildings.
        if (this.from.pos.distanceTo(this.now.pos) < 90 && was.mode !== 'map' && this.mode !== 'map') { this.old = was; this.blend = 0; } else { this.pipeline.hold(); this.old = null; this.blend = 1; }
      }
    }
    if (jumped) { this.old = null; this.blend = 1; }
    if (!this.dragging()) { const k = Math.exp(-dt * 5); d.peek.yaw = Math.abs(d.peek.yaw) < 0.001 ? 0 : d.peek.yaw * k; d.peek.pitch = Math.abs(d.peek.pitch) < 0.001 ? 0 : d.peek.pitch * k; }
    const lens = this.aim(this.mode, this.focus, t, this.now), held = this.field.held; held.clear(); held.add(this.focus).add(this.who); if (this.old) held.add(this.old.focus);
    if (lens >= 0 && !this.pose && !this.preview) { held.add(lens); void this.field.fetch(lens, 2); }
    this.ahead(t, jumped);
    // The full car is there: television cuts to its camera, a camera the viewer picked glides in from behind the car.
    if (this.lacking >= 0 && lens < 0 && !jumped && this.mode !== 'tv' && this.now.attached && ON_CAR_MODE.test(this.as)) { this.old = { mode: 'chase', focus: this.focus }; this.blend = 0; }
    this.lacking = this.pose ? -1 : lens;
    if (this.pose) {
      const [x, y, z, yaw, pitch, roll = 0, fov = 50] = this.pose, q = Math.PI / 180, cp = Math.cos(pitch * q), n = this.now;
      n.pos.set(x, y, z); n.look.set(x + Math.sin(yaw * q) * cp, y + Math.sin(pitch * q), z + Math.cos(yaw * q) * cp); n.fov = fov; n.near = 0.1; n.cut = 'pose'; n.attached = false;
      n.up.set(0, 1, 0).applyAxisAngle(v3.subVectors(n.look, n.pos).normalize(), roll * q);
    }
    const s = this.mix; copyShot(s, this.now);
    if (this.old && this.blend < 1) {
      this.blend = Math.min(1, this.blend + dt / 0.75); const k = smooth(0, 1, this.blend);
      this.aim(this.old.mode, this.old.focus, t, this.from);
      s.pos.lerpVectors(this.from.pos, this.now.pos, k); s.look.lerpVectors(this.from.look, this.now.look, k); s.up.lerpVectors(this.from.up, this.now.up, k).normalize();
      s.fov = this.from.fov + (this.now.fov - this.from.fov) * k; s.near = Math.min(this.from.near, this.now.near);
      if (this.blend >= 1) this.old = null;
    }
    c.position.copy(s.pos); c.up.copy(s.up); c.lookAt(s.look); c.fov = s.fov; c.near = s.near; c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    const still = this.mode === 'orbit' && !clock.playing ? 0 : 1;
    this.blurOn = this.first ? still : this.blurOn + (still - this.blurOn) * Math.min(1, dt * 6);

    this.shutterTime = (this.as === 'tv' || this.as === 'heli' ? SHUTTER_TV : SHUTTER) * this.blurOn; film.shutter = this.quality.motionBlur && !this.pose ? this.shutterTime : 0;
    this.field.update(t, c, this.who, this.old ? 'chase' : this.as, this.preview);
    this.sound.frame(dt, { camera: c, as: this.pose ? 'tv' : this.as, who: this.who, cut: this.now.cut, flying: this.blend < 1, jumped, cars: this.field.states });
    this.tails(c); this.hotAir(t, c);
    const map = this.mode === 'map' && this.blend >= 1; this.line.visible = map; shared.uHaze.value = map ? 0 : 1;
    const f = this.field.states[this.who];
    // Lamps are picked round the followed car; a pinned camera looks somewhere else.
    if (this.pose) { this.track.locate(c.position.x, c.position.z, this.spot); this.lights.update(c.position.x, c.position.y - 1, c.position.z, this.spot.s); } else this.lights.update(f.x, f.y, f.z, f.s);
    this.env.update(t, c); this.sky.update(t); this.panels.update(t); this.showLights.update(t); this.fireworks.update(t);
    let lead = 0, best = 99; for (let i = 0; i < this.field.states.length; i++) { const p = this.sampler.telemetry.value(i, 'position', t); if (p > 0 && p < best) { best = p; lead = i; } }
    this.env.leader.color.value.set(this.sampler.race.drivers[lead].color);

    // Shutter: the same camera a moment earlier, exact because cameras are functions of time.
    this.pipeline.movers.length = 0;
    const travel = this.shutterTime * f.v;
    this.shutter = !this.preview && this.blend >= 1 && this.blurOn > 0.02 && this.quality.motionBlur && this.mode !== 'map' && !this.pose;
    shared.uRoadMotion.value.set(0, 0);
    if (this.shutter) {
      this.aim(this.mode, this.focus, t - this.shutterTime, this.prev);
      if (this.prev.cut !== this.now.cut) this.shutter = false;
      else {
        const a = this.a; a.position.copy(this.prev.pos); a.up.copy(this.prev.up); a.lookAt(this.prev.look); a.fov = this.prev.fov; a.aspect = c.aspect; a.near = c.near; a.far = c.far;
        (a as unknown as { _reversedDepth: boolean })._reversedDepth = c.reversedDepth; a.coordinateSystem = c.coordinateSystem; a.updateProjectionMatrix(); a.updateMatrixWorld(true);
        this.toPrev.copy(a.projectionMatrix).multiply(a.matrixWorldInverse).multiply(c.matrixWorld);
        shared.uRoadMotion.value.set(Math.sin(f.yaw) * travel, Math.cos(f.yaw) * travel);
        this.crossing(t, c, a);
      }
    }
    // Without a shutter the picture is a still photograph: short streaks from the sparks' own flight.
    const x = this.pipeline.exposed; x.shutter = this.shutter ? this.shutterTime : 1 / 160; x.before.copy(this.shutter ? this.a.matrixWorldInverse : c.matrixWorldInverse); x.keep = this.now.attached ? 3.2 : 0.5;
    this.jumped ||= jumped; this.lastT = t; this.first = false; (window as unknown as { __STREAMED__?: boolean }).__STREAMED__ = this.complete;
    this.lens(c, f);
    if (!this.preview && this.pipeline.spend.smoke) this.smoke.update(t, c, this.field.states, this.now.attached ? this.who : -1); else this.smoke.count = 0;
  }

  /** Focus and film: long broadcast zooms trackside, small sensors with everything sharp on the car. */
  private lens(c: THREE.PerspectiveCamera, f: { x: number; y: number; z: number }) {
    const l = this.pipeline.lens, look = this.pipeline.look, tv = this.as === 'tv' || this.as === 'heli' || !!this.pose, onCar = /tcam|nose|rear|visor|cockpit/.test(this.as);
    l.focus = Math.max(1, Math.hypot(c.position.x - f.x, c.position.y - f.y - 0.5, c.position.z - f.z)); l.opening = this.pose ? 0 : tv ? opening(c.fov) : this.mode === 'orbit' ? 0.012 : this.mode === 'chase' ? 0.010 : 0;
    shared.uLens.value.set(l.opening, l.focus);
    look.soft = onCar ? 0.45 : 0.35; look.detail = onCar ? 0.42 : 0.34; look.grain = onCar ? 1.25 : 1; look.fringe = onCar ? 0.010 : 0; look.halo = onCar ? 0.08 : 0.05; look.bloom = onCar ? 0.24 : 0.17;
  }

  /** Cars that cross the picture faster than the camera follows them smear: where they are and how far they travel while the shutter is open. */
  /** Hot air behind the exhausts of the nearest cars: clear at the start and in the pits, blown away at speed. */
  private hotAir(t: number, c: THREE.PerspectiveCamera) {
    const heat = this.pipeline.heat, half = Math.tan((c.fov * Math.PI) / 360); this.pipeline.now = t; let n = 0; for (const h of heat) h.w = 0; if (!this.pipeline.spend.focus) return;
    for (let i = 0; i < this.field.states.length && n < heat.length; i++) {
      const s = this.field.states[i]; if (!s.visible || (this.now.attached && i === this.who && this.as !== 'chase' && this.as !== 'orbit')) continue;
      const back = 2.9 + Math.min(1.2, s.v * 0.03); v3.set(s.x - Math.sin(s.yaw) * back, s.y + 0.75, s.z - Math.cos(s.yaw) * back).applyMatrix4(c.matrixWorldInverse); const far = -v3.z; if (far < 2) continue;
      const size = 0.75 / far / half / 2; if (size < 0.02) continue; v3.applyMatrix4(c.projectionMatrix); if (Math.abs(v3.x) > 1.2 || Math.abs(v3.y) > 1.2) continue;
      heat[n++].set(v3.x * 0.5 + 0.5, v3.y * 0.5 + 0.5, size, (0.35 + 0.65 * (this.sampler.telemetry.value(i, 'throttle', t) / 100)) * (1 - 0.7 * Math.min(1, s.v / 70)));
    }
  }

  private crossing(t: number, c: THREE.PerspectiveCamera, before: THREE.PerspectiveCamera) {
    const list = this.pipeline.movers, half = Math.tan((c.fov * Math.PI) / 360), p = this.was;
    for (let i = 0; i < this.field.states.length; i++) {
      const s = this.field.states[i]; if (!s.visible || (this.now.attached && i === this.who)) continue;
      v3.set(s.x, s.y + 0.45, s.z).applyMatrix4(c.matrixWorldInverse); const far = -v3.z; if (far < 1.5 || far > 600) continue;
      v3.applyMatrix4(c.projectionMatrix); const x = v3.x * 0.5 + 0.5, y = v3.y * 0.5 + 0.5, h = 2.9 / far / half / 2, w = h / c.aspect; if (x + w < -0.1 || x - w > 1.1 || y + h < -0.1 || y - h > 1.1) continue;
      this.sampler.pose(i, t - this.shutterTime, p); v3.set(p.x, p.y + 0.45, p.z).applyMatrix4(before.matrixWorldInverse); if (v3.z > -0.5) continue; v3.applyMatrix4(before.projectionMatrix);
      // The operator holds the followed car steadier than our framing does.
      const hold = i === this.focus && !this.now.attached ? 0.35 : 1, dx = clamp((x - (v3.x * 0.5 + 0.5)) * hold, -0.12, 0.12), dy = clamp((y - (v3.y * 0.5 + 0.5)) * hold, -0.12, 0.12); if (Math.hypot(dx * c.aspect, dy) < 0.0022) continue;
      list.push({ x, y, w, h: h * 0.6, dx, dy, far });
    }
    // The nearest are drawn last, over the ones behind.
    if (list.length > MOVERS) { list.sort((a, b) => a.far - b.far); list.length = MOVERS; } list.sort((a, b) => b.far - a.far);
  }
  /** The nearest red rear lights, for their mirror image on the road. */
  private tails(c: THREE.PerspectiveCamera) {
    const list = this.near; list.length = 0; const e = c.position;
    this.field.states.forEach((s, i) => { if (s.visible && s.rain > 0.02) { const d = Math.hypot(s.x - e.x, s.z - e.z); if (d < 260) list.push({ i, d }); } });
    list.sort((a, b) => a.d - b.d);
    for (let k = 0; k < TAILS; k++) {
      const at = shared.uTail.value[k], s = list[k] ? this.field.states[list[k].i] : null; if (!s) { at.set(0, -1000, 0, 0); continue; }
      const x = Math.sin(s.yaw), z = Math.cos(s.yaw); at.set(s.x - x * 2.6, s.y + 0.33, s.z - z * 2.6, s.rain * 1.6); shared.uTailDir.value[k].set(x, z);
    }
  }
  private near: { i: number; d: number }[] = []; private spot = { s: 0, d: 0, dist: 0 };
  private was = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 };

  /** Step 2: draw. */
  render(width: number, height: number, dpr: number, dt: number) {
    if (!this.running || this.first) return;
    const r = this.renderer, started = performance.now(); r.info.reset();
    this.pipeline.resize(width * dpr * this.scale, height * dpr * this.scale);
    this.scene.updateMatrixWorld();
    r.shadowMap.needsUpdate = true;
    const states = this.field.states, f = states[this.who], car = this.carOf(this.who);
    // Heavy side jobs take turns, so no single frame carries two: one frame in three filters the reflections, the others may draw a mirror.
    // One side of the reflections every second frame, on the frames without the small picture.
    const turn = this.tick % 3, n = this.tick++, every = EASE[this.eased].probe;
    if (!this.preview && (this.jumped || n % every === 0)) this.probe.update(this.scene, f.x, f.y + 0.75, f.z, this.jumped, n % (every === 1 ? 3 : every * 2) === 0);
    // In the driver's view each mirror is redrawn every third frame; from outside they are a few pixels wide, so every sixth is enough.
    const seat = this.as === 'cockpit' || this.as === 'visor';
    if (!this.preview && car && this.as !== 'nose' && this.as !== 'rear' && (this.jumped || (Math.floor(this.tick / 3) % EASE[this.eased].mirrors === 0 && (turn === 1 || (seat && turn === 2)))) && this.camera.position.distanceTo(car.root.position) < 9) this.mirrors.update(this.scene, car, this.jumped);
    const jumped = this.jumped; this.jumped = false;
    if (!this.preview) this.drawSmall(states[this.focus].visible, jumped);
    const onCar = /tcam|nose|rear|visor|cockpit/.test(this.as);
    bigPicture.onboard = onCar && this.now.attached && !this.pose ? this.who : null;
    this.mood(onCar); shared.uAerial.value.x = this.mode === 'map' ? 0 : THREE.MathUtils.smoothstep(this.camera.position.y - f.y, 4, 60);
    r.setRenderTarget(this.pipeline.scene); r.render(this.scene, this.camera);
    this.pipeline.visor = this.as === 'visor' && this.blend >= 1 && !this.pose;
    // Measured on the road surface: trackside about 119/117/110, on-car about 127/128/130.
    // Trackside lenses look through hundreds of metres of lit haze; on the car the air is the same but the road is close.
    const air = this.pipeline.mist, trackside = this.as === 'tv'; air.thick = this.mode === 'map' ? 0 : trackside ? 1 / 1500 : 1 / 3000; air.glow = 0.14; air.veil = this.mode === 'map' ? 0 : trackside ? 0.0008 : 0.0002; air.base = trackside ? 0.0030 : 0.0016; this.pipeline.shadows = trackside ? 0.05 : 0.012; air.ground = f.y;
    air.field = shared.uLightField.value; air.rect.copy(shared.uLightRect.value); this.pipeline.white.copy(onCar ? ON_CAR : TRACKSIDE);
    this.pipeline.finish(this.camera, this.shutter ? this.toPrev : null, dt, (this.lastT * 61.7) % 97);
    const place = (i: number) => (i === this.focus ? -1 : this.sampler.telemetry.value(i, 'position', this.lastT));
    this.labels.update(useReplay.getState().labels, states, this.camera, width, height, this.focus, this.mode, states.map((_, i) => i).sort((a, b) => place(a) - place(b)));
    this.measure(jumped ? 0 : dt, performance.now() - started);
  }

  /** Matched to the race video: onboard cameras see more city colour on the road and darker fences than the long lenses beside the track. */
  private mood(onCar: boolean) {
    this.env.onboard(onCar);
    // Turns 5 to 9: on the car the road there is clearly pink-violet (pole lap 28 to 35 s), beside the track much less so.
    [3, 4, 5].forEach((i) => { const k = (i === 4 ? 0.40 : 0.34) * (onCar ? 4.6 : 1); shared.uGlowCol.value[i].setRGB(MAGENTA[0] * k, MAGENTA[1] * k, MAGENTA[2] * k); });
    // Harmon after turn 16: the flood from the right turns road and fence violet (pole lap 85 s).
    const h = onCar ? 3 : 1.1; shared.uGlowCol.value[7].setRGB(VIOLET[0] * h, VIOLET[1] * h, VIOLET[2] * h); if (onCar) { shared.uMood.value.set(0.50, 0.03, 0.80, 2.4); shared.uBoard.value = 5.0; } else { shared.uMood.value.set(0.30, 0.60, 2.75, 1); shared.uBoard.value = 2.6; } }

  private smallKey = '';
  /**
   * The picture inside the running order: the followed car's own camera. While the big picture already is exactly that, the car from outside: the television shot, or from behind when television itself is on board.
   * Every few frames, and at once when anything about the view changes, so it is never black or left on an old picture.
   */
  private drawSmall(visible: boolean, jumped: boolean) {
    const out = smallPicture.canvas; if (!out) return;
    const own = this.now.attached && this.who === this.focus && /tcam|nose|rear|visor|cockpit/.test(this.as), car = this.carOf(this.focus);
    // A car whose full model is still loading is shown from behind until its cockpit is there; one that has retired leaves the television view of the place.
    let view: 'tcam' | 'tv' | 'chase' = !visible ? 'tv' : own ? (this.mode === 'tv' ? 'chase' : 'tv') : car?.has(0) ? 'tcam' : 'chase';
    const w = Math.min(640, Math.round(smallPicture.width * Math.min(2, window.devicePixelRatio || 1))), h = Math.round(w / SMALL_ASPECT); if (w < 40) return;
    const fresh = this.smallOut !== out || out.width !== this.smallTarget.width, key = `${this.mode} ${this.focus} ${this.now.cut} ${view} ${clock.playing} ${w}`;
    if (!jumped && !fresh && key === this.smallKey && this.tick % EASE[this.eased].small) return;
    this.smallKey = key; this.smallOut = out;
    if (this.smallTarget.width !== w || this.smallTarget.height !== h) this.smallTarget.setSize(w, h);
    const c = this.smallCamera, d = this.director, aspect = d.aspect, peek = { ...d.peek }, s = this.smallShot; d.aspect = SMALL_ASPECT; d.peek.yaw = d.peek.pitch = 0;
    d.shot(view, this.focus, this.lastT, car, s);
    // Television may be on board at this very moment: then from behind, too.
    if (view === 'tv' && (s as { as?: CameraMode }).as === 'tcam') d.shot((view = 'chase'), this.focus, this.lastT, car, s);
    d.aspect = aspect; Object.assign(d.peek, peek); const onboard = view === 'tcam';
    const draw = () => {
      c.position.copy(s.pos); c.up.copy(s.up); c.lookAt(s.look); c.fov = onboard ? s.fov * 0.82 : s.fov; c.near = s.near; c.far = this.camera.far; c.layers.mask = this.camera.layers.mask; c.aspect = SMALL_ASPECT; c.updateProjectionMatrix(); c.updateMatrixWorld(true);
      this.mood(onboard); shared.uAerial.value.x = 0;
      this.renderer.setRenderTarget(this.smallTarget); this.renderer.render(this.scene, c);
      this.pipeline.small(this.smallTarget, onboard ? ON_CAR : TRACKSIDE, out);
      // The big screens round the track show the race too.
      if (this.screens.length && this.tick % 4 === 0) { this.pipeline.feed(this.smallTarget); for (const m of this.screens) if (m.emissiveMap && m.emissiveMap !== this.pipeline.live.texture) m.emissiveMap = this.pipeline.live.texture; }
    };
    if (!this.field.lend(this.focus, onboard, draw)) draw();
  }
  private smallOut: HTMLCanvasElement | null = null;

  /** True after a step back up: if frames are late again soon, that step stays off for good. */
  private back = false; private eased = 0; private least = 0; private since = 0;
  private ease(level: number) { this.eased = level; this.since = performance.now(); const e = EASE[level], s = this.pipeline.spend; s.samples = e.samples; s.ao = e.ao; s.focus = e.focus; s.smoke = e.smoke; }

  private measure(dt: number, ms: number) {
    // Pauses, seeks and the first frame after waking aren't samples of sustained playback.
    if (!clock.playing || !dt) { this.acc = this.frames = this.cpu = 0; this.good = 0; }
    this.acc += dt; this.frames++; this.cpu += ms;
    if (clock.playing && this.acc < 0.5) return;
    const fps = clock.playing ? this.frames / this.acc : 0;
    window.__stats = { fps: Math.round(fps * 10) / 10, calls: this.renderer.info.render.calls, triangles: this.renderer.info.render.triangles, ms: Math.round((this.cpu / this.frames) * 100) / 100, scale: Math.round(this.scale * 100) / 100, tier: `${this.quality.tier}${this.eased ? ` -${this.eased}` : ''}` };
    this.acc = this.frames = this.cpu = 0;
    if (!clock.playing || this.fixed || document.hidden || !useReplay.getState().ready) return;
    // While models still arrive a late frame says nothing about the machine, unless it is really slow.
    if (!this.streamed && fps > 38) return;
    // Hold 60: costly effects go first, then the picture's resolution, both quickly when frames are late; back up slowly, resolution first.
    const top = EASE.length - 1;
    if (fps < 55) {
      this.good = 0;
      if (this.eased < top) { if (performance.now() - this.since < 12000 && this.back) this.least = this.eased + 1; this.back = false; this.ease(this.eased + 1); }
      else this.scale = Math.max(0.55, this.scale * (fps < 45 ? 0.86 : 0.94));
    } else if (fps > 58.5 && ++this.good > 10) {
      this.good = 0; if (this.scale < 1) this.scale = Math.min(1, this.scale * 1.05); else if (this.eased > Math.max(this.least, this.quality.ease) && performance.now() - this.since > 25000) { this.back = true; this.ease(this.eased - 1); }
    }
  }

  dispose() { this.sound.dispose(); bigPicture.onboard = null; this.disposed = true; this.running = false; this.cleanup.forEach((f) => f()); this.labels.root.remove(); this.scene.remove(this.root); }
}
