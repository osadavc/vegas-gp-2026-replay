/** Wheels and pit tools as small meshes built in code. Wheel sizes are the 2026 ones used by the cars; tool shapes are estimated from footage. */
import * as THREE from 'three';

const instanced = (attributes: Record<string, [number[], number]>, index: number[]) => {
  const g = new THREE.InstancedBufferGeometry(); for (const [k, [data, size]] of Object.entries(attributes)) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(data), size)); g.setIndex(index); return g;
};

/** Unit wheel: radius 1 = the tyre's radius, width 1, axle along Z, outer face towards -Z. aPart: 0 rubber, 1 rim cover, 2 dark inside. */
export function wheelGeometry(segments = 24): THREE.InstancedBufferGeometry {
  // radius, z, part; from the outer hub across the tread to the inner side
  const line: [number, number, number][] = [[.02, -.40, 1], [.30, -.41, 1], [.60, -.385, 1], [.655, -.44, 1], [.665, -.455, 0], [.80, -.50, 0], [.93, -.475, 0], [.985, -.40, 0], [1, -.28, 0], [1, .28, 0], [.985, .40, 0], [.93, .475, 0], [.78, .50, 0], [.665, .45, 0], [.64, .30, 2], [.25, .10, 2], [.02, .08, 2]];
  const pos: number[] = [], nrm: number[] = [], part: number[] = [], index: number[] = [];
  for (let k = 0; k < line.length - 1; k++) {
    const [r0, z0, p] = line[k], [r1, z1, p1] = line[k + 1]; const dr = r1 - r0, dz = z1 - z0, m = Math.hypot(dr, dz) || 1, nr = dz / m, nz = -dr / m; const base = pos.length / 3; const kind = Math.max(p, p1 === 2 ? 2 : p);
    const soft = (i: number, own: [number, number]) => { const q = line[i], w = line[i + 1]; if (!q || !w || Math.max(q[2], w[2]) > 0 || kind > 0) return own; const a = w[0] - q[0], b = w[1] - q[1], n = Math.hypot(a, b) || 1; const x = own[0] + b / n, y = own[1] - a / n, l = Math.hypot(x, y) || 1; return [x / l, y / l] as [number, number]; };
    const n0 = soft(k - 1, [nr, nz]), n1 = soft(k + 1, [nr, nz]);
    for (let i = 0; i <= segments; i++) { const a = (i / segments) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); pos.push(c * r0, s * r0, z0, c * r1, s * r1, z1); nrm.push(c * n0[0], s * n0[0], n0[1], c * n1[0], s * n1[0], n1[1]); part.push(kind, kind); }
    for (let i = 0; i < segments; i++) { const a = base + i * 2; index.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  return instanced({ position: [pos, 3], aNrm: [nrm, 3], aPart: [part, 1] }, index);
}

/** aTool: 0 wheel gun, 1 jack, 2 release light. aFrame: 0 stands on the ground, 1 held in the hands, 2 lifting pad. aGlow: 1 red lamp, 2 green lamp. */
export function toolGeometry(): THREE.InstancedBufferGeometry {
  const pos: number[] = [], nrm: number[] = [], tool: number[] = [], frame: number[] = [], col: number[] = [], glow: number[] = [], index: number[] = [];
  const add = (g: THREE.BufferGeometry, t: number, f: number | ((x: number, y: number, z: number) => number), c: string, lamp = 0) => {
    const base = pos.length / 3, p = g.getAttribute('position'), n = g.getAttribute('normal'), k = new THREE.Color(c), id = g.getIndex()!;
    for (let i = 0; i < p.count; i++) { pos.push(p.getX(i), p.getY(i), p.getZ(i)); nrm.push(n.getX(i), n.getY(i), n.getZ(i)); tool.push(t); frame.push(typeof f === 'number' ? f : f(p.getX(i), p.getY(i), p.getZ(i))); col.push(k.r, k.g, k.b); glow.push(lamp); }
    for (let i = 0; i < id.count; i++) index.push(base + id.getX(i)); g.dispose();
  };
  const rod = (a: [number, number, number], b: [number, number, number], r: number, n = 6, r2 = r) => {
    const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), l = d.length(); const g = new THREE.CylinderGeometry(r2, r, l, n, 1); g.translate(0, l / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); return g.translate(...a);
  };
  const box = (x: number, y: number, z: number, w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
  // Wheel gun, held: socket forward, grip down, air hose to the back.
  add(rod([0, 0, -.16], [0, 0, .07], .048, 8), 0, 1, '#22252a'); add(rod([0, 0, .07], [0, 0, .24], .040, 8, .046), 0, 1, '#b9bdc2'); add(rod([0, 0, -.19], [0, 0, -.16], .040, 8), 0, 1, '#e8b400'); add(rod([0, -.02, -.09], [0, -.17, -.12], .020, 6), 0, 1, '#15171a');
  const hose = new THREE.CatmullRomCurve3([[0, -.17, -.12], [.02, -.30, -.20], [.08, -.40, -.42], [.16, -.43, -.80], [.30, -.44, -1.25]].map((v) => new THREE.Vector3(...v))); add(new THREE.TubeGeometry(hose, 7, .014, 4), 0, 1, '#d9a800');
  // Jack: a lever from the hands to a low frame on two wheels, with the pad under the car.
  const J = '#c9ccd1'; add(rod([-.17, 0, 0], [.17, 0, 0], .016, 6), 1, 1, '#17191c');
  for (const x of [-1, 1]) { const g = rod([x * .16, 0, 0], [x * .13, .13, .80], .017, 6); const p = g.getAttribute('position'); add(g, 1, (_, __, z) => (z > .4 ? 0 : 1), J); void p; add(rod([x * .13, .13, .80], [x * .09, .07, 1.14], .018, 6), 1, 0, J); add(rod([x * .15, .075, .80], [x * .19, .075, .80], .075, 12), 1, 0, '#1c1e22'); }
  add(rod([-.15, .10, .80], [.15, .10, .80], .014, 6), 1, 0, J); add(box(0, .085, 1.12, .24, .05, .16), 1, 2, '#33363b');
  // Release light: hangs from the boom above the nose, facing the driver.
  add(box(0, 0, 0, .34, .20, .10), 2, 1, '#101216'); add(rod([0, .10, 0], [0, .72, 0], .015, 6), 2, 1, '#3a3e45'); add(box(-.08, 0, .052, .13, .15, .012), 2, 1, '#050505', 1); add(box(.08, 0, .052, .13, .15, .012), 2, 1, '#050505', 2);
  return instanced({ position: [pos, 3], aNrm: [nrm, 3], aTool: [tool, 1], aFrame: [frame, 1], aCol: [col, 3], aGlow: [glow, 1] }, index);
}

/** aTool: 0 folding chair, 1 TV camera on a tripod, 2 TV camera on the shoulder, 3 marshal's flag. aFrame: 0 on the ground, 1 held, 2 flag cloth. aGlow: 1 red lamp, 2 cloth. A negative colour takes the colour of the instance. */
export function gearGeometry(chairs: boolean): THREE.InstancedBufferGeometry {
  const pos: number[] = [], nrm: number[] = [], tool: number[] = [], frame: number[] = [], col: number[] = [], glow: number[] = [], index: number[] = [];
  const add = (g: THREE.BufferGeometry, t: number, f: number, c: string | null, lamp = 0) => {
    if ((t === 0) !== chairs) { g.dispose(); return; } // there are many chairs and few cameras: two lists
    const base = pos.length / 3, p = g.getAttribute('position'), n = g.getAttribute('normal'), k = c ? new THREE.Color(c) : { r: -1, g: 0, b: 0 }, id = g.getIndex()!;
    for (let i = 0; i < p.count; i++) { pos.push(p.getX(i), p.getY(i), p.getZ(i)); nrm.push(n.getX(i), n.getY(i), n.getZ(i)); tool.push(t); frame.push(f); col.push(k.r, k.g, k.b); glow.push(lamp); }
    for (let i = 0; i < id.count; i++) index.push(base + id.getX(i)); g.dispose();
  };
  type P = [number, number, number];
  const rod = (a: P, b: P, r: number, n = 5, r2 = r) => { const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), l = d.length(); const g = new THREE.CylinderGeometry(r2, r, l, n, 1); g.translate(0, l / 2, 0); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); return g.translate(...a); };
  const box = (x: number, y: number, z: number, w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
  // Folding chair, seat .45 high, facing +Z.
  for (const x of [-.21, .21]) { add(rod([x, 0, .20], [x, .84, -.24], .012), 0, 0, '#3a3d42'); add(rod([x * .92, 0, -.24], [x * .92, .45, .17], .012), 0, 0, '#3a3d42'); }
  add(box(0, .45, -.02, .42, .025, .40), 0, 0, null); add(box(0, .74, -.215, .42, .20, .02).rotateX(0), 0, 0, null); add(rod([-.21, .03, .185], [.21, .03, .185], .009), 0, 0, '#3a3d42');
  // Box lens camera: turns about the head at 1.38 m; the operator stands .62 m behind.
  const D = '#16181b';
  for (const a of [0.5, 2.6, 4.7]) { add(rod([Math.sin(a) * .48, .02, Math.cos(a) * .48], [Math.sin(a) * .06, 1.22, Math.cos(a) * .06], .024, 6, .018), 1, 0, '#23262a'); }
  add(rod([0, 1.18, 0], [0, 1.34, 0], .075, 10), 1, 0, D); add(box(0, 1.50, -.10, .17, .26, .40), 1, 0, '#1b1d21'); add(box(0, 1.52, .36, .25, .25, .52), 1, 0, '#24272c'); add(box(0, 1.53, .66, .29, .23, .10), 1, 0, '#0c0d0f'); add(box(0, 1.69, .10, .035, .06, .34), 1, 0, D);
  add(box(0, 1.74, -.22, .22, .16, .16), 1, 0, '#0c0d0f'); for (const x of [-1, 1]) add(rod([x * .08, 1.36, -.04], [x * .22, 1.17, -.30], .013), 1, 0, '#2b2e33'); add(box(0, 1.665, .30, .03, .02, .03), 1, 0, '#100', 1);
  // Shoulder camera, lens along +Z, in the frame of the hands' prop bone.
  add(box(0, 0, 0, .13, .20, .34), 2, 1, '#1d2024'); add(box(0, .01, -.23, .12, .16, .13), 2, 1, '#101215'); add(rod([0, .02, .17], [0, .02, .36], .052, 12, .060), 2, 1, D); add(rod([0, .02, .36], [0, .02, .44], .075, 12, .085), 2, 1, '#0a0b0c');
  add(box(0, .15, .04, .03, .03, .26), 2, 1, D); add(rod([.075, .13, .08], [.075, .13, .34], .022, 8), 2, 1, '#2a2c30'); add(box(.10, .05, .13, .08, .06, .12), 2, 1, '#0c0d0f'); add(box(-.02, .115, .17, .02, .02, .02), 2, 1, '#100', 1);
  // Flag: pole in the hand, cloth near its end.
  add(rod([0, -.14, 0], [0, 1.02, 0], .011, 5), 3, 1, '#d8d8d2'); const cloth = new THREE.PlaneGeometry(1, 1, 8, 3).translate(.5, .5, 0); add(cloth, 3, 2, null, 2);
  return instanced({ position: [pos, 3], aNrm: [nrm, 3], aTool: [tool, 1], aFrame: [frame, 1], aCol: [col, 3], aGlow: [glow, 1] }, index);
}
