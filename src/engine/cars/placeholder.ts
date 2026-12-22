import * as THREE from 'three';

/** Simple stand-in used only while a team's real model is missing. Same node names as the contract. */
export function buildPlaceholderCar(color: string, accent: string): THREE.Group {
  const root = new THREE.Group();
  const paint = new THREE.MeshPhysicalMaterial({ name: 'M_Livery', color, roughness: 0.42, clearcoat: 1, clearcoatRoughness: 0.05 });
  const carbon = new THREE.MeshStandardMaterial({ name: 'M_Carbon', color: 0x0c0c0e, roughness: 0.45 });
  const trim = new THREE.MeshPhysicalMaterial({ name: 'M_Accent', color: accent, roughness: 0.4, clearcoat: 1, clearcoatRoughness: 0.05 });
  const tyre = new THREE.MeshStandardMaterial({ name: 'M_TyreTread', color: 0x101011, roughness: 0.86 });
  const wall = new THREE.MeshStandardMaterial({ name: 'M_TyreWall', color: 0x141415, roughness: 0.7 });
  const rim = new THREE.MeshStandardMaterial({ name: 'M_Rim', color: 0x222428, roughness: 0.35, metalness: 0.8 });
  const disc = new THREE.MeshStandardMaterial({ name: 'M_BrakeDisc', color: 0x1a1a1a, roughness: 0.6 });
  const mesh = (g: THREE.BufferGeometry, m: THREE.Material, name = '') => { const o = new THREE.Mesh(g, m); o.name = name; return o; };
  const node = (name: string, x = 0, y = 0, z = 0, parent: THREE.Object3D = root) => { const o = new THREE.Group(); o.name = name; o.position.set(x, y, z); parent.add(o); return o; };

  // [z, half width, bottom, top, roundness]
  const loft = (rings: [number, number, number, number, number][], x = 0) => {
    const seg = 24, pos: number[] = [], idx: number[] = [];
    rings.forEach(([z, w, b, t, r]) => {
      for (let i = 0; i <= seg; i++) {
        const a = (i / seg) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
        const e = 2 / r;
        pos.push(x + Math.sign(c) * Math.pow(Math.abs(c), e) * w, (b + t) / 2 + Math.sign(s) * Math.pow(Math.abs(s), e) * (t - b) / 2, z);
      }
    });
    const row = seg + 1;
    for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < seg; i++) { const a = j * row + i, b = a + row; idx.push(a, a + 1, b, a + 1, b + 1, b); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    return g;
  };
  const body = node('body');
  body.add(mesh(loft([[2.55, 0.02, 0.2, 0.3, 2], [2.5, 0.12, 0.17, 0.34, 2.4], [2.2, 0.15, 0.2, 0.42, 2.6], [1.7, 0.19, 0.22, 0.54, 3], [1.0, 0.27, 0.2, 0.63, 3], [0.55, 0.34, 0.14, 0.66, 3], [0.1, 0.38, 0.1, 0.62, 3.4], [-0.35, 0.4, 0.1, 0.72, 3], [-0.5, 0.36, 0.1, 0.95, 2.4], [-1.0, 0.28, 0.1, 0.86, 2.2], [-1.6, 0.16, 0.12, 0.62, 2.2], [-2.0, 0.09, 0.2, 0.42, 2]]), paint));
  for (const s of [-1, 1]) {
    body.add(mesh(loft([[0.35, 0.2, 0.26, 0.56, 3.4], [0.0, 0.27, 0.2, 0.6, 3.4], [-0.6, 0.27, 0.12, 0.55, 3], [-1.2, 0.18, 0.08, 0.4, 2.6], [-1.7, 0.06, 0.06, 0.24, 2.4]], 0.46 * s), s > 0 ? trim : paint));
    const plate = mesh(new THREE.BoxGeometry(0.02, 0.27, 0.5), paint); plate.position.set(0.93 * s, 0.2, 2.3); body.add(plate);
    const end = mesh(new THREE.BoxGeometry(0.02, 0.62, 0.5), paint); end.position.set(0.5 * s, 0.62, -2.15); body.add(end);
    for (const [z, y] of [[1.7, 0.42], [1.7, 0.22], [-1.7, 0.42], [-1.7, 0.2]] as const) {
      const arm = mesh(new THREE.BoxGeometry(0.62, 0.02, 0.05), carbon); arm.position.set(0.5 * s, y, z); body.add(arm);
    }
    const mirror = mesh(new THREE.BoxGeometry(0.2, 0.07, 0.05), paint); mirror.position.set(0.56 * s, 0.72, 0.62); body.add(mirror);
    const glass = mesh(new THREE.PlaneGeometry(0.17, 0.05), new THREE.MeshBasicMaterial({ name: 'M_Mirror' }), s > 0 ? 'mirror_L' : 'mirror_R');
    glass.position.set(0.56 * s, 0.72, 0.59); glass.rotation.y = Math.PI; root.add(glass);
  }
  const floor = mesh(new THREE.BoxGeometry(1.5, 0.04, 3.0), carbon); floor.position.set(0, 0.06, -0.35); body.add(floor);
  const wing = mesh(new THREE.BoxGeometry(1.84, 0.02, 0.24), carbon); wing.position.set(0, 0.13, 2.42); body.add(wing);
  const main = mesh(new THREE.BoxGeometry(1.0, 0.025, 0.26), carbon); main.position.set(0, 0.8, -2.1); body.add(main);
  const light = mesh(new THREE.BoxGeometry(0.1, 0.05, 0.03), new THREE.MeshStandardMaterial({ name: 'M_RainLight', color: 0x220000, emissive: 0xff1010 })); light.position.set(0, 0.32, -2.12); body.add(light);
  const cam = mesh(new THREE.BoxGeometry(0.2, 0.05, 0.09), new THREE.MeshStandardMaterial({ name: 'M_TCam', color: 0x111111, roughness: 0.4 })); cam.position.set(0, 1.0, -0.5); body.add(cam);
  for (const s of [-1, 1]) { const ff = node(s > 0 ? 'fw_flap_L' : 'fw_flap_R', 0.46 * s, 0.17, 2.3); ff.add(mesh(new THREE.BoxGeometry(0.88, 0.015, 0.16), paint)); ff.userData = { closedDeg: 0, openDeg: 18 }; }
  const rf = node('rw_flap', 0, 0.9, -2.2); rf.add(mesh(new THREE.BoxGeometry(1.0, 0.02, 0.2), paint)); rf.children[0].rotation.x = 0.45; rf.userData = { closedDeg: 0, openDeg: -28 };
  const halo = node('halo');
  halo.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0.36, 0.72, -0.42], [0.33, 0.84, -0.1], [0.2, 0.9, 0.3], [0, 0.9, 0.48], [-0.2, 0.9, 0.3], [-0.33, 0.84, -0.1], [-0.36, 0.72, -0.42]].map((p) => new THREE.Vector3(...(p as [number, number, number])))), 40, 0.026, 10), carbon));
  const pillar = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.32, 10), carbon); pillar.position.set(0, 0.75, 0.56); pillar.rotation.x = 0.5; halo.add(pillar);
  const helmet = node('driver_helmet', 0, 0.8, -0.05); helmet.add(mesh(new THREE.SphereGeometry(0.135, 24, 18), new THREE.MeshPhysicalMaterial({ name: 'M_Helmet', color: accent, clearcoat: 1, roughness: 0.4 })));
  const wheelNode = node('steering_wheel', 0, 0.66, 0.42); wheelNode.rotation.x = 0.35;
  wheelNode.add(mesh(new THREE.BoxGeometry(0.28, 0.15, 0.03), carbon));
  const display = mesh(new THREE.PlaneGeometry(0.11, 0.07), new THREE.MeshBasicMaterial({ name: 'M_Display' }), 'wheel_display'); { const uv = display.geometry.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i)); } display.position.set(0, 0.015, -0.02); display.rotation.y = Math.PI; wheelNode.add(display);

  const wheel = (name: string, parent: THREE.Object3D, x: number, r: number, w: number) => {
    const g = node(name, 0, 0, 0, parent); g.position.x = x;
    const s = Math.sign(x) || 1, h = w / 2;
    const tread = new THREE.LatheGeometry([[r - 0.03, -h], [r - 0.004, -h + 0.03], [r, -h + 0.06], [r, h - 0.06], [r - 0.004, h - 0.03], [r - 0.03, h]].map(([a, b]) => new THREE.Vector2(a, b)), 48); tread.rotateZ(-Math.PI / 2);
    const side = new THREE.LatheGeometry([[0.24, h - 0.02], [0.29, h + 0.004], [r - 0.03, h]].map(([a, b]) => new THREE.Vector2(a, b)), 48); side.rotateZ(-Math.PI / 2);
    if (s < 0) side.scale(-1, 1, 1);
    const wm = wall.clone(); wm.side = THREE.DoubleSide;
    g.add(mesh(tread, tyre), mesh(side, wm));
    const cover = mesh(new THREE.CircleGeometry(0.24, 40), rim); cover.rotation.y = (s * Math.PI) / 2; cover.position.x = s * (h - 0.03); g.add(cover);
    for (let i = 0; i < 9; i++) { const sp = mesh(new THREE.BoxGeometry(0.012, 0.2, 0.03), carbon); sp.position.set(s * (h - 0.02), 0, 0); sp.geometry.translate(0, 0.12, 0); sp.rotation.x = (i / 9) * Math.PI * 2; g.add(sp); }
    return g;
  };
  for (const s of [-1, 1]) {
    const steer = node(s > 0 ? 'steer_FL' : 'steer_FR', 0.78 * s, 0.355, 1.7);
    wheel(s > 0 ? 'wheel_FL' : 'wheel_FR', steer, 0.0001 * s, 0.355, 0.29);
    const d = mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.03, 32), disc); d.rotation.z = Math.PI / 2; steer.add(d);
    const rear = node(s > 0 ? 'wheel_RL' : 'wheel_RR', 0.75 * s, 0.36, -1.7);
    wheel('tyre', rear, 0.0001 * s, 0.36, 0.375);
  }
  node('cam_cockpit', 0, 0.83, 0.06); node('cam_visor', 0, 0.83, 0.06); node('cam_tcam', 0, 1.08, -0.42); node('cam_nose', 0, 0.42, 2.15); node('cam_rear', 0, 1.0, -0.7);
  return root;
}
