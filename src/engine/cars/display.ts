import * as THREE from 'three';
import type { RaceMeta } from '../../types';
import type { Telemetry } from '../../data/telemetry';

/** The live screen on the steering wheel. */
export class WheelDisplay {
  readonly canvas = document.createElement('canvas');
  readonly texture: THREE.CanvasTexture;
  readonly material: THREE.MeshBasicMaterial;
  private g: CanvasRenderingContext2D;
  private key = '';
  /** The strip of shift lights above the screen, where the wheel has one. */
  readonly strip: THREE.MeshBasicMaterial;
  hasStrip = false;
  private sg: CanvasRenderingContext2D;
  private lit = -1;
  constructor() {
    this.canvas.width = 768; this.canvas.height = 480;
    this.g = this.canvas.getContext('2d')!;
    const sc = document.createElement('canvas'); sc.width = 720; sc.height = 48; this.sg = sc.getContext('2d')!;
    const st = new THREE.CanvasTexture(sc); st.colorSpace = THREE.SRGBColorSpace; st.flipY = false; st.anisotropy = 8;
    this.strip = new THREE.MeshBasicMaterial({ map: st, name: 'M_ShiftLight_live' }); this.strip.color.setScalar(3.2);
    this.strip.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a = 0.0;'); };
    this.texture = new THREE.CanvasTexture(this.canvas); this.texture.colorSpace = THREE.SRGBColorSpace; this.texture.flipY = false; this.texture.anisotropy = 8;
    this.material = new THREE.MeshBasicMaterial({ map: this.texture }); this.material.color.setScalar(1.25); this.material.name = 'M_Display_live';
    // Alpha 0 tells the shutter blur that the screen rides with the car.
    this.material.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a = 0.0;'); };
  }
  draw(tel: Telemetry, race: RaceMeta, i: number, t: number, color: string) {
    const gear = Math.round(tel.value(i, 'gear', t)), kph = Math.round(tel.value(i, 'speed', t)), rpm = tel.value(i, 'rpm', t), pos = Math.round(tel.value(i, 'position', t));
    const gap = tel.value(i, 'interval', t), thr = tel.value(i, 'throttle', t), brk = tel.value(i, 'brake', t);
    let lap = 1; for (let k = race.lapRows.length - 1; k >= 0; k--) { const r = race.lapRows[k]; if (r.driver === race.drivers[i].number && r.tStart <= t) { lap = Math.max(lap, r.lap); } }
    const lit = Math.max(0, Math.min(15, Math.round(((rpm - 8200) / 3900) * 15)));
    if (this.hasStrip && lit !== this.lit) {
      this.lit = lit; const s = this.sg; s.fillStyle = '#030304'; s.fillRect(0, 0, 720, 48);
      for (let k = 0; k < 15; k++) { s.beginPath(); s.arc(24 + k * 48, 24, 13, 0, 7); s.fillStyle = k < lit ? (k < 8 ? '#ff2a22' : '#3d62ff') : '#101116'; s.fill(); }
      this.strip.map!.needsUpdate = true;
    }
    const key = [this.hasStrip ? lit > 0 : lit, gear, kph, Math.round(rpm / 60), pos, Number.isFinite(gap) ? gap.toFixed(1) : '-', Math.round(thr / 4), brk > 10, lap, i].join('|');
    if (key === this.key) return;
    this.key = key;
    const g = this.g, W = 768, H = 480;
    g.fillStyle = '#05070b'; g.fillRect(0, 0, W, H);
    const text = (s: string, x: number, y: number, size: number, fill: string, align: CanvasTextAlign = 'center', weight = 700) => { g.font = `${weight} ${size}px "SF Pro Display", "Inter", system-ui, sans-serif`; g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = fill; g.fillText(s, x, y); };
    // A wheel with its own light strip gets the whole screen for numbers.
    g.save(); if (this.hasStrip) { g.translate(0, -52); g.scale(1, 1.1); }
    if (!this.hasStrip) for (let k = 0; k < 15; k++) { g.beginPath(); g.arc(44 + k * 48.5, 34, 17, 0, 7); g.fillStyle = k < lit ? (k < 5 ? '#27e36a' : k < 10 ? '#ff3030' : '#4c7dff') : '#171b23'; g.fill(); }
    text(gear === 0 ? 'N' : String(gear), W / 2, 226, 252, '#ffffff', 'center', 800);
    text(String(kph), 132, 142, 92, '#ffffff'); text('km/h', 132, 202, 30, '#8c97aa');
    text(`P${pos || '-'}`, 636, 142, 92, '#ffffff'); text('position', 636, 202, 30, '#8c97aa');
    text(`${lap}`, 132, 290, 66, '#ffffff'); text(`lap of ${race.laps}`, 132, 340, 28, '#8c97aa');
    const ahead = pos === 1 ? 'lead' : Number.isFinite(gap) ? `+${gap.toFixed(1)}` : '-';
    text(ahead, 636, 290, 62, pos === 1 ? '#27e36a' : '#ffd24a'); text('to car ahead', 636, 340, 28, '#8c97aa');
    const bar = (y: number, v: number, c: string) => { g.fillStyle = '#171b23'; g.beginPath(); g.roundRect(40, y, W - 80, 22, 11); g.fill(); if (v > 0.02) { g.fillStyle = c; g.beginPath(); g.roundRect(40, y, Math.max(22, (W - 80) * v), 22, 11); g.fill(); } };
    bar(392, thr / 100, '#27e36a'); bar(428, brk > 10 ? 1 : 0, '#ff3030');
    g.restore(); g.fillStyle = color; g.fillRect(0, H - 14, W, 14);
    this.texture.needsUpdate = true;
  }
}
