import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const MOVING = /^(steer_|wheel_)(FL|FR|RL|RR)$|^(fw|rw)_flap|^steering_wheel$|^driver_helmet$|^cam_/, HOUSING = /^tcam_housing$/;
const ALONE = /^(mirror_[LR]|wheel_display|shift_lights)/;

/** Plain float copy with only the attributes asked for, moved into another frame. Handles quantised (meshopt) data. */
function bake(mesh: THREE.Mesh, matrix: THREE.Matrix4, keep: { name: string; size: number }[]) {
  const from = mesh.geometry, out = new THREE.BufferGeometry(), n = from.getAttribute('position').count;
  for (const { name, size } of keep) {
    const a = from.getAttribute(name), data = new Float32Array(n * size).fill(name === 'color' ? 1 : 0);
    if (a) for (let i = 0; i < n; i++) for (let c = 0; c < size; c++) data[i * size + c] = c < a.itemSize ? a.getComponent(i, c) : 1;
    out.setAttribute(name, new THREE.BufferAttribute(data, size));
  }
  const index = from.index ? Array.from(from.index.array) : Array.from({ length: n }, (_, i) => i);
  if (matrix.determinant() < 0) for (let i = 0; i < index.length; i += 3) { const t = index[i]; index[i] = index[i + 1]; index[i + 1] = t; }
  out.setIndex(index); out.applyMatrix4(matrix);
  if (!from.getAttribute('normal') && keep.some((k) => k.name === 'normal')) out.computeVertexNormals();
  return out;
}
const relative = (o: THREE.Object3D, to: THREE.Object3D) => new THREE.Matrix4().copy(to.matrixWorld).invert().multiply(o.matrixWorld);

/** One mesh per material inside every moving part. Pivots, cameras, mirrors and the display stay separate. */
export function mergeCar(source: THREE.Group): THREE.Group { rubber(source);
  const root = source.clone(true); root.updateMatrixWorld(true);
  const parts: THREE.Object3D[] = [root]; root.traverse((o) => { if (o !== root && (MOVING.test(o.name) || HOUSING.test(o.name))) parts.push(o); });
  const owner = (o: THREE.Object3D) => { let p: THREE.Object3D | null = o; while (p && !parts.includes(p)) p = p.parent; return p ?? root; };
  const groups = new Map<THREE.Object3D, Map<THREE.Material, THREE.Mesh[]>>();
  root.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh || ALONE.test(m.name) || Array.isArray(m.material) || (m as unknown as THREE.SkinnedMesh).isSkinnedMesh) return;
    const p = owner(m), by = groups.get(p) ?? new Map<THREE.Material, THREE.Mesh[]>(); groups.set(p, by);
    const list = by.get(m.material) ?? []; by.set(m.material, list); list.push(m);
  });
  const dead: THREE.Mesh[] = [];
  for (const [part, by] of groups) for (const [material, meshes] of by) {
    // A part that is itself a mesh keeps its node; only its geometry changes.
    if (meshes.length === 1) continue;
    const has = (n: string) => meshes.some((m) => m.geometry.getAttribute(n));
    const keep = [{ name: 'position', size: 3 }, { name: 'normal', size: 3 }];
    if (has('uv')) keep.push({ name: 'uv', size: 2 });
    if (has('uv1')) keep.push({ name: 'uv1', size: 2 });
    if (has('tangent') && meshes.every((m) => m.geometry.getAttribute('tangent'))) keep.push({ name: 'tangent', size: 4 });
    if (has('color')) keep.push({ name: 'color', size: 4 });
    const merged = mergeGeometries(meshes.map((m) => bake(m, relative(m, part), keep)));
    if (!merged) continue;
    const mesh = new THREE.Mesh(merged, material); mesh.name = `merged_${material.name}`; part.add(mesh); dead.push(...meshes);
  }
  for (const m of dead) {
    if (m.children.length || parts.includes(m)) { const g = new THREE.Group(); g.name = m.name; g.userData = m.userData; g.position.copy(m.position); g.quaternion.copy(m.quaternion); g.scale.copy(m.scale); for (const c of [...m.children]) g.add(c); m.parent!.add(g); }
    m.removeFromParent();
  }
  return root;
}

/** The models' tread is nearly black. Median of five frames of the pole lap onboard, linear: 0.28 of the road ahead (0.18 to 0.45); ours is measured the same way over five cars. */
const RUBBER = 1.6;
function rubber(source: THREE.Object3D) {
  source.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m?.map && m.color && /^M_TyreTread/.test(m.name) && !m.userData.rubber) { m.userData.rubber = true; m.color.multiplyScalar(RUBBER); } });
}

const average = new Map<THREE.Texture, THREE.Color>();
function meanColor(t: THREE.Texture) {
  let c = average.get(t); if (c) return c;
  c = new THREE.Color(1, 1, 1);
  try { const k = document.createElement('canvas'); k.width = k.height = 4; const g = k.getContext('2d', { willReadFrequently: true })!; g.drawImage(t.image as CanvasImageSource, 0, 0, 4, 4); const d = g.getImageData(0, 0, 4, 4).data; let r = 0, gg = 0, b = 0; for (let i = 0; i < 64; i += 4) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; } c.setRGB(r / 4080, gg / 4080, b / 4080, THREE.SRGBColorSpace); } catch { /* keep white */ }
  average.set(t, c); return c;
}

const PAINT = [{ name: 'position', size: 3 }, { name: 'normal', size: 3 }, { name: 'uv', size: 2 }, { name: 'color', size: 4 }];
const painted = (m: THREE.Mesh, k: THREE.Matrix4) => bake(m, k, PAINT);
/** Everything that is not paint, reduced to position, normal and one plain colour per vertex. */
function plain(m: THREE.Mesh, k: THREE.Matrix4) {
  const mat = m.material as THREE.MeshStandardMaterial, g = bake(m, k, [{ name: 'position', size: 3 }, { name: 'normal', size: 3 }, { name: 'color', size: 4 }]);
  const shade = mat.vertexColors ? g.getAttribute('color') : null, n = g.getAttribute('position').count, c = (mat.color ?? new THREE.Color(1, 1, 1)).clone();
  if (mat.map?.image) c.multiply(meanColor(mat.map)); if ((mat.metalness ?? 0) > 0.6) c.multiplyScalar(0.6);
  if (!mat.map && c.r > 0.4 && /^M_(Tyre|Carbon)/.test(mat.name)) c.setScalar(/Tread/.test(mat.name) ? 0.055 : 0.018);
  if (/^M_Mirror/.test(mat.name)) c.setScalar(0.05);
  const colours = new Float32Array(n * 3); for (let i = 0; i < n; i++) colours.set([c.r * (shade?.getX(i) ?? 1), c.g * (shade?.getY(i) ?? 1), c.b * (shade?.getZ(i) ?? 1)], i * 3);
  g.setAttribute('color', new THREE.BufferAttribute(colours, 3)); return g;
}
const plainMaterial = () => new THREE.MeshPhysicalMaterial({ name: 'M_Far', vertexColors: true, roughness: 0.6, specularIntensity: 0.5 });
/** Wheels in one draw each: tyre, rim, disc and nut become one mesh with plain vertex colours. */
export function plainWheels(root: THREE.Group): THREE.Group {
  root.updateMatrixWorld(true); const wheels: THREE.Object3D[] = [], material = plainMaterial(); root.traverse((o) => { if (/^wheel_(FL|FR|RL|RR)$/.test(o.name)) wheels.push(o); });
  for (const w of wheels) {
    const parts: THREE.Mesh[] = []; w.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && !Array.isArray(m.material)) parts.push(m); }); if (parts.length < 2) continue;
    const g = mergeGeometries(parts.map((m) => plain(m, relative(m, w)))); if (!g) continue;
    for (const m of parts) m.removeFromParent(); const one = new THREE.Mesh(g, material); one.name = `${w.name}_plain`; w.add(one);
  }
  return root;
}
const cameras = (root: THREE.Object3D, out: THREE.Group) => root.traverse((o) => { if (/^cam_/.test(o.name)) { const c = new THREE.Object3D(); c.name = o.name; c.userData = o.userData; relative(o, root).decompose(c.position, c.quaternion, c.scale); out.add(c); } });

/**
 * From about 28 m on: about 20 draw calls instead of 50. Paint, one plain mesh, lights, and wheels that still turn, steer, glow and carry the compound.
 * The flaps come in both positions; the car shows one or the other.
 */
export function bakeMidCar(source: THREE.Group): THREE.Group { rubber(source);
  const root = source.clone(true); root.updateMatrixWorld(true); const out = new THREE.Group(), rest = plainMaterial(); cameras(root, out);
  const turning: THREE.Object3D[] = [], flaps: THREE.Object3D[] = [];
  root.traverse((o) => { if (/^(steer|wheel)_(FL|FR|RL|RR)$/.test(o.name)) turning.push(o); else if (/^(fw|rw)_flap/.test(o.name) && 'closedDeg' in o.userData) flaps.push(o); });
  const up = (o: THREE.Object3D, list: THREE.Object3D[]) => { let p: THREE.Object3D | null = o; while (p && !list.includes(p)) p = p.parent; return p; };
  const nodes = new Map<THREE.Object3D, THREE.Group>();
  for (const o of turning) { const above = o.parent ? up(o.parent, turning) : null, n = new THREE.Group(); n.name = o.name; relative(o, above ?? root).decompose(n.position, n.quaternion, n.scale); (above ? nodes.get(above)! : out).add(n); nodes.set(o, n); }
  // One bucket per place and look; each becomes a single mesh.
  const buckets = new Map<string, { into: THREE.Object3D; material: THREE.Material; name: string; parts: THREE.BufferGeometry[] }>();
  const put = (id: string, into: THREE.Object3D, material: THREE.Material, name: string, g: THREE.BufferGeometry) => { const b = buckets.get(id) ?? { into, material, name, parts: [] }; buckets.set(id, b); b.parts.push(g); };
  const pose = new THREE.Matrix4();
  root.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh || Array.isArray(m.material)) return;
    const mat = m.material as THREE.MeshStandardMaterial, livery = mat.name.startsWith('M_Livery'), own = /^M_(TyreWall|BrakeDisc|RainLight|SideLight|ErsLight|TCam)/.test(mat.name);
    if (/^M_Display/.test(mat.name)) return;
    const flap = up(m, flaps);
    if (flap) {
      if (!livery) return;
      for (const [name, key] of [['flaps_closed', 'closedDeg'], ['flaps_open', 'openDeg']] as const) put(name, out, mat, name, painted(m, relative(flap, root).multiply(pose.makeRotationX(THREE.MathUtils.degToRad(Number(flap.userData[key] ?? 0)))).multiply(relative(m, flap))));
      return;
    }
    const wheel = up(m, turning), into = wheel ? nodes.get(wheel)! : out, k = relative(m, wheel ?? root);
    let unsprung = false; for (let p: THREE.Object3D | null = m; p; p = p.parent) if (/^(hub_|drum_)(FL|FR|RL|RR)/.test(p.name)) unsprung = true;
    // Parts on the hubs do not move with the body; the name keeps them out of the sprung group.
    const place = wheel ? wheel.name : unsprung ? 'drum_RL_static' : 'body';
    if (livery || own) put(`${place}|${mat.name}`, into, mat, wheel || !unsprung ? `${place}|${mat.name}` : 'drum_RL_paint', painted(m, k));
    else put(`${place}|rest`, into, rest, place === 'drum_RL_static' ? place : `${place}|rest`, plain(m, k));
  });
  for (const b of buckets.values()) { const g = mergeGeometries(b.parts); if (!g) continue; const m = new THREE.Mesh(g, b.material); m.name = b.name; b.into.add(m); }
  return out;
}

/** Far away a car is three draw calls: painted bodywork with its livery, the tyre walls with their coloured ring (television shows it from hundreds of metres), and everything else with plain vertex colours. */
export function bakeFarCar(source: THREE.Group): THREE.Group { rubber(source);
  const root = source.clone(true); root.updateMatrixWorld(true);
  const paint: THREE.BufferGeometry[] = [], rest: THREE.BufferGeometry[] = [], walls: THREE.BufferGeometry[] = []; let livery: THREE.Material | null = null, wall: THREE.Material | null = null; const out = new THREE.Group(); cameras(root, out);
  root.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh || Array.isArray(m.material)) return;
    const mat = m.material as THREE.MeshStandardMaterial, k = relative(m, root);
    if (mat.name.startsWith('M_Livery')) { livery = mat; paint.push(painted(m, k)); return; }
    if (mat.name.startsWith('M_TyreWall') && m.geometry.getAttribute('uv')) { wall = mat; walls.push(painted(m, k)); return; }
    if (!/^M_(RainLight|Display|Mirror)/.test(mat.name)) rest.push(plain(m, k));
  });
  if (paint.length && livery) { const m = new THREE.Mesh(mergeGeometries(paint)!, livery); m.name = 'far_paint'; out.add(m); }
  if (walls.length && wall) { const m = new THREE.Mesh(mergeGeometries(walls)!, wall); m.name = 'far_walls'; out.add(m); }
  if (rest.length) { const m = new THREE.Mesh(mergeGeometries(rest)!, plainMaterial()); m.name = 'far_rest'; out.add(m); }
  return out;
}
