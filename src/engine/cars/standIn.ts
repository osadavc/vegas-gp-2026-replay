import * as THREE from 'three';
import type { DriverMeta } from '../../types';

/** One car per team runs the yellow T-camera. From research/cars, except 18, which is estimated. */
export const YELLOW_TCAM = new Set([43, 5, 77, 44, 1, 12, 30, 55, 87, 6, 18]);

/** Where the shared car's artwork carries the race number: centre and height in a 4096 sheet, turn in quarter circles, mirrored or not. */
const SPOTS: [x: number, y: number, h: number, turn: number, flip: boolean][] = [
  [241, 861, 92, 2, false], [241, 1097, 92, 0, false], [525, 1777, 84, 1, false], [2840, 2310, 78, 2, false], [3583, 2310, 78, 2, true],
];
const NAMES: [x: number, y: number, h: number, turn: number][] = [[1313, 1526, 74, 2], [1311, 2030, 74, 0]];
const SIZE = 2048, K = SIZE / 4096;
const made = new Map<number, THREE.Texture>();

/** A plain team-coloured coat for the shared car: number and driver code only, no invented sponsors. */
export function numberPlate(driver: DriverMeta, color: string): THREE.Texture {
  const old = made.get(driver.number); if (old) return old;
  const c = document.createElement('canvas'); c.width = c.height = SIZE; const g = c.getContext('2d')!;
  g.fillStyle = color; g.fillRect(0, 0, SIZE, SIZE);
  const k = new THREE.Color(color), light = 0.2126 * k.r + 0.7152 * k.g + 0.0722 * k.b;
  g.fillStyle = light > 0.22 ? '#101216' : '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  const write = (text: string, x: number, y: number, h: number, turn: number, flip: boolean) => {
    g.save(); g.translate(x * K, y * K); g.rotate((turn * Math.PI) / 2); if (flip) g.scale(-1, 1);
    g.font = `900 ${h * K * 1.36}px "Arial Black", Arial, sans-serif`; g.fillText(text, 0, 0); g.restore();
  };
  for (const [x, y, h, turn, flip] of SPOTS) write(String(driver.number), x, y, String(driver.number).length > 1 ? h * 0.8 : h, turn, flip);
  for (const [x, y, h, turn] of NAMES) write(driver.code, x, y, h, turn, false);
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  made.set(driver.number, t); return t;
}
