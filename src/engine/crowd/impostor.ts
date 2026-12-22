/** Bakes the pictures used for distant people from the same meshes and motion, once, on the GPU (nothing extra to download). */
import * as THREE from 'three';
import type { CrowdAssets } from './assets';
import { BAKED, BAKE_FRAG, BAKE_VERT, CELL } from './shaders';

export interface Impostors { target: THREE.WebGLRenderTarget; grid: THREE.Vector2; poses: number; table: THREE.Vector4[] }

export function bakeImpostors(gl: THREE.WebGLRenderer, assets: CrowdAssets, shared: Record<string, THREE.IUniform>): Impostors {
  const table: THREE.Vector4[] = []; const poses: { clip: number; u: number }[] = [];
  assets.head.clips.forEach((c, i) => {
    const [frames, repeats] = BAKED[c.name] ?? [1, 1]; table.push(new THREE.Vector4(poses.length, frames, repeats, 0));
    for (let k = 0; k < frames; k++) poses.push({ clip: i, u: (k + .5) / frames / repeats });
  });
  while (table.length < 24) table.push(table[0]);

  const per = CELL.yaws * CELL.pitches.length; const cells = poses.length * per * 2;
  const grid = new THREE.Vector2(CELL.cols, Math.ceil(cells / CELL.cols));
  const target = new THREE.WebGLRenderTarget(grid.x * CELL.w, grid.y * CELL.h, { count: 2, samples: 4, depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, type: THREE.UnsignedByteType, colorSpace: THREE.NoColorSpace });
  const scene = new THREE.Scene(); const garbage: { dispose(): void }[] = [];
  (['male', 'female'] as const).forEach((sex, si) => {
    const g = assets.geometry(sex, 'near', sex === 'male' ? ['hairShort', 'cap', 'phone', 'camera'] : ['hairLong', 'beanie', 'phone', 'camera']);
    const shot = new Float32Array(poses.length * per * 4), show = new Float32Array(poses.length * per); let k = 0; const base = si ? assets.head.rows.female : assets.head.rows.male;
    const P = assets.part; const body = (1 << P.core) | (1 << P.hairShort) | (1 << P.hairLong) | (1 << P.cap) | (1 << P.beanie);
    poses.forEach((p, pi) => CELL.pitches.forEach((pitch, hi) => { for (let y = 0; y < CELL.yaws; y++) {
      const c = assets.head.clips[p.clip]; shot.set([base + c.start + p.u * c.frames, (y * Math.PI) / 4, (pitch * Math.PI) / 180, (si * poses.length + pi) * per + hi * CELL.yaws + y], k * 4);
      show[k++] = body | (/film|sitPhone/i.test(c.name) ? 1 << P.phone : 0) | (c.name === 'photo' ? 1 << P.camera : 0);
    } }));
    g.setAttribute('aShot', new THREE.InstancedBufferAttribute(shot, 4)); g.setAttribute('aShow', new THREE.InstancedBufferAttribute(show, 1)); g.instanceCount = k;
    const m = new THREE.ShaderMaterial({ vertexShader: BAKE_VERT, fragmentShader: BAKE_FRAG, glslVersion: THREE.GLSL3, uniforms: { ...shared, uGrid: { value: grid }, uSex: { value: si } }, side: THREE.DoubleSide, blending: THREE.NoBlending });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; scene.add(mesh); garbage.push(m, g);
  });
  const old = { target: gl.getRenderTarget(), auto: gl.autoClear, color: gl.getClearColor(new THREE.Color()), alpha: gl.getClearAlpha(), xr: gl.xr.enabled };
  gl.xr.enabled = false; gl.autoClear = true; gl.setClearColor(0x000000, 0); gl.setRenderTarget(target); gl.render(scene, new THREE.OrthographicCamera());
  gl.setRenderTarget(old.target); gl.autoClear = old.auto; gl.setClearColor(old.color, old.alpha); gl.xr.enabled = old.xr;
  for (const g of garbage) g.dispose();
  return { target, grid, poses: poses.length, table };
}
