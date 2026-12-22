import * as THREE from 'three';
import type { RaceMeta } from '../../types';
import { getJson } from '../cars/assets';

/**
 * Starts of the 21 marshal sectors on our lap, in metres: the official list (data/geo/multiviewer.json) placed between the corners both maps share.
 * Good to about 20 m.
 */
const SECTORS = [0, 247, 430, 766, 1161, 1410, 1803, 1939, 2030, 2188, 2493, 2704, 2938, 3185, 3508, 3867, 4385, 5121, 5377, 5676, 5960];
export const marshalSector = (s: number) => { let n = SECTORS.length; for (let i = 0; i < SECTORS.length; i++) if (s >= SECTORS[i]) n = i + 1; return n; };

const LOOKS = ['off', 'green', 'yellow', 'double', 'safetyCar', 'vsc', 'red', 'chequered'] as const;
export type PanelLook = (typeof LOOKS)[number];
/** How long a green light stays on after a sector is clear. Our choice. */
const CLEAR = 12;

/** What the panel of a marshal sector shows at time t, from race control's messages. */
export class PanelStates {
  private flags: { t: number; sector: number; flag: string }[] = [];
  constructor(private race: RaceMeta) {
    for (const m of race.raceControl ?? []) { const n = /IN TRACK SECTOR (\d+)/.exec(m.message); if (m.flag && n) this.flags.push({ t: m.t, sector: Number(n[1]), flag: m.flag }); }
    this.flags.sort((a, b) => a.t - b.t);
  }
  at(sector: number, t: number): PanelLook {
    let track = 'green', since = -1e9; for (const s of this.race.trackStatus) if (s.t <= t) { if (s.status !== track) since = s.t; track = s.status; }
    if (track === 'red') return 'red'; if (track === 'vsc') return 'vsc'; if (track === 'safetyCar') return 'safetyCar';
    if (track === 'chequered') return sector === 1 || sector === 21 ? 'chequered' : this.local(sector, t);
    const here = this.local(sector, t); if (here === 'yellow' || here === 'double') return here;
    return t > 0 && t - since < CLEAR && since > 0 ? 'green' : here;
  }
  private local(sector: number, t: number): PanelLook {
    // Two messages at the same second mean the stronger one.
    let look: PanelLook = 'off', when = -1e9;
    for (const f of this.flags) {
      if (f.t > t) break; if (f.sector !== sector) continue;
      const next: PanelLook = f.flag === 'DOUBLE YELLOW' ? 'double' : f.flag === 'YELLOW' ? 'yellow' : 'green';
      if (f.t === when && (look === 'double' || next === 'green')) continue; look = next; when = f.t;
    }
    return look === 'green' && t - when > CLEAR ? 'off' : look;
  }
}

/** The eight pictures side by side, one texel per LED: 32 x 20 lamps. */
function art() {
  const W = 32, H = 20, c = document.createElement('canvas'); c.width = W * LOOKS.length; c.height = H; const g = c.getContext('2d')!;
  const fill = (k: number, colour: string) => { g.fillStyle = colour; g.fillRect(k * W, 0, W, H); };
  fill(0, '#000'); fill(1, '#00ff38'); fill(2, '#ffc400'); fill(3, '#ffc400'); fill(4, '#ffc400'); fill(5, '#ffc400'); fill(6, '#ff0a08'); fill(7, '#000');
  g.fillStyle = '#fff'; for (let y = 0; y < 4; y++) for (let x = 0; x < 6; x++) if ((x + y) % 2 === 0) g.fillRect(7 * W + 1 + x * 5, y * 5, 5, 5);
  g.fillStyle = '#000'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 17px Arial, sans-serif'; g.fillText('SC', 4 * W + 16, 11); g.font = '900 13px Arial, sans-serif'; g.fillText('VSC', 5 * W + 16, 11);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; return t;
}

interface PanelFile { panels: { id: number; s: number; x: number; y: number; z: number; yaw: number; w: number; h: number }[] }

/** The lit faces of the FIA light panels, one instanced draw. The dark housings belong to the circuit model. */
export class LightPanels {
  readonly group = new THREE.Group();
  private look!: THREE.InstancedBufferAttribute; private sectors: number[] = []; private states: PanelStates; private uTime = { value: 0 };
  constructor(race: RaceMeta) { this.states = new PanelStates(race); this.group.name = 'light panels'; }

  async load() {
    const file = await getJson<PanelFile>('/models/env/circuit_lightpanels.json'), list = file?.panels ?? []; if (!list.length) return;
    const g = new THREE.PlaneGeometry(1, 1), mesh = new THREE.InstancedMesh(g, undefined, list.length), m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
    list.forEach((p, i) => { const a = (p.yaw * Math.PI) / 180; mesh.setMatrixAt(i, m.compose(new THREE.Vector3(p.x + Math.sin(a) * 0.012, p.y, p.z + Math.cos(a) * 0.012), q.setFromAxisAngle(up, a), new THREE.Vector3(p.w, p.h, 1))); this.sectors.push(marshalSector(p.s)); });
    this.look = new THREE.InstancedBufferAttribute(new Float32Array(list.length), 1); g.setAttribute('aLook', this.look);
    mesh.material = new THREE.ShaderMaterial({
      name: 'M_LightPanel_live', uniforms: { uArt: { value: art() }, uTime: this.uTime },
      vertexShader: `attribute float aLook; varying vec2 vU; flat varying float vL; void main(){ vU = uv; vL = aLook; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }`,
      fragmentShader: `uniform sampler2D uArt; uniform float uTime; varying vec2 vU; flat varying float vL;
        void main(){
          vec2 led = vU * vec2(32.0, 20.0), cell = (floor(led) + 0.5) / vec2(32.0, 20.0), px = fwidth(led); float fine = smoothstep(0.25, 0.7, max(px.x, px.y));
          vec3 c = texture2D(uArt, vec2((mix(cell.x, clamp(vU.x, 0.02, 0.98), fine) + vL) / 8.0, mix(cell.y, vU.y, fine))).rgb;
          vec2 d = fract(led) - 0.5; float dot_ = mix(smoothstep(0.46, 0.30, length(d)) * 1.75, 1.0, fine);
          // Yellow blinks, double yellow swaps halves, red and green blink slowly, the letters stand.
          float beat = fract(uTime * 1.6), on = vL < 0.5 ? 0.0 : vL < 1.5 || vL > 3.5 && vL < 5.5 || vL > 6.5 ? 1.0 : vL > 2.5 && vL < 3.5 ? step(0.5, fract(beat + step(0.5, vU.x) * 0.5)) : step(beat, 0.55);
          gl_FragColor = vec4(c * dot_ * on * 7.0 + vec3(0.004), 1.0); }`,
    });
    mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; this.group.add(mesh);
  }

  update(t: number) {
    if (!this.look) return; this.uTime.value = t; let changed = false;
    for (let i = 0; i < this.sectors.length; i++) { const k = LOOKS.indexOf(this.states.at(this.sectors[i], t)); if (this.look.getX(i) !== k) { this.look.setX(i, k); changed = true; } }
    if (changed) this.look.needsUpdate = true;
  }
}
