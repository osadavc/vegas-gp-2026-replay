import * as THREE from 'three';
import type { RaceMeta, TeamId } from '../../types';
import { TeamAssets, TyreTextures } from './assets';
import { Car, type CarShared } from './car';
import { ContactShadows, Sparks } from './effects';
import { WheelDisplay } from './display';
import { SafetyCar } from './safetyCar';
import { carState, type CarSampler, type CarState } from './state';
import type { Quality } from '../core/quality';
import { shared } from '../render/shading';

/** Give the picture a few frames between heavy jobs. */
const rest = () => new Promise((r) => setTimeout(r, 60));

/** All 22 cars: poses, detail levels, tyres, lights, shadows and sparks. */
export class CarField {
  readonly group = new THREE.Group();
  readonly cars: Car[] = [];
  readonly states: CarState[] = [];
  readonly shadows: ContactShadows;
  readonly sparks: Sparks;
  readonly display = new WheelDisplay();
  readonly tyres = new TyreTextures();
  readonly safety: SafetyCar;
  private envMap: THREE.Texture | null = null;
  private teams = new Map<TeamId, TeamAssets>();
  private heroUse = new Map<number, number>();
  /** How many cars may hold their full-detail copy at the same time. */
  private get keepHeroes() { return this.quality.heroCars + 3; }
  private order: { i: number; d: number }[] = [];
  private frame = 0;

  constructor(readonly race: RaceMeta, readonly sampler: CarSampler, private quality: Quality, private renderer: THREE.WebGLRenderer, private compile: (o: THREE.Object3D) => Promise<unknown>) {
    this.sparks = new Sparks(race); this.shadows = new ContactShadows(race.drivers.length + 1); this.safety = new SafetyCar(race);
    this.group.add(this.shadows.mesh, this.safety.root);
    this.group.name = 'cars';
  }

  async init(envMap: THREE.Texture, report: (f: number) => void, focus: number, lens: number) {
    this.envMap = envMap; await Promise.all([this.tyres.init(this.quality.anisotropy), this.sampler.loadCrew()]);
    const common: CarShared = { envMap, tyres: this.tyres, anisotropy: this.quality.anisotropy, renderer: this.renderer };
    const ids = [...new Set(this.race.drivers.map((d) => d.team))];
    await Promise.all(ids.map(async (id) => { this.teams.set(id, await new TeamAssets(id).init()); }));
    this.race.drivers.forEach((d, i) => {
      const car = new Car(d, i, this.teams.get(d.team)!, common); this.cars.push(car); this.states.push(carState()); this.order.push({ i, d: 0 }); this.group.add(car.root);
    });
    let done = 0; const total = this.cars.length + 1, step = () => report(++done / total);
    const fi = Math.max(0, this.race.drivers.findIndex((d) => d.number === focus));
    // The car whose camera fills the big picture comes first; the followed car, if it is another one, right after it.
    const li = this.cars[lens] ? lens : fi, hero = this.cars[li].load(0, this.compile).then(step);
    // Small models for everyone first, so no car is ever missing.
    await Promise.all(this.cars.map((c) => c.load(2, this.compile).then(step)));
    await hero; this.heroUse.set(li, 0); this.held.add(li).add(fi); if (li !== fi) void this.fetch(fi, 1);
  }
  private urgent = 0;
  /** Cars that keep their full detail whatever happens: the one whose camera fills the big picture, the one in the small picture, the ones of the next cuts. */
  readonly held = new Set<number>();
  /** Cars close enough to the lens for full detail that do not have it yet. The nearest one is always asked for first. */
  wanting = 0;
  /** Is everything there for a close look at this car? */
  complete(i: number) { return !this.cars[i] || this.cars[i].ready(0); }
  /** Full-detail cars on the graphics card or on their way there. */
  full() { let n = 0; for (const c of this.cars) if (c.has(0) || c.isPending(0)) n++; return n; }
  get limit() { return this.keepHeroes; }
  /**
   * The only way to a full-detail car. Room is made first, so the memory limit holds. `need`: 0 nice to have (a car close to the lens), 1 wanted soon (next cut, small picture), 2 the big picture waits for it.
   * Held cars are never dropped, and neither is a car seen at full detail a moment ago unless the big picture itself needs the room. At most three cars near the lens, the followed car,
   * the lens car and one car of the next cut want a place at the same time, which is just what the limit allows on the usual quality level.
   */
  fetch(i: number, need: 0 | 1 | 2): Promise<void> | undefined {
    const car = this.cars[i]; if (!car) return; this.heroUse.set(i, this.frame);
    if (car.ready(0) || car.isPending(0) || (!need && this.pendingHeroes() > 0)) return;
    if (this.full() >= this.keepHeroes) {
      const idle = need < 2 ? 12 : -1, old = [...this.heroUse].filter(([k, used]) => k !== i && !this.held.has(k) && this.cars[k].has(0) && this.frame - used > idle).sort((a, b) => a[1] - b[1])[0];
      if (old) { this.cars[old[0]].unloadHero(); this.heroUse.delete(old[0]); } else if (need < 2) return;
    }
    if (need) this.urgent++; return car.load(0, this.compile).finally(() => { if (need) this.urgent--; });
  }
  /** Background loading steps aside while the big picture waits for a car. */
  private async turn() { await rest(); while (this.urgent > 0) await rest(); }
  /** Mid-detail models arrive after the first picture, nearest cars first. */
  async stream() {
    await this.safety.load(this.envMap!, this.compile);
    const queue = [...this.order].sort((a, b) => a.d - b.d).map((o) => this.cars[o.i]);
    for (const car of queue) { await car.load(1, this.compile); await this.turn(); }
    // Bake the shared full-detail car now rather than at the first close-up.
    for (const team of this.teams.values()) { await team.lod(0); await this.turn(); }
    // Full detail for the nearest cars only: each one holds about 110 MB of paint and helmet on the graphics card. The others load when the picture cuts to them.
    if (this.quality.heroCars >= 3) for (const car of queue.slice(0, this.keepHeroes)) if (car.team.manifest) { while (this.pendingHeroes() > 0) await rest(); await this.fetch(car.index, 0); await this.turn(); }
  }

  private moreWheels = false;
  get settling() { return this.moreWheels || this.pendingHeroes() > 0; }

  update(t: number, camera: THREE.PerspectiveCamera, focusIndex: number, mode: string, preview = false) {
    this.frame++;
    const zoom = Math.tan((camera.fov * Math.PI) / 360) / Math.tan((25 * Math.PI) / 180), eye = camera.position;
    for (let i = 0; i < this.cars.length; i++) this.sampler.read(i, t, this.states[i]);
    for (const o of this.order) { const s = this.states[o.i]; o.d = Math.hypot(s.x - eye.x, s.y - eye.y, s.z - eye.z) * zoom; }
    this.order.sort((a, b) => a.d - b.d);
    let heroes = 0, blurred = false; this.wanting = 0; this.moreWheels = false;
    for (const { i, d } of this.order) {
      const car = this.cars[i], s = this.states[i], focus = i === focusIndex;
      const near = Math.max(9, car.team.limit(0) ?? 20), mid = Math.max(45, car.team.limit(1) ?? 90), slack = car.active === 0 ? 1.15 : 1;
      let level = d < mid ? 1 : 2;
      if (mode !== 'map' && s.visible && ((focus && d < Math.max(near, 40)) || (d < near * slack && heroes < this.quality.heroCars))) {
        heroes++; level = 0; this.heroUse.set(i, this.frame);
        if (!preview && !car.ready(0)) { this.wanting++; void this.fetch(i, focus ? 1 : 0); }
      }
      car.hideHelmet = focus && (mode === 'cockpit' || mode === 'visor');
      car.hideHousing = focus && mode === 'tcam';
      car.show(level, s.visible);
      const crew = this.sampler.crewState(i, t);
      car.setCompound(crew ? (crew.wheels.includes('new') ? crew.after : crew.before) : this.sampler.compound(car.driver.number, t));
      if (!preview && car.active >= 0 && car.active < 2 && d < 60 && car.wantsBlur(car.active)) {
        if (blurred) this.moreWheels = true;
        else { car.makeBlur(car.active); blurred = true; }
      }
      if (s.visible) car.apply(s, this.sampler.spin(s.dist, car.team.radiusFront), this.sampler.spin(s.dist, car.team.radiusRear));
      this.shadows.set(i, s);
    }
    this.safety.update(t); this.shadows.set(this.cars.length, this.safety.state);
    for (let i = 0; i < shared.uCars.value.length; i++) { const s = i < this.cars.length ? this.states[i] : i === this.cars.length ? this.safety.state : null; if (s?.visible) shared.uCars.value[i].set(s.x, s.z, Math.sin(s.yaw), Math.cos(s.yaw)); else shared.uCars.value[i].set(0, 1e5, 0, 1); }
    this.shadows.commit();
    this.sparks.update(this.sampler, t, eye, this.states);
    const hero = this.cars[focusIndex]?.heroDisplay;
    const strip = this.cars[focusIndex]?.heroStrip; this.display.hasStrip = !!strip; if (strip) strip.material = this.display.strip;
    if (hero) { if (hero.material !== this.display.material) hero.material = this.display.material; this.display.draw(this.sampler.telemetry, this.race, focusIndex, t, this.race.drivers[focusIndex].color); }
  }
  /** Shows one car at full detail for a single extra picture, then puts it back as the main picture needs it. */
  lend(i: number, onboard: boolean, draw: () => void) {
    const car = this.cars[i], s = this.states[i]; if (!car || !s?.visible) return false;
    if (!car.has(0)) { void this.fetch(i, 1); if (onboard) return false; }
    this.heroUse.set(i, this.frame);
    const was = car.active, helmet = car.hideHelmet, housing = car.hideHousing, pose = () => car.apply(s, this.sampler.spin(s.dist, car.team.radiusFront), this.sampler.spin(s.dist, car.team.radiusRear));
    car.hideHelmet = false; car.hideHousing = onboard; if (onboard) car.show(0, true); else car.show(Math.max(0, was), true);
    if (was !== car.active) pose(); car.root.updateMatrixWorld(true);
    draw();
    car.hideHelmet = helmet; car.hideHousing = housing; car.show(was, true); if (was !== 0) { pose(); car.root.updateMatrixWorld(true); }
    return true;
  }
  private pendingHeroes() { let n = 0; for (const c of this.cars) if (c.isPending(0)) n++; return n; }
}
