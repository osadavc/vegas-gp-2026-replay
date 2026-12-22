import * as THREE from 'three';
import type { Car } from '../cars/car';
import { LAYER } from '../env/floodlights';

/** Working wing mirrors for the focused car, one side per frame. */
export class Mirrors {
  private targets: THREE.WebGLRenderTarget[];
  private camera = new THREE.PerspectiveCamera(26, 2.6, 0.08, 450);
  private materials: THREE.ShaderMaterial[];
  private turn = 0;
  private owner: Car | null = null;
  private quads: { mesh: THREE.Mesh; original: THREE.Material; side: number }[] = [];
  constructor(private renderer: THREE.WebGLRenderer, private size: number) {
    this.targets = [0, 1].map(() => new THREE.WebGLRenderTarget(Math.max(4, size), Math.max(4, Math.round(size / 2.6)), { type: THREE.HalfFloatType, generateMipmaps: false }));
    this.camera.layers.set(LAYER.MIRROR);
    this.materials = this.targets.map((t) => new THREE.ShaderMaterial({
      uniforms: { t: { value: t.texture }, box: { value: new THREE.Vector4(0, 0, 1, 1) }, toCar: { value: new THREE.Matrix4() } },
      vertexShader: 'uniform mat4 toCar; varying vec3 vC; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vC = (toCar * w).xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
      // Seen from the seat, car-left is picture-left; the rear-facing camera already has car-left on its right.
      fragmentShader: 'uniform sampler2D t; uniform vec4 box; varying vec3 vC; void main(){ vec2 uv = (vC.xy - box.xy) / box.zw; gl_FragColor = vec4(texture2D(t, clamp(uv, 0.0, 1.0)).rgb * vec3(0.88, 0.91, 0.95), 0.0); }',
      side: THREE.DoubleSide,
    }));
  }

  private attach(car: Car) {
    for (const q of this.quads) q.mesh.material = q.original;
    this.quads = []; this.owner = car;
    const inv = car.root.matrixWorld.clone().invert(), box = new THREE.Box3(), m = new THREE.Matrix4(), v = new THREE.Vector3();
    for (const mesh of car.heroMirrors) {
      const side = mesh.name.startsWith('mirror_L') ? 0 : 1; box.makeEmpty();
      m.multiplyMatrices(inv, mesh.matrixWorld); const p = mesh.geometry.getAttribute('position');
      for (let i = 0; i < p.count; i++) box.expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(m));
      (this.materials[side].uniforms.box.value as THREE.Vector4).set(box.min.x, box.min.y, Math.max(1e-3, box.max.x - box.min.x), Math.max(1e-3, box.max.y - box.min.y));
      this.materials[side].userData.at = box.getCenter(new THREE.Vector3());
      this.quads.push({ mesh, original: mesh.material as THREE.Material, side }); mesh.material = this.materials[side];
    }
  }

  update(scene: THREE.Scene, car: Car | null, both: boolean) {
    if (!this.size || !car || !car.heroMirrors.length) return;
    if (this.owner !== car || this.quads[0]?.mesh !== car.heroMirrors[0]) this.attach(car);
    const inv = car.root.matrixWorld.clone().invert(), old = this.renderer.getRenderTarget();
    for (const mat of this.materials) (mat.uniforms.toCar.value as THREE.Matrix4).copy(inv);
    for (let k = 0; k < (both ? 2 : 1); k++) {
      const side = this.turn; this.turn = 1 - this.turn;
      const at = this.materials[side].userData.at as THREE.Vector3 | undefined; if (!at) continue;
      const c = this.camera; c.position.copy(at).add(new THREE.Vector3(0, 0, -0.06)).applyMatrix4(car.root.matrixWorld);
      const look = at.clone().add(new THREE.Vector3(side === 0 ? 0.6 : -0.6, -0.35, -10)).applyMatrix4(car.root.matrixWorld);
      c.up.set(0, 1, 0); c.lookAt(look); c.updateMatrixWorld();
      this.renderer.setRenderTarget(this.targets[side]); this.renderer.render(scene, c);
    }
    this.renderer.setRenderTarget(old);
  }
}
