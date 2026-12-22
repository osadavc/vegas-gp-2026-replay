/**
 * What the spectators sit on: steps, rows of seats, aisles between the bays, a rail and a cloth skirt in front, closed sides.
 * Built from the rows of crowd_zones.json, so it always fits the people. Temporary aluminium stands; colours and seat shape are estimated.
 */
import * as THREE from 'three';
import type { TrackData } from '../../types';
import { LIGHT_SHARE, zoneTint } from './people';
import { LIGHT } from './shaders';
import type { Zone } from './zones';

const TREAD = [.105, .108, .112], RISER = [.060, .062, .066], SEAT = [.150, .155, .165], AISLE = [.23, .23, .225], SKIRT = [.030, .031, .035], RAIL = [.36, .37, .38];
const VERT = /* glsl */ `
attribute vec3 aColor; attribute vec4 aTint; attribute vec2 aInfo; varying vec3 vColor, vN, vView; varying vec4 vTint; varying vec2 vInfo; varying float vSoft;
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
void main() {
  vColor = aColor; vTint = aTint; vInfo = aInfo; vN = normal; vSoft = 0.; vView = cameraPosition - position; vec4 mvPosition = viewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mvPosition;
  #include <logdepthbuf_vertex>
  #include <fog_vertex>
}`;
const FRAG = /* glsl */ `
precision highp float; varying vec3 vColor, vN, vView; varying vec4 vTint; varying vec2 vInfo; uniform float uPpm;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
${LIGHT}
void main() {
  #include <logdepthbuf_fragment>
  vec3 n = normalize(vN), v = normalize(vView); if (dot(n, v) < 0.) n = -n;
  // A step is .36 m high. Where that is only a few pixels, steps, seats and aisles melt into one surface, otherwise they shimmer when the camera moves.
  float melt = 1. - smoothstep(9., 34., uPpm / length(vView)); vec3 all = normalize(vec3(sin(vInfo.x), 1.1, cos(vInfo.x))); n = normalize(mix(n, all, melt * .96)); vec3 c = mix(vColor, vec3(.088, .090, .095), melt * .94);
  gl_FragColor = vec4(lightCrowd(c, n, v, vInfo.x, vTint, mix(vInfo.y, .62, melt), 1.), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

export class Stands {
  readonly group = new THREE.Group(); private readonly material: THREE.ShaderMaterial;
  constructor(zones: Zone[], shared: Record<string, THREE.IUniform>, track: TrackData | null) {
    this.group.name = 'stands'; this.material = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, fog: true, side: THREE.DoubleSide, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uSky: shared.uSky, uGround: shared.uGround, uFlood: shared.uFlood, uNeon: shared.uNeon, uLevel: shared.uLevel, uPpm: shared.uPpm } });
    for (const z of zones) if (z.kind === 'stand' && z.rows?.length) this.add(z, track);
  }

  private add(zone: Zone, track: TrackData | null) {
    const rows = zone.rows!, pos: number[] = [], nor: number[] = [], col: number[] = [], tint: number[] = [], info: number[] = [], index: number[] = []; const ends = new Map<string, number>(), cell = (p: readonly number[]) => `${Math.round(p[0] / 1.6)}:${Math.round(p[1] / .3)}:${Math.round(p[2] / 1.6)}`;
    for (const r of rows) for (const p of [r.a, r.b]) for (const dx of [-1, 0, 1]) for (const dz of [-1, 0, 1]) { const k = cell([p[0] + dx * 1.6, p[1], p[2] + dz * 1.6]); ends.set(k, (ends.get(k) ?? 0) + 1); }
    for (const r of rows) {
      const fx = Math.sin(r.yaw), fz = Math.cos(r.yaw), lx = fz, lz = -fx; const mx = (r.a[0] + r.b[0]) / 2, mz = (r.a[2] + r.b[2]) / 2, half = Math.abs((r.b[0] - r.a[0]) * lx + (r.b[2] - r.a[2]) * lz) / 2, y = r.a[1];
      let s = 0, side = 1, ground = y - 1.9; if (track) { let best = Infinity; for (let q = 0; q < track.count; q += 6) { const e = (track.x[q] - mx) ** 2 + (track.z[q] - mz) ** 2; if (e < best) { best = e; s = (q / track.count) * track.length; ground = track.y[q]; side = Math.sign((mx - track.x[q]) * track.leftX[q] + (mz - track.z[q]) * track.leftZ[q]); } } }
      const t = zoneTint(s, side, mx, mz), share = LIGHT_SHARE.stand * (1 - .5 * Math.min(1, Math.max(0, (y - ground - 2) / 10)));
      /** Four corners given as (left, up, forward); the normal follows from their order. */
      const quad = (c: readonly number[], ao: number, ...p: [number, number, number][]) => {
        const w = p.map(([l, u, f]) => [mx + lx * l + fx * f, y + u, mz + lz * l + fz * f]), i = pos.length / 3; const a = w[1].map((v, k) => v - w[0][k]), b = w[3].map((v, k) => v - w[0][k]), n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], m = Math.hypot(...n) || 1;
        for (const v of w) { pos.push(...v); nor.push(n[0] / m, n[1] / m, n[2] / m); col.push(...c); tint.push(t[0], t[1], t[2], share); info.push(r.yaw, ao); } index.push(i, i + 1, i + 2, i, i + 2, i + 3);
      };
      const H = half + .648, A = half + .08, S = half - .02, top = .36;
      quad(TREAD, .45, [-A, 0, .4], [A, 0, .4], [A, 0, -.4], [-A, 0, -.4]); quad(RISER, .5, [-H, 0, -.4], [H, 0, -.4], [H, top, -.4], [-H, top, -.4]);
      quad(SEAT, .6, [-S, .44, .02], [S, .44, .02], [S, .44, -.36], [-S, .44, -.36]); quad(SEAT, .5, [-S, .38, .02], [S, .38, .02], [S, .44, .02], [-S, .44, .02]); quad(SEAT, .75, [-S, .50, -.37], [S, .50, -.37], [S, .80, -.42], [-S, .80, -.42]);
      // Aisles: lighter half steps on both sides of the bay.
      for (const k of [-1, 1]) { quad(AISLE, .8, [k * A, 0, .4], [k * H, 0, .4], [k * H, 0, -.02], [k * A, 0, -.02]); quad(AISLE, .7, [k * A, .18, -.02], [k * H, .18, -.02], [k * H, .18, -.4], [k * A, .18, -.4]); quad(AISLE, .5, [k * A, 0, -.02], [k * H, 0, -.02], [k * H, .18, -.02], [k * A, .18, -.02]); }
      const low = !rows.some((o) => o !== r && Math.abs(o.a[1] - y + .36) < .06 && ((o.a[0] + o.b[0]) / 2 - mx) ** 2 + ((o.a[2] + o.b[2]) / 2 - mz) ** 2 < 2.2); const floor = ground - y - .4;
      if (low) { quad(SKIRT, 1, [-H, floor, .55], [H, floor, .55], [H, .04, .55], [-H, .04, .55]); quad(TREAD, .9, [-H, .04, .55], [H, .04, .55], [H, 0, .4], [-H, 0, .4]); for (const u of [1.02, .55]) { quad(RAIL, 1, [-H, u, .59], [H, u, .59], [H, u + .05, .59], [-H, u + .05, .59]); quad(RAIL, 1, [-H, u + .05, .59], [H, u + .05, .59], [H, u + .05, .54], [-H, u + .05, .54]); } const n = Math.max(1, Math.round(H)); for (let k = 0; k < n; k++) { const l = -H + (2 * H * (k + .5)) / n; // never at the ends: the next bay starts there
        quad(RAIL, 1, [l - .022, .05, .53], [l + .022, .05, .53], [l + .022, 1.02, .53], [l - .022, 1.02, .53]); } }
      // The side panel ends exactly where the one of the next step begins, so that no strip is drawn twice.
      let pitch = .8; for (const o of rows) if (o !== r && Math.abs(o.a[1] - y - .36) < .06) { const ox = (o.a[0] + o.b[0]) / 2 - mx, oz = (o.a[2] + o.b[2]) / 2 - mz; if (ox * ox + oz * oz < 2.2) pitch = Math.min(pitch, -(ox * fx + oz * fz)); }
      const back = .398 - pitch;
      for (const k of [-1, 1]) { const e = [mx + lx * (half * k), y, mz + lz * (half * k)]; if ((ends.get(cell(e)) ?? 0) < 2) quad(SKIRT, .9, [k * H, floor, .396], [k * H, floor, back], [k * H, .9, back], [k * H, .9, .396]); }
    }
    const g = new THREE.BufferGeometry(); const put = (k: string, d: number[], n: number) => g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(d), n));
    put('position', pos, 3); put('normal', nor, 3); put('aColor', col, 3); put('aTint', tint, 4); put('aInfo', info, 2); g.setIndex(index); g.computeBoundingSphere();
    const mesh = new THREE.Mesh(g, this.material); mesh.name = `stand-${zone.id}`; mesh.matrixAutoUpdate = false; this.group.add(mesh);
  }
  dispose() { for (const m of this.group.children) (m as THREE.Mesh).geometry.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
