import * as THREE from 'three';

/** Bellagio fountains: rows of jets whose heights follow a slow dance. The whole show is a function of time, on the GPU. */
export class Fountains {
  readonly mesh: THREE.Mesh;
  private uniforms = { now: { value: 0 }, fade: { value: 1 } };
  constructor(center: THREE.Vector3, length: number, yaw: number) {
    const jets = 130, per = 90, g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const a = new Float32Array(jets * per * 4), b = new Float32Array(jets * per * 2);
    for (let j = 0; j < jets; j++) for (let k = 0; k < per; k++) {
      const i = j * per + k; let x: number, z: number;
      if (j < 90) { const u = j / 89 - 0.5; x = u * length; z = Math.sin(u * Math.PI * 1.1) * length * 0.09; }
      else { const c = (j - 90) / 40, ring = j % 2 ? -1 : 1; x = ring * length * 0.2 + Math.cos(c * Math.PI * 4) * length * 0.07; z = length * 0.05 + Math.sin(c * Math.PI * 4) * length * 0.07; }
      a.set([x, z, k / per, j], i * 4); b.set([Math.random(), Math.random()], i * 2);
    }
    g.setAttribute('aA', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(b, 2)); g.instanceCount = jets * per;
    const material = new THREE.ShaderMaterial({
      uniforms: this.uniforms, transparent: true, depthWrite: false,
      vertexShader: /* glsl */ `attribute vec4 aA; attribute vec2 aB; uniform float now; varying vec2 vQ; varying float vA; varying float vH;
        void main(){ float j = aA.w, u = aA.x * 0.02;
          // Height is decided at launch, so a drop never changes its mind in mid-air.
          const float CYCLE = 5.2; float age = fract(aA.z + aB.x * 0.02 + now / CYCLE) * CYCLE, tb = now - age;
          float show = 0.5 + 0.5 * sin(tb * 0.11), dance = 0.5 + 0.5 * sin(u * 3.0 - tb * 1.4 + sin(tb * 0.3) * 2.0), all = 0.5 + 0.5 * sin(tb * 0.7);
          float top = 5.0 + 24.0 * pow(mix(dance, all, show), 2.0);
          if (j >= 90.0) top = 4.0 + 12.0 * (0.5 + 0.5 * sin(tb * 0.9 + j));
          float rise = sqrt(2.0 * top / 9.8), life = rise * 1.95, v0 = 9.8 * rise;
          float h = max(0.0, v0 * age - 4.9 * age * age), sway = sin(tb * 1.1 + u * 2.0) * 0.12;
          vec3 p = vec3(aA.x + (aB.x - 0.5) * (0.5 + age * 0.7) + sway * age * 3.0, h, aA.y + (aB.y - 0.5) * (0.5 + age * 0.7));
          float size = 0.28 + age * 0.34; vec4 m = modelViewMatrix * vec4(p, 1.0); m.xy += position.xy * vec2(size, size * (1.6 + 1.5 * abs(v0 - 9.8 * age) / v0));
          vQ = position.xy; vA = age > life ? 0.0 : 0.42 * (1.0 - 0.75 * age / life); vH = h; gl_Position = projectionMatrix * m; }`,
      fragmentShader: `varying vec2 vQ; varying float vA; varying float vH; uniform float fade; void main(){ float k = smoothstep(1.0, 0.0, dot(vQ, vQ)); vec3 c = mix(vec3(1.0, 0.86, 0.66), vec3(0.62, 0.70, 0.95), clamp(vH / 45.0, 0.0, 1.0)); gl_FragColor = vec4(c * 0.95, k * vA * fade); }`,
    });
    this.mesh = new THREE.Mesh(g, material); this.mesh.position.copy(center); this.mesh.rotation.y = yaw; this.mesh.frustumCulled = false; this.mesh.name = 'fountains';
  }
  update(t: number, camera: THREE.PerspectiveCamera) {
    this.uniforms.now.value = t + 4000;
    this.mesh.visible = this.mesh.position.distanceTo(camera.position) < 1500;
  }
}
