import * as THREE from 'three';
import type { Telemetry } from '../../data/telemetry';
import { FLAG_PIT, type RaceMeta } from '../../types';
import { clamp } from '../core/math';
import { trackPoint, type TrackMath } from '../core/track';

/** Average lateral position in the replay data and braking intensity, every 10 m. The feed snaps cars to one line, so the lateral part is an estimate. */
export class RacingLine {
  readonly step = 10;
  readonly d: Float32Array; readonly rubber: Float32Array;
  constructor(private track: TrackMath, race: RaceMeta | null, telemetry: Telemetry | null) {
    const n = Math.ceil(track.length / this.step);
    this.d = new Float32Array(n); this.rubber = new Float32Array(n).fill(0.55);
    if (!race || !telemetry) return;
    const sum = new Float64Array(n), count = new Float64Array(n), brake = new Float64Array(n);
    try {
      for (let i = 0; i < race.drivers.length; i += 1) {
        for (let t = 120; t < race.tEnd - 60; t += 0.47) {
          if (telemetry.value(i, 'flags', t) & FLAG_PIT) continue;
          const v = telemetry.value(i, 'speed', t); if (v < 40) continue;
          const k = Math.floor(track.wrap(telemetry.value(i, 'dist', t)) / this.step) % n;
          sum[k] += telemetry.value(i, 'd', t); count[k]++; if (telemetry.value(i, 'brake', t) > 20) brake[k]++;
        }
      }
    } catch (e) { console.warn('racing line skipped', e); return; }
    const raw = new Float32Array(n);
    for (let k = 0; k < n; k++) raw[k] = count[k] ? sum[k] / count[k] : NaN;
    for (let k = 0; k < n; k++) {
      let a = 0, w = 0, b = 0;
      for (let j = -3; j <= 3; j++) { const q = (k + j + n) % n; if (Number.isFinite(raw[q])) { const g = 4 - Math.abs(j); a += raw[q] * g; w += g; b += (brake[q] / Math.max(1, count[q])) * g; } }
      this.d[k] = w ? a / w : 0; this.rubber[k] = clamp(0.5 + (w ? b / w : 0) * 0.55, 0, 1);
    }
  }
  at(s: number, a: Float32Array) { const f = this.track.wrap(s) / this.step, n = a.length, i = Math.floor(f) % n, u = f - Math.floor(f); return a[i] + (a[(i + 1) % n] - a[i]) * u; }
}

/** Gives any road mesh the per-vertex data the asphalt shader needs: lateral offset, racing line, half width, rubber. */
export function addRoadAttribute(geometry: THREE.BufferGeometry, matrix: THREE.Matrix4, track: TrackMath, line: RacingLine) {
  if (geometry.getAttribute('aRoad')) return;
  const pos = geometry.getAttribute('position'), v = new THREE.Vector3(), out = new Float32Array(pos.count * 4), along = new Float32Array(pos.count), at = { s: 0, d: 0, dist: 0 }, p = trackPoint();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i).applyMatrix4(matrix); track.locate(v.x, v.z, at); track.at(at.s, p);
    out[i * 4] = at.d; out[i * 4 + 1] = line.at(at.s, line.d); out[i * 4 + 2] = at.d > 0 ? p.wl : p.wr; out[i * 4 + 3] = line.at(at.s, line.rubber); along[i] = at.s;
  }
  geometry.setAttribute('aRoad', new THREE.BufferAttribute(out, 4)); geometry.setAttribute('aS', new THREE.BufferAttribute(along, 1));
}

/** Plain circuit built from track.json, shown only until (or unless) the modelled one loads. */
export function placeholderCircuit(track: TrackMath) {
  const g = new THREE.Group(); g.name = 'stand-in circuit';
  const p = trackPoint(), n = track.n;
  const strip = (at: (i: number) => [number, number, number, number][], name: string, material: THREE.Material) => {
    const pos: number[] = [], idx: number[] = [], width = at(0).length;
    for (let i = 0; i <= n; i++) { track.at((i % n) * track.step, p); for (const [d, y] of at(i % n)) pos.push(p.x + p.lx * d, p.y + y, p.z + p.lz * d); }
    for (let i = 0; i < n; i++) for (let j = 0; j < width - 1; j++) { const a = i * width + j, b = a + width; idx.push(a, a + 1, b, a + 1, b + 1, b); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, material); m.name = name; m.receiveShadow = true; g.add(m); return m;
  };
  const road = new THREE.MeshStandardMaterial({ name: 'M_Asphalt' }), side = new THREE.MeshStandardMaterial({ name: 'M_AsphaltRunoff' });
  const white = new THREE.MeshStandardMaterial({ name: 'M_PaintWhite', color: 0xe8e8e8, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const concrete = new THREE.MeshStandardMaterial({ name: 'M_Concrete', color: 0x8d8f93, roughness: 0.85, side: THREE.DoubleSide });
  strip(() => [[p.wl, 0, 0, 0], [p.wl / 2, 0, 0, 0], [0, 0, 0, 0], [-p.wr / 2, 0, 0, 0], [-p.wr, 0, 0, 0]], 'road', road);
  strip(() => [[p.wallL, 0, 0, 0], [p.wl, 0, 0, 0]], 'runoff L', side); strip(() => [[-p.wr, 0, 0, 0], [-p.wallR, 0, 0, 0]], 'runoff R', side);
  strip(() => [[p.wl, 0.004, 0, 0], [p.wl - 0.12, 0.004, 0, 0]], 'line L', white); strip(() => [[-p.wr + 0.12, 0.004, 0, 0], [-p.wr, 0.004, 0, 0]], 'line R', white);
  strip(() => [[p.wallL + 0.4, 1.05, 0, 0], [p.wallL, 1.05, 0, 0], [p.wallL, 0, 0, 0]], 'wall L', concrete); strip(() => [[-p.wallR, 0, 0, 0], [-p.wallR, 1.05, 0, 0], [-p.wallR - 0.4, 1.05, 0, 0]], 'wall R', concrete);
  return g;
}
