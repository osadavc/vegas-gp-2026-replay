// pose= value for a camera at lap distance s, offset d (+ left), height h, looking towards s2 d2 h2: node src/engine/dev/pose.mjs s d h s2 d2 h2 fov
import { readFileSync } from 'node:fs';
const t = JSON.parse(readFileSync('public/data/track.json', 'utf8')), n = t.x.length, a = process.argv.slice(2).map(Number);
const at = (s, d, h) => { const i = Math.round((((s % t.length) + t.length) % t.length) / (t.length / n)) % n; return [t.x[i] + t.leftX[i] * d, t.y[i] + h, t.z[i] + t.leftZ[i] * d]; };
const p = at(a[0], a[1], a[2]), q = at(a[3], a[4], a[5]), dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2];
console.log([...p, Math.atan2(dx, dz) * 57.29578, Math.atan2(dy, Math.hypot(dx, dz)) * 57.29578, 0, a[6] ?? 40].map((v) => +v.toFixed(4)).join(','));
