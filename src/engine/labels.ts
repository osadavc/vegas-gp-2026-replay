import * as THREE from 'three';
import type { DriverMeta } from '../types';
import type { CarState } from './cars/state';

/** Driver name tags: crisp HTML pills that follow the cars. */
export class Labels {
  readonly root = document.createElement('div');
  private tags: { el: HTMLDivElement; dot: HTMLDivElement; dotOn: boolean; shown: number; x: number; y: number; width: number }[] = [];
  private v = new THREE.Vector3();
  constructor(drivers: DriverMeta[], onPick: (n: number) => void) {
    this.root.className = 'vegas-tags';
    Object.assign(this.root.style, { position: 'absolute', inset: '0', overflow: 'hidden', pointerEvents: 'none' });
    for (const d of drivers) {
      const el = document.createElement('div');
      Object.assign(el.style, { position: 'absolute', left: '0', top: '0', display: 'flex', alignItems: 'center', gap: '6px', padding: '3px 9px 3px 7px', borderRadius: '999px', background: 'rgba(18,16,30,.82)', color: '#fff', fontSize: '12px', fontWeight: '650', lineHeight: '1.25', whiteSpace: 'nowrap', willChange: 'transform', opacity: '0', visibility: 'hidden', pointerEvents: 'auto', cursor: 'pointer', boxShadow: '0 1px 6px rgba(0,0,0,.28)' });
      const dot = document.createElement('span'); Object.assign(dot.style, { width: '9px', height: '9px', borderRadius: '50%', background: d.color, flex: 'none' });
      const name = document.createElement('span'); name.textContent = d.lastName;
      el.append(dot, name); el.addEventListener('click', () => onPick(d.number)); el.title = `Follow ${d.firstName} ${d.lastName}`;
      const mark = document.createElement('div'); Object.assign(mark.style, { position: 'absolute', left: '0', top: '0', width: '11px', height: '11px', borderRadius: '50%', background: d.color, boxShadow: '0 0 0 2px #fff, 0 1px 5px rgba(0,0,0,.6)', visibility: 'hidden', pointerEvents: 'auto', cursor: 'pointer', willChange: 'transform' });
      mark.title = el.title; mark.addEventListener('click', () => onPick(d.number)); el.style.zIndex = '2';
      this.root.append(mark, el); this.tags.push({ el, dot: mark, dotOn: false, shown: 0, x: 0, y: 0, width: 46 + d.lastName.length * 7 });
    }
  }
  private placed: { x: number; y: number; w: number; h: number }[] = [];
  private clear(x: number, y: number, w: number, h: number, self = -1) { return !this.placed.some((p, i) => i !== self && Math.abs(p.x - x) < (p.w + w) / 2 + 4 && Math.abs(p.y - y) < (p.h + h) / 2 + 3); }
  update(on: boolean, states: CarState[], camera: THREE.PerspectiveCamera, w: number, h: number, focus: number, mode: string, order: number[]) {
    const map = mode === 'map', own = mode !== 'heli' && mode !== 'tv' && !map;
    this.placed.length = 0;
    const seen = (i: number, up: number) => { const s = states[i]; this.v.set(s.x, s.y + up, s.z).applyMatrix4(camera.matrixWorldInverse); const depth = -this.v.z; this.v.applyMatrix4(camera.projectionMatrix); return depth > 0 && Math.abs(this.v.x) < 1.02 && Math.abs(this.v.y) < 1.02 ? depth : 0; };
    // Map: a dot exactly where each car is, then names wherever they do not cover a dot or another name.
    for (const i of order) {
      const tag = this.tags[i], at = map && states[i].visible && seen(i, 0) > 0;
      if (at) { tag.x = (this.v.x * 0.5 + 0.5) * w; tag.y = (0.5 - this.v.y * 0.5) * h; this.placed.push({ x: tag.x, y: tag.y, w: 12, h: 12 }); tag.dot.style.transform = `translate3d(${tag.x.toFixed(1)}px,${tag.y.toFixed(1)}px,0) translate(-50%,-50%)${i === focus ? ' scale(1.45)' : ''}`; tag.dot.style.zIndex = i === focus ? '3' : '1'; }
      if (at !== tag.dotOn) { tag.dotOn = at; tag.dot.style.visibility = at ? 'visible' : 'hidden'; }
    }
    for (const i of order) {
      const tag = this.tags[i], s = states[i]; let show = 0;
      if (map && tag.dotOn) {
        const dx = tag.width / 2 + 13;
        for (const [ox, oy] of [[dx, 0], [-dx, 0], [0, -24], [0, 24]]) if (this.clear(tag.x + ox, tag.y + oy, tag.width, 22)) { tag.x += ox; tag.y += oy; show = 1; this.placed.push({ x: tag.x, y: tag.y, w: tag.width, h: 22 }); break; }
      } else if (!map && on && s.visible && !(own && i === focus)) {
        const depth = seen(i, 1.35), zoomed = depth * Math.tan((camera.fov * Math.PI) / 360);
        if (depth > 0 && zoomed < 34) {
          const x = (this.v.x * 0.5 + 0.5) * w, y = (0.5 - this.v.y * 0.5) * h - 26;
          // One clear tag beats a pile of them: a tag that would touch another stays hidden.
          if (this.placed.length < 7 && this.clear(x, y, tag.width, 24)) { this.placed.push({ x, y, w: tag.width, h: 24 }); show = Math.min(1, Math.max(0, (34 - zoomed) / 16)); tag.x = x; tag.y = y; }
        }
      }
      if (show > 0) tag.el.style.transform = `translate3d(${tag.x.toFixed(1)}px,${tag.y.toFixed(1)}px,0) translate(-50%,-50%)`;
      if (Math.abs(show - tag.shown) > 0.01) { tag.el.style.opacity = show.toFixed(2); tag.el.style.visibility = show > 0 ? 'visible' : 'hidden'; tag.shown = show; }
    }
  }
}
