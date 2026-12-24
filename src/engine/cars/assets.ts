import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import type { CarManifest, Compound, DriverMeta, TeamId } from '../../types';
import { bakeFarCar, bakeMidCar, mergeCar } from './merge';
import { buildPlaceholderCar } from './placeholder';

export const gltf = new GLTFLoader();
gltf.setMeshoptDecoder(MeshoptDecoder);

export async function getJson<T>(url: string): Promise<T | null> {
  try {
    const r = await fetch(url);
    if (!r.ok || !(r.headers.get('content-type') ?? '').includes('json')) return null;
    return (await r.json()) as T;
  } catch { return null; }
}
/** Vite answers unknown paths with index.html, so check the type before trusting a file. */
export async function loadModel(url: string): Promise<THREE.Group | null> {
  try {
    const r = await fetch(url);
    if (!r.ok || (r.headers.get('content-type') ?? '').includes('html')) return null;
    const { scene } = await gltf.parseAsync(await r.arrayBuffer(), url.slice(0, url.lastIndexOf('/') + 1));
    return scene;
  } catch (e) { console.warn('model skipped', url, e); return null; }
}
export async function loadTexture(url: string, maxSize = 4096, anisotropy = 8): Promise<THREE.Texture | null> {
  try {
    const r = await fetch(url);
    if (!r.ok || !(r.headers.get('content-type') ?? '').startsWith('image')) return null;
    const blob = await r.blob();
    let bitmap = await createImageBitmap(blob, { colorSpaceConversion: 'none' });
    if (bitmap.width > maxSize) { const h = Math.round((bitmap.height * maxSize) / bitmap.width); const small = await createImageBitmap(blob, { colorSpaceConversion: 'none', resizeWidth: maxSize, resizeHeight: h, resizeQuality: 'high' }); bitmap.close(); bitmap = small; }
    const texture = new THREE.Texture(bitmap as unknown as HTMLImageElement);
    texture.flipY = false; texture.colorSpace = THREE.SRGBColorSpace; texture.anisotropy = anisotropy; texture.needsUpdate = true;
    texture.onUpdate = () => { bitmap.close(); texture.onUpdate = null as never; };
    return texture;
  } catch { return null; }
}

const frame = () => new Promise<void>((r) => { let done = false; const go = () => { if (!done) { done = true; r(); } }; requestAnimationFrame(go); setTimeout(go, 60); });
/**
 * Sends a big picture to the graphics card in strips, one per frame. A 4096 livery in one piece stops the replay for an eighth of a second,
 * and cars come close, and need theirs, in the middle of a shot.
 */
export async function uploadInStrips(renderer: THREE.WebGLRenderer, texture: THREE.Texture): Promise<void> {
  const bitmap = texture.image as ImageBitmap;
  if (!(bitmap instanceof ImageBitmap) || bitmap.width * bitmap.height <= 1024 * 1024 || texture.flipY || !texture.generateMipmaps) {
    renderer.initTexture(texture); return;
  }
  const strips = Math.ceil(bitmap.width * bitmap.height / (1024 * 1024)), release = texture.onUpdate;
  const { width, height } = bitmap, step = Math.ceil(height / strips), at = new THREE.Vector2();
  texture.onUpdate = null; texture.source = new THREE.Source({ width, height } as unknown as HTMLImageElement);
  texture.source.dataReady = false; texture.needsUpdate = true; renderer.initTexture(texture);   // only the room for it
  texture.generateMipmaps = false;
  for (let y = 0; y < height; y += step) {
    const h = Math.min(step, height - y), part = new THREE.Texture(await createImageBitmap(bitmap, 0, y, width, h, { colorSpaceConversion: 'none' }) as unknown as HTMLImageElement);
    part.flipY = false; part.colorSpace = texture.colorSpace; part.generateMipmaps = false;
    await frame();
    if (y + h >= height) texture.generateMipmaps = true;   // the smaller sizes are made once, after the last strip
    renderer.copyTextureToTexture(part, texture, null, at.set(0, y)); (part.image as unknown as ImageBitmap).close(); part.dispose();
  }
  // A glTF image can back several textures. Only its owner may close it.
  release?.(texture);
}

const models = new Map<string, Promise<THREE.Group | null>>(), baked = new Map<string, THREE.Group>();
const shareModel = (url: string) => { let p = models.get(url); if (!p) { p = loadModel(url); models.set(url, p); } return p; };

const COLORS: Record<TeamId, [string, string]> = {
  mclaren: ['#ff8000', '#101114'], redbull: ['#12204a', '#d5122e'], mercedes: ['#b9c2c6', '#00c7b5'], ferrari: ['#d4001a', '#ffffff'],
  astonmartin: ['#00594f', '#c6e000'], williams: ['#0b2fa8', '#6bb8ff'], alpine: ['#0a63c9', '#ff7ac0'], racingbulls: ['#e9ecf2', '#1c3fd0'],
  audi: ['#b3b5b8', '#f0370f'], haas: ['#e8e8ea', '#d5131f'], cadillac: ['#15161a', '#e8e8ea'],
};

/** Teams with a model of their own, listed by tools/publish_car.py. The others are not even asked for, so nothing is reported missing. */
let modelled: Promise<Set<string>> | null = null;
const modelledTeams = () => (modelled ??= getJson<string[]>('/models/cars/index.json').then((l) => new Set(l ?? [])));

/** One team's models, shared by both of its cars. Teams without a model yet drive the neutral demo car in their own colour. */
export class TeamAssets {
  manifest: CarManifest | null = null;
  private demo: CarManifest | null = null;
  /** Which levels are stand-ins, known once that level has loaded. */
  readonly stand: ('demo' | 'boxes' | null)[] = [null, null, null];
  private lods = new Map<number, Promise<THREE.Group | null>>();
  private boxes: THREE.Group | null = null;
  constructor(readonly team: TeamId) {}

  async init() {
    const own = (await modelledTeams()).has(this.team);
    [this.manifest, this.demo] = await Promise.all([own ? getJson<CarManifest>(`/models/cars/${this.team}.json`) : null, getJson<CarManifest>('/models/cars/demo.json')]);
    return this;
  }
  get color() { return this.manifest?.colors?.primary ?? COLORS[this.team][0]; }
  get radiusFront() { return this.manifest?.tyreRadiusFront ?? this.demo?.tyreRadiusFront ?? 0.355; }
  get radiusRear() { return this.manifest?.tyreRadiusRear ?? this.demo?.tyreRadiusRear ?? 0.36; }
  limit(i: number) { return this.manifest?.lods?.[i]?.maxDistance ?? this.demo?.lods?.[i]?.maxDistance; }

  lod(index: number): Promise<THREE.Group | null> {
    let p = this.lods.get(index);
    if (!p) {
      // Own model, else the neutral 2026 car in team colour, else plain boxes. A team may arrive one level at a time.
      const own = this.manifest?.lods?.[index]?.file, demo = this.demo?.lods?.[index]?.file;
      p = (async () => {
        let g = own ? await shareModel(resolve(own)) : null, url = own;
        if (!g && demo) { g = await shareModel(resolve(demo)); url = demo; if (g) this.stand[index] = 'demo'; }
        if (!g) { g = this.boxes ??= buildPlaceholderCar(...COLORS[this.team]); this.stand[index] = 'boxes'; }
        const make = () => (index === 2 ? bakeFarCar(g) : index === 1 ? bakeMidCar(g) : mergeCar(g));
        // Every team without a model drives the same car: bake it once, not once per team.
        if (this.stand[index] === 'boxes') return make();
        const key = `${url}|${index}`; let done = baked.get(key); if (!done) { done = make(); baked.set(key, done); } return done;
      })();
      this.lods.set(index, p);
    }
    return p;
  }
  driver(d: DriverMeta) { return this.manifest?.drivers?.[String(d.number)] ?? null; }
}
export const resolve = (file: string) => (file.startsWith('/') ? file : file.startsWith('models/') || file.startsWith('textures/') ? `/${file}` : `/models/cars/${file}`);

/** Tyre sidewall artwork per compound; plain coloured rings are drawn if the files are missing. */
export class TyreTextures {
  private map = new Map<Compound, THREE.Texture>();
  async init(anisotropy: number) {
    const index = await getJson<Record<string, string>>('/textures/tyres/index.json');
    await Promise.all((['SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET'] as Compound[]).map(async (c) => {
      const names = index?.[c] ? [index[c]] : [`${c.toLowerCase()}.webp`, `tyre_${c.toLowerCase()}.webp`, `${c.toLowerCase()}.png`];
      for (const n of names) {
        const t = await loadTexture(n.startsWith('/') ? n : `/textures/tyres/${n}`, 2048, anisotropy);
        if (t) { this.map.set(c, t); return; }
      }
    }));
  }
  get(c: Compound) { return this.map.get(c) ?? null; }
}
export const COMPOUND_COLOR: Record<Compound, string> = { SOFT: '#e8202c', MEDIUM: '#ffc21a', HARD: '#f2f2f2', INTERMEDIATE: '#2fae4a', WET: '#2371d8' };
