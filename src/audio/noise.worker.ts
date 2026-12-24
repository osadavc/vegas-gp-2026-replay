import { raceNoise } from './race';
import type { EngineSpec } from './tables';

self.onmessage = ({ data }: MessageEvent<{ spec: EngineSpec; rate: number }>) => {
  const beds = raceNoise(data.spec, data.rate);
  self.postMessage(beds, { transfer: Object.values(beds).map((b) => b.buffer) });
};
