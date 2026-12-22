import * as THREE from 'three';
import { LAYER } from '../env/floodlights';

/** Live reflections for the focused car and the road round it: one or two cube faces a frame, all six after a jump. */
export class ReflectionProbe {
  private cube: THREE.WebGLCubeRenderTarget;
  private rig: THREE.CubeCamera;
  private pmrem: THREE.PMREMGenerator;
  private filtered: THREE.WebGLCubeRenderTarget;
  private face = 0;
  private last = new THREE.Vector3(1e9, 0, 0);
  constructor(private renderer: THREE.WebGLRenderer, size: number, private facesPerFrame: number) {
    this.cube = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: false, minFilter: THREE.LinearFilter });
    this.cube.texture.mapping = THREE.CubeReflectionMapping;
    this.rig = new THREE.CubeCamera(0.4, 1100, this.cube);
    this.rig.children.forEach((c) => c.layers.set(LAYER.REFLECT));
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this.filtered = this.pmrem.fromCubemap(this.cube.texture) as THREE.WebGLCubeRenderTarget;
  }
  get texture() { return this.filtered.texture; }

  update(scene: THREE.Scene, x: number, y: number, z: number, force = false, filter = true) {
    const jump = force || Math.hypot(x - this.last.x, z - this.last.z) > 25;
    this.last.set(x, y, z);
    this.rig.position.set(x, y, z); this.rig.updateMatrixWorld(true);
    const r = this.renderer;
    if (this.rig.coordinateSystem !== r.coordinateSystem) { this.rig.coordinateSystem = r.coordinateSystem; this.rig.updateCoordinateSystem(); this.rig.updateMatrixWorld(true); }
    const count = jump ? 6 : this.facesPerFrame;
    const old = r.getRenderTarget();
    for (let i = 0; i < count; i++) {
      const camera = this.rig.children[this.face] as THREE.PerspectiveCamera;
      r.setRenderTarget(this.cube, this.face); r.render(scene, camera);
      this.face = (this.face + 1) % 6;
    }
    if (jump || filter) this.pmrem.fromCubemap(this.cube.texture, this.filtered);
    r.setRenderTarget(old);
  }
}

/** Fixed soft night light for buildings, stands and anything far from the action. */
export function makeAmbientMap(renderer: THREE.WebGLRenderer, sky: THREE.Object3D) {
  const scene = new THREE.Scene();
  const dome = sky.clone(); dome.visible = true; scene.add(dome);
  const ground = new THREE.Mesh(new THREE.CircleGeometry(900, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.055, 0.05, 0.06) })); ground.position.y = -4; scene.add(ground);
  const glow = (x: number, y: number, z: number, w: number, h: number, c: THREE.Color) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); scene.add(m); };
  glow(300, 60, -60, 160, 60, new THREE.Color(1.1, 0.35, 0.75)); glow(-280, 70, 120, 170, 70, new THREE.Color(1.3, 0.8, 0.35)); glow(-60, 70, -300, 200, 60, new THREE.Color(0.35, 0.5, 1.3)); glow(80, 50, 300, 180, 50, new THREE.Color(1.1, 0.65, 0.4));
  scene.traverse((o) => o.layers.enableAll());
  const g = new THREE.PMREMGenerator(renderer); const rt = g.fromScene(scene, 0.06, 0.5, 6000); g.dispose();
  return rt.texture;
}
