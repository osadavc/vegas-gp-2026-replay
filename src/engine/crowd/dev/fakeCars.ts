/** Made-up cars at a steady pace, for tests that need an even stream of them (?fake=1). */
import type { Telemetry } from '../../../data';
import { FLAG_VISIBLE, type TrackData } from '../../../types';
import { trackAt } from '../zones';

export function fakeCars(track: TrackData): Telemetry {
  const v = 62; const s = (i: number, t: number) => (t < 0 ? 0 : v * t) - 8 - i * (t < 0 ? 8 : 8 + Math.min(60, t * .8));
  return {
    index: (n) => n - 1, value: (i, c) => (c === 'position' ? i + 1 : 0), series: () => ({ data: [], hz: 1, scale: 1, tStart: 0 }),
    pose(i, t, o) { const p = trackAt(track, s(i, t)), q = trackAt(track, s(i, t) + 2); o.x = p.x; o.y = p.y; o.z = p.z; o.yaw = Math.atan2(q.x - p.x, q.z - p.z); o.speed = t < 0 ? 0 : v * 3.6; o.steer = 0; o.flags = FLAG_VISIBLE; return o; },
  };
}
