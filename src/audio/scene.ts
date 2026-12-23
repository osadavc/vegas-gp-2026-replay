/** Everything that is not a car: grandstands, wheel guns, fireworks and team radio, each at its place and at its moment in the race. */
import type { Telemetry } from '../data/telemetry';
import { buildStops } from '../engine/crowd/pit/schedule';
import type { RaceMeta } from '../types';
import { useSound } from './settings';

export interface Listener { x: number; y: number; z: number; /** sitting in a car */ aboard: boolean }
interface Stand { a: number[]; b: number[]; size: number }
interface Voice { stand: number; pan: PannerNode; talk: GainNode; cheer: GainNode; tone: BiquadFilterNode; nodes: AudioBufferSourceNode[] }
interface Shot { t: number; x: number; y: number; z: number; sound: string; gain: number; pitch: number }
interface Mood { t: number; k: number; x: number; z: number; everywhere: boolean; hold: number }
export interface RadioClip { t: number; driver: number; url: string }
const base = `${import.meta.env.BASE_URL}audio/`, SOUND = 343, clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

export class SoundScene {
  readonly crowd: GainNode; readonly fx: GainNode;
  private buffers = new Map<string, AudioBuffer>(); private stands: Stand[] = []; private voices: Voice[] = []; private shots: Shot[] = []; private next = 0; private moods: Mood[] = []; private busy = new Set<AudioBufferSourceNode>();
  private radio: RadioClip[] = []; private clip: { el: HTMLAudioElement; m: RadioClip } | null = null; private since = 1;
  /** 0..1, how far the engines step back for a radio message. */
  duck = 0;

  constructor(private ctx: AudioContext, out: AudioNode, private race: RaceMeta, private telemetry: Telemetry) {
    this.crowd = new GainNode(ctx, { gain: 0 }); this.fx = new GainNode(ctx, { gain: 1 }); this.crowd.connect(out); this.fx.connect(out);
  }

  async load(bangs: { t: number; x: number; y: number; z: number; power: number }[]) {
    const names = ['cheer', 'talk', 'roar', 'gun1', 'gun2', 'gun3', 'boom1', 'boom2', 'boom3'];
    const [zones, radio] = await Promise.all([fetch(`${import.meta.env.BASE_URL}data/crowd_zones.json`).then((r) => r.json()), fetch(`${base}radio.json`).then((r) => r.json()), ...names.map(async (n) => { this.buffers.set(n, await this.ctx.decodeAudioData(await (await fetch(`${base}${n}.m4a`)).arrayBuffer())); })]);
    this.radio = radio; this.buffers.set('drop', this.thud());
    for (const z of zones.zones) {
      if (z.rows?.length > 20) { const r = z.rows, m = r[Math.floor(r.length / 2)], a = r[0], b = r[r.length - 1]; this.stands.push({ a: [a.a[0], m.a[1], a.a[2]], b: [b.b[0], m.a[1], b.b[2]], size: clamp(Math.sqrt(r.length / 160), 0.6, 1.8) }); }
      else if (z.kind === 'standing' || z.kind === 'terrace') { const p: number[][] = z.points ?? z.polygon ?? []; if (p.length > 2) { const c = [0, 1, 2].map((k) => p.reduce((s, q) => s + (q[k] ?? 0), 0) / p.length); this.stands.push({ a: c, b: c, size: z.kind === 'terrace' ? 0.5 : 0.8 }); } }
    }
    this.plan(bangs);
  }

  /** A car coming down off its jacks: tyres and suspension, no ring. */
  private thud() {
    const sr = this.ctx.sampleRate, b = this.ctx.createBuffer(1, sr * 0.3, sr), d = b.getChannelData(0); let lp = 0;
    for (let i = 0; i < d.length; i++) { const t = i / sr; lp += (Math.random() * 2 - 1 - lp) * 0.09; d[i] = Math.sin(2 * Math.PI * (62 * t + 1.1 * (1 - Math.exp(-t * 22)))) * Math.exp(-t * 19) * 0.7 + lp * Math.exp(-t * 34) * 1.6; }
    return b;
  }

  private plan(bangs: { t: number; x: number; y: number; z: number; power: number }[]) {
    const S = this.shots, { race, telemetry } = this, pose = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 };
    // Wheel guns: same moments as the crew on the picture. Every stop has four guns, never quite together.
    for (const s of buildStops(race, telemetry)) {
      s.corners.forEach((c, i) => {
        const f = i < 2 ? 1.7 : -1.7, l = i % 2 ? -0.9 : 0.9, sin = Math.sin(s.frame.yaw), cos = Math.cos(s.frame.yaw), x = s.frame.x + sin * f + cos * l, z = s.frame.z + cos * f - sin * l, y = s.frame.y + 0.4, one = 1 + ((s.index * 3 + i) % 3);
        S.push({ t: c.off - 0.3, x, y, z, sound: `gun${one}`, gain: 0.9, pitch: 1.34 + 0.05 * i }, { t: c.on + 0.02, x, y, z, sound: `gun${1 + (one % 3)}`, gain: 1, pitch: 1.24 + 0.05 * i });
      });
      S.push({ t: s.down[1], x: s.frame.x, y: s.frame.y, z: s.frame.z, sound: 'drop', gain: 0.9, pitch: 1 });
    }
    bangs.forEach((b, i) => S.push({ t: b.t, x: b.x, y: b.y, z: b.z, sound: `boom${1 + (i % 3)}`, gain: 9 * b.power, pitch: 0.9 + 0.22 * ((i * 7) % 5) / 4 }));
    S.sort((a, b) => a.t - b.t);
    for (const e of race.events) {
      const k = { start: 1, finish: 1.25, lead: 0.75, overtake: 0.34, incident: 0.7, retirement: 0.3, safetyCar: 0.25 }[e.kind as string]; if (!k) continue;
      const i = race.drivers.findIndex((d) => d.number === e.drivers?.[0]); if (i >= 0) telemetry.pose(i, e.t, pose); const big = e.kind === 'start' || e.kind === 'finish';
      this.moods.push({ t: e.t - (e.kind === 'start' ? 4 : 0), k, x: pose.x, z: pose.z, everywhere: big, hold: e.kind === 'finish' ? 45 : big ? 14 : 3.5 });
    }
  }

  /** How loud this stand cheers at race time t. People need a moment to react. */
  private excitement(s: Stand, t: number) {
    let v = 0.07; const x = (s.a[0] + s.b[0]) / 2, z = (s.a[2] + s.b[2]) / 2;
    for (const m of this.moods) { const u = t - m.t - 0.35; if (u < 0 || u > m.hold + 26) continue; const near = m.everywhere ? 1 : Math.max(0.16, Math.exp(-Math.hypot(m.x - x, m.z - z) / 260)); v += m.k * near * (1 - Math.exp(-u / 0.7)) * (u > m.hold ? Math.exp(-(u - m.hold) / 6) : 1); }
    return Math.min(1.3, v);
  }

  private open(stand: number): Voice {
    const { ctx } = this, pan = new PannerNode(ctx, { panningModel: 'HRTF', distanceModel: 'linear', rolloffFactor: 0 }), tone = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 6000, Q: 0.3 }), talk = new GainNode(ctx, { gain: 0 }), cheer = new GainNode(ctx, { gain: 0 }), nodes: AudioBufferSourceNode[] = [];
    talk.connect(tone); cheer.connect(tone); tone.connect(pan).connect(this.crowd);
    for (const [n, g, len] of [['talk', talk, 20], ['cheer', cheer, 10]] as const) { const src = new AudioBufferSourceNode(ctx, { buffer: this.buffers.get(n)!, loop: true, loopStart: 0.25, loopEnd: 0.25 + len, playbackRate: 0.96 + ((stand * 7) % 5) * 0.02 }); src.connect(g); src.start(0, 0.25 + ((stand * 3.7) % (len - 1))); nodes.push(src); }
    return { stand, pan, talk, cheer, tone, nodes };
  }

  frame(t: number, dt: number, rate: number, playing: boolean, jumped: boolean, ear: Listener) {
    const { ctx } = this, now = ctx.currentTime, set = useSound.getState(); if (!this.stands.length) return;
    // --- Grandstands, ten times a second
    this.since += dt;
    if (this.since > 0.1 || jumped) {
      this.since = 0; const at = this.stands.map((s, i) => { const dx = s.b[0] - s.a[0], dz = s.b[2] - s.a[2], q = dx * dx + dz * dz, u = q ? clamp(((ear.x - s.a[0]) * dx + (ear.z - s.a[2]) * dz) / q, 0.06, 0.94) : 0, x = s.a[0] + dx * u, y = s.a[1], z = s.a[2] + dz * u; return { i, x, y, z, d: Math.hypot(x - ear.x, y - ear.y, z - ear.z) }; }).sort((a, b) => a.d - b.d).slice(0, 4).filter((q) => q.d < 420);
      for (const v of [...this.voices]) if (!at.some((q) => q.i === v.stand)) { v.talk.gain.setTargetAtTime(0, now, 0.15); v.cheer.gain.setTargetAtTime(0, now, 0.15); v.nodes.forEach((n) => n.stop(now + 1)); v.nodes[0].onended = () => v.pan.disconnect(); this.voices.splice(this.voices.indexOf(v), 1); }
      for (const q of at) {
        let v = this.voices.find((w) => w.stand === q.i); const fresh = !v; if (!v) this.voices.push((v = this.open(q.i)));
        const s = this.stands[q.i], near = (s.size * 24) / (q.d + 24), e = this.excitement(s, t), k = fresh ? 0.02 : 0.08; v.pan.positionX.setTargetAtTime(q.x, now, k); v.pan.positionY.setTargetAtTime(q.y, now, k); v.pan.positionZ.setTargetAtTime(q.z, now, k);
        v.tone.frequency.setTargetAtTime(clamp(9000 * (70 / (q.d + 70)), 900, 9000), now, 0.1); v.talk.gain.setTargetAtTime(near * 0.6, now, 0.25); v.cheer.gain.setTargetAtTime(near * e * 1.5, now, 0.3);
      }
      this.crowd.gain.setTargetAtTime(set.crowd ? (ear.aboard ? 0.03 : 0.2) : 0, now, 0.12);
    }
    // --- Moments: fixed to the race clock, heard when the sound has covered the distance
    if (jumped || !playing) { let lo = 0, hi = this.shots.length; while (lo < hi) { const m = (lo + hi) >> 1; if (this.shots[m].t <= t) lo = m + 1; else hi = m; } this.next = lo; if (jumped) { for (const b of this.busy) b.stop(); this.busy.clear(); } }
    if (playing && rate <= 2) while (this.next < this.shots.length && this.shots[this.next].t < t + 0.1 * rate) this.fire(this.shots[this.next++], now, Math.max(0, (this.shots[this.next - 1].t - t) / rate), ear);
    else if (playing) while (this.next < this.shots.length && this.shots[this.next].t < t) this.next++;
    this.talkback(t, rate, playing, jumped, set.on && set.radio, set.volume);
    const want = this.clip && !this.clip.el.paused ? 1 : 0; this.duck += (want - this.duck) * Math.min(1, dt * 4);
  }

  private fire(s: Shot, now: number, wait: number, ear: Listener) {
    const { ctx } = this, d = Math.hypot(s.x - ear.x, s.y - ear.y, s.z - ear.z); if (d > 1800 || (d > 140 && s.sound[0] !== 'b')) return;
    const g = (s.gain * 10) / (d + 8) * (ear.aboard ? (s.sound[0] === 'b' ? 0.35 : 0.5) : 1), src = new AudioBufferSourceNode(ctx, { buffer: this.buffers.get(s.sound)!, playbackRate: s.pitch }), gain = new GainNode(ctx, { gain: Math.min(1.2, g) }), pan = new PannerNode(ctx, { panningModel: 'HRTF', distanceModel: 'linear', rolloffFactor: 0, positionX: s.x, positionY: s.y, positionZ: s.z });
    src.connect(gain).connect(pan).connect(this.fx); src.start(now + wait + d / SOUND); this.busy.add(src); src.onended = () => { this.busy.delete(src); pan.disconnect(); };
  }

  /** The real messages, from Formula 1's own server, at the moment they went out. */
  private talkback(t: number, rate: number, playing: boolean, jumped: boolean, on: boolean, volume: number) {
    const c = this.clip;
    if (c && (jumped || !on || rate > 1 || t < c.m.t - 0.5)) { c.el.pause(); c.el.removeAttribute('src'); this.clip = null; }
    if (this.clip) { const { el } = this.clip; el.volume = Math.min(1, volume * 1.1); if (el.ended) this.clip = null; else if (!playing && !el.paused) el.pause(); else if (playing && el.paused && t >= this.clip.m.t) void el.play().catch(() => { this.clip = null; }); return; }
    if (!on || !playing || rate > 1) return; const m = this.radio.find((q) => (jumped ? t > q.t && t < q.t + 8 : t >= q.t && t < q.t + 0.4)); if (!m) return;
    const el = new Audio(m.url); el.volume = Math.min(1, volume * 1.1); el.currentTime = Math.max(0, t - m.t); this.clip = { el, m }; el.onerror = () => { if (this.clip?.el === el) this.clip = null; }; void el.play().catch(() => { if (this.clip?.el === el) this.clip = null; });
  }
  silence() { this.clip?.el.pause(); }
}
