import * as THREE from 'three';
import { trackPoint, type TrackMath } from '../core/track';
import { LAYER } from './floodlights';
import { HAZE_GLSL, shared } from '../render/shading';

/** The valley beyond the modelled city: dark desert ground fading into the haze. */
export function valley(cx: number, y: number, cz: number) {
  const m = new THREE.ShaderMaterial({
    uniforms: { uHaze: shared.uHaze },
    vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: /* glsl */ `varying vec3 vW; ${HAZE_GLSL}
      void main(){ vec3 d = vW - cameraPosition; float dist = length(d);
        // Quiet on purpose: the city model brings the street lights.
        gl_FragColor = vec4(haze(vec3(0.0062, 0.0060, 0.0064), d / dist, dist), 1.0); }`,
  });
  const g = new THREE.Mesh(new THREE.CircleGeometry(11000, 48).rotateX(-Math.PI / 2), m);
  g.position.set(cx, y, cz); g.name = 'valley'; g.layers.enable(LAYER.REFLECT); g.layers.enable(LAYER.MIRROR); g.frustumCulled = false; g.renderOrder = -5;
  return g;
}

/** Map view: a bright line along the lap whose width stays readable from 3 km up, with the three timed sectors in soft colours. */
export function mapLine(track: TrackMath) {
  const g = new THREE.Group(), p = trackPoint(), pos: number[] = [], side: number[] = [], along: number[] = [], idx: number[] = [], n = Math.floor(track.length / 6);
  for (let i = 0; i <= n; i++) { track.at((i / n) * track.length, p); for (const s of [-1, 1]) { pos.push(p.x, p.y + 2, p.z); side.push(p.lx * s, p.lz * s, s); along.push(i / n); } if (i < n) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('aSide', new THREE.Float32BufferAttribute(side, 3)); geo.setAttribute('aU', new THREE.Float32BufferAttribute(along, 1)); geo.setIndex(idx);
  const [a, b] = track.data.sectors, uniforms = { half: { value: 13 }, cut: { value: new THREE.Vector2(a / track.length, b / track.length) } };
  const layer = (half: number, color: string, order: number, tint: number) => {
    const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({
      uniforms: { half: { value: half }, cut: uniforms.cut }, side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true,
      vertexShader: 'attribute vec3 aSide; attribute float aU; uniform float half; varying float vE; varying float vU; void main(){ vE = aSide.z; vU = aU; gl_Position = projectionMatrix * viewMatrix * vec4(position + vec3(aSide.x, 0.0, aSide.y) * half, 1.0); }'.replace(/\bhalf\b/g, 'wide'),
      fragmentShader: `uniform vec2 cut; varying float vE; varying float vU; void main(){ float e = 1.0 - abs(vE); float k = smoothstep(0.0, fwidth(vE) * 1.5, e); vec3 c = ${color}; if (${tint.toFixed(1)} > 0.5) c = vU < cut.x ? vec3(1.0, 0.86, 0.72) : vU < cut.y ? vec3(0.80, 0.88, 1.0) : vec3(1.0, 0.76, 0.88); gl_FragColor = vec4(c, k); }`,
    }));
    (m.material as THREE.ShaderMaterial).uniforms.wide = { value: half }; m.renderOrder = order; m.frustumCulled = false; g.add(m);
  };
  layer(17, 'vec3(0.02, 0.018, 0.035)', 20, 0); layer(10, 'vec3(1.0)', 21, 1);
  g.visible = false; g.name = 'map line'; return g;
}
