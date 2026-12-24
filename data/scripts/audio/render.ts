/** Plays the replay's own sound engine without a browser and writes a wav, so it can be measured the same way as the real recordings.
 *  bun data/scripts/audio/render.ts <out.wav> <race second> <length> inside:<car> | beside:<car>:<metres> | at:x,y,z,fx,fz   [solo] [raw] */
import { readFileSync, writeFileSync } from 'node:fs';
import { raceMessage } from '../../../src/audio/race';
const root = new URL('../../../', import.meta.url).pathname,
  [out, t0s, lens, view, ...flags] = process.argv.slice(2),
  t0 = +t0s,
  len = +lens,
  SR = 48000,
  B = 128;
const ab = (p: string) => {
    const b = readFileSync(root + p);
    return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer;
  },
  js = (p: string) => JSON.parse(readFileSync(root + p, 'utf8'));
const g = globalThis as any;
g.sampleRate = SR;
g.currentTime = 0;
g.AudioWorkletProcessor = class {
  port = { onmessage: null, postMessage() {} };
};
let Sound: any;
g.registerProcessor = (_: string, c: any) => {
  Sound = c;
};
await import('../../../src/audio/vegas.worklet.js');
const race = js('public/data/race.json'),
  spec = js('public/audio/engine.json'),
  v = new Sound(),
  send = (m: any) => v.take(m),
  [kind, a, b] = view.split(':');
const msg = raceMessage(
  race,
  ab('public/data/telemetry.bin'),
  spec,
  js('public/audio/drive.json'),
  ab('public/audio/drive.bin'),
  SR,
  js('public/audio/motors.json'),
  ab('public/audio/motors.bin'),
  undefined,
  js('public/data/track.json'),
);
send(msg);
const idx = race.drivers.findIndex((d: any) => d.number === +a);
if (kind === 'inside') {
  send({ kind: 'ear', ear: { id: 1, car: idx, inside: true, others: 0.09, x: 0, y: 1, z: 0, fx: 0, fz: 1 } });
} else if (kind === 'beside') {
  const i = Math.round((t0 + len / 2 - msg.tStart) * msg.hz),
    yaw = msg.YAW[idx][i] * msg.yawScale,
    m = +(b ?? 9),
    x = msg.X[idx][i] + Math.cos(yaw) * m,
    z = msg.Z[idx][i] - Math.sin(yaw) * m;
  send({ kind: 'ear', ear: { id: 1, car: -1, x, y: msg.Y[idx][i] + 1.7, z, fx: -Math.cos(yaw), fz: Math.sin(yaw), high: 1.7 } });
} else {
  const [x, y, z, fx, fz] = a.split(',').map(Number);
  send({ kind: 'ear', ear: { id: 1, car: -1, x, y, z, fx, fz, high: 1.7 } });
}
if (flags.includes('solo')) send({ kind: 'solo', car: idx });
if (flags.includes('raw')) v.even = false;
const lead = 1.5,
  n = Math.floor(((len + lead) * SR) / B),
  L = new Float32Array(n * B),
  R = new Float32Array(n * B);
let agc = 0,
  worst = 0;
send({ kind: 'clock', playing: true, rate: 1, t: t0 - lead, at: 0 });
const start = performance.now();
for (let i = 0; i < n; i++) {
  g.currentTime = (i * B) / SR;
  if (i % 6 === 0) send({ kind: 'clock', playing: true, rate: 1, t: t0 - lead + g.currentTime, at: g.currentTime });
  const q = performance.now();
  v.process([], [[L.subarray(i * B, i * B + B), R.subarray(i * B, i * B + B)]]);
  worst = Math.max(worst, i > 200 ? performance.now() - q : 0);
  agc = v.agc;
}
const took = performance.now() - start,
  skip = Math.floor(lead * SR),
  m = L.length - skip,
  pcm = new Int16Array(m * 2);
let peak = 0,
  p = 0,
  bad = 0;
for (let i = 0; i < m; i++)
  for (const [c, S] of [
    [0, L],
    [1, R],
  ] as const) {
    const s = S[i + skip];
    if (!Number.isFinite(s)) bad++;
    peak = Math.max(peak, Math.abs(s));
    p += s * s;
    pcm[i * 2 + c] = Math.max(-1, Math.min(1, s * 0.7)) * 32767;
  }
const h = Buffer.alloc(44);
h.write('RIFF', 0);
h.writeUInt32LE(36 + pcm.byteLength, 4);
h.write('WAVEfmt ', 8);
h.writeUInt32LE(16, 16);
h.writeUInt16LE(1, 20);
h.writeUInt16LE(2, 22);
h.writeUInt32LE(SR, 24);
h.writeUInt32LE(SR * 4, 28);
h.writeUInt16LE(4, 32);
h.writeUInt16LE(16, 34);
h.write('data', 36);
h.writeUInt32LE(pcm.byteLength, 40);
writeFileSync(out, Buffer.concat([h, Buffer.from(pcm.buffer)]));
console.log(
  `${view} t ${t0}: ${(took / 10 / (len + lead)).toFixed(1)} % of one core, slowest block ${worst.toFixed(1)} ms (2.7 available), peak ${peak.toFixed(2)}, rms ${Math.sqrt(p / m / 2).toFixed(3)}, fader ${agc.toFixed(2)}, bad samples ${bad}`,
);
