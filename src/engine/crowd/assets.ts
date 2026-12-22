/** Loads the spectator meshes, motion clips and atlases built by blender/env/crowd. */
import * as THREE from 'three';

/** close = within a few metres of the camera. */
export type Lod = 'close' | 'near' | 'mid';
export interface Clip { name: string; seconds: number; start: number; frames: number; track: number }
interface Header {
  bones: string[]; parts: string[]; regions: string[];
  rest: Record<'male' | 'female', number[][]>; headCentre: Record<'male' | 'female', number[]>; rows: Record<'male' | 'female', number>;
  /** Pit stop and staff poses for the male skeleton; `start` is the row in the whole texture. */
  pitClips: Clip[];
  clips: Clip[]; meshes: { name: string; sex: 'male' | 'female'; lod: Lod; vertices: number; triangles: number }[];
  animRows: number; animWidth: number; sections: Record<string, { offset: number; count: number; type: string }>;
}
export interface CrowdAssets {
  head: Header; part: Record<string, number>; clip: Record<string, number>;
  geometry(sex: 'male' | 'female', lod: Lod, parts: string[]): THREE.InstancedBufferGeometry;
  anim: THREE.DataTexture; detail: THREE.Texture; faces: THREE.Texture; flags: THREE.Texture;
}

const TYPES: Record<string, new (b: ArrayBuffer, o: number, n: number) => THREE.TypedArray> = {
  float32: Float32Array, int8: Int8Array, uint8: Uint8Array, uint16: Uint16Array, float16: Uint16Array,
};

export async function loadCrowdAssets(base = '/models/env/'): Promise<CrowdAssets> {
  const loader = new THREE.TextureLoader();
  const [buffer, detail, flags, faces] = await Promise.all([
    fetch(`${base}crowd_people.bin`).then((r) => { if (!r.ok) throw new Error(`crowd_people.bin: ${r.status}`); return r.arrayBuffer(); }),
    loader.loadAsync(`${base}crowd_detail.webp`), loader.loadAsync(`${base}crowd_flags.webp`), loader.loadAsync(`${base}crowd_faces.webp`),
  ]);
  const n = new DataView(buffer).getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, n))) as Header;
  const get = (name: string) => { const s = head.sections[name]; return new TYPES[s.type](buffer, 8 + n + s.offset, s.count); };

  const anim = new THREE.DataTexture(get('anim') as Uint16Array<ArrayBuffer>, head.animWidth, head.animRows, THREE.RGBAFormat, THREE.HalfFloatType);
  anim.minFilter = anim.magFilter = THREE.LinearFilter; anim.generateMipmaps = false; anim.needsUpdate = true;
  detail.flipY = flags.flipY = faces.flipY = true; faces.colorSpace = THREE.NoColorSpace; faces.anisotropy = 4; detail.colorSpace = THREE.NoColorSpace; flags.colorSpace = THREE.SRGBColorSpace; detail.anisotropy = 4; flags.anisotropy = 4;

  const shared = new Map<string, Record<string, THREE.BufferAttribute>>();
  const attributes = (key: string) => {
    let a = shared.get(key);
    if (!a) {
      a = {
        position: new THREE.BufferAttribute(get(`${key}_pos`), 3), aHeavy: new THREE.BufferAttribute(get(`${key}_heavy`), 3),
        aNormal: new THREE.BufferAttribute(get(`${key}_nrm`), 4, true), aUv: new THREE.BufferAttribute(get(`${key}_uv`), 2),
        aKind: new THREE.BufferAttribute(get(`${key}_id`), 4), aSkin: new THREE.BufferAttribute(get(`${key}_skin`), 4),
      };
      shared.set(key, a);
    }
    return a;
  };
  const index = (list: string[]) => Object.fromEntries(list.map((v, i) => [v, i]));
  const part = index(head.parts);
  return {
    head, part, clip: index(head.clips.map((c) => c.name)), anim, detail, faces, flags,
    /** A mesh with only the listed optional parts; everyone always has the core body. */
    geometry(sex, lod, parts) {
      const key = `${sex}_${lod}`; const a = attributes(key); const kind = a.aKind.array; const tri = get(`${key}_tri`);
      const keep = new Set(['core', ...parts].map((p) => part[p])); const out: number[] = [];
      for (let i = 0; i < tri.length; i += 3) if (keep.has(kind[tri[i] * 4 + 1])) out.push(tri[i], tri[i + 1], tri[i + 2]);
      const g = new THREE.InstancedBufferGeometry();
      for (const [k, v] of Object.entries(a)) g.setAttribute(k, v);
      g.setIndex(new THREE.BufferAttribute(new Uint16Array(out), 1));
      return g;
    },
  };
}
