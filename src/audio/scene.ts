/** Everything that is not a car: grandstands, wheel guns, fireworks and team radio, each at its place and at its moment in the race. */
import type { Telemetry } from '../data/telemetry';
import { buildStops } from '../engine/crowd/pit/schedule';
import type { RaceMeta } from '../types';
import { useSound } from './settings';

export interface Listener {
  x: number;
  y: number;
  z: number;
  /** sitting in a car */ aboard: boolean;
  visor: boolean;
}
interface Stand {
  a: number[];
  b: number[];
  size: number;
}
interface Voice {
  stand: number;
  pan: PannerNode;
  talk: GainNode;
  cheer: GainNode;
  tone: BiquadFilterNode;
  nodes: AudioBufferSourceNode[];
}
interface Shot {
  t: number;
  x: number;
  y: number;
  z: number;
  sound: string;
  gain: number;
  pitch: number;
  /** End of the tool action, in race seconds. */
  end?: number;
}
interface Mood {
  t: number;
  k: number;
  x: number;
  z: number;
  everywhere: boolean;
  hold: number;
}
export interface RadioClip {
  t: number;
  driver: number;
  url: string;
}
const base = `${import.meta.env.BASE_URL}audio/`,
  SOUND = 343,
  clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

export class SoundScene {
  readonly crowd: GainNode;
  readonly fx: GainNode;
  private buffers = new Map<string, AudioBuffer>();
  private stands: Stand[] = [];
  private voices: Voice[] = [];
  private shots: Shot[] = [];
  private next = 0;
  private moods: Mood[] = [];
  private busy = new Set<AudioBufferSourceNode>();
  private active = false;
  private roarAt?: number;
  private radio: RadioClip[] = [];
  private clip: { el: HTMLAudioElement; m: RadioClip } | null = null;
  private since = 1;
  /** 0..1, how far the engines step back for a radio message. */
  duck = 0;

  constructor(
    private ctx: AudioContext,
    out: AudioNode,
    private race: RaceMeta,
    private telemetry: Telemetry,
  ) {
    this.crowd = new GainNode(ctx, { gain: 0 });
    this.fx = new GainNode(ctx, { gain: 1 });
    this.crowd.connect(out);
    this.fx.connect(out);
  }

  async load(bangs: { t: number; x: number; y: number; z: number; power: number }[]) {
    const aac = ['cheer', 'talk', 'roar', 'reaction', 'contact', 'barrier', 'gun1', 'gun2', 'gun3', 'boom1', 'boom2', 'boom3'];
    const pcm = ['latch', 'wheel', 'hub', 'release', 'drop', 'shell1', 'shell2'];
    const [zones, radio] = await Promise.all([
      fetch(`${import.meta.env.BASE_URL}data/crowd_zones.json`).then((r) => r.json()),
      fetch(`${base}radio.json`).then((r) => r.json()),
      ...[...aac, ...pcm].map(async (n) => {
        // A missing effect or unsupported AAC decoder should not silence the race.
        try {
          const file = await fetch(`${base}${n}.${pcm.includes(n) ? 'wav' : 'm4a'}`);
          if (!file.ok) throw new Error(file.statusText);
          this.buffers.set(n, await this.ctx.decodeAudioData(await file.arrayBuffer()));
        } catch (error) {
          console.warn(`Skipping unavailable sound ${n}`, error);
        }
      }),
    ]);
    this.radio = radio;
    for (const z of zones.zones) {
      if (z.rows?.length > 20) {
        const r = z.rows,
          m = r[Math.floor(r.length / 2)],
          a = r[0],
          b = r[r.length - 1];
        this.stands.push({ a: [a.a[0], m.a[1], a.a[2]], b: [b.b[0], m.a[1], b.b[2]], size: clamp(Math.sqrt(r.length / 160), 0.6, 1.8) });
      } else if (z.kind === 'standing' || z.kind === 'terrace') {
        const p: number[][] = z.points ?? z.polygon ?? [];
        if (p.length > 2) {
          const c = [0, 1, 2].map((k) => p.reduce((s, q) => s + (q[k] ?? 0), 0) / p.length);
          this.stands.push({ a: c, b: c, size: z.kind === 'terrace' ? 0.5 : 0.8 });
        }
      }
    }
    this.plan(bangs);
  }

  private plan(bangs: { t: number; x: number; y: number; z: number; power: number }[]) {
    const S = this.shots,
      { race, telemetry } = this,
      pose = { x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 };
    // Wheel guns: same moments as the crew on the picture. Every stop has four guns, never quite together.
    for (const s of buildStops(race, telemetry)) {
      const sin = Math.sin(s.frame.yaw), cos = Math.cos(s.frame.yaw);
      const at = (f: number, l: number, h: number) => ({
        x: s.frame.x + sin * f + cos * l,
        y: s.frame.y + h,
        z: s.frame.z + cos * f - sin * l,
      });
      S.push(
        { t: s.up[0] - 0.055, ...at(2.4, 0, 0.15), sound: 'latch', gain: 0.34, pitch: 1.08 },
        { t: s.up[0] + 0.014, ...at(-2.1, 0, 0.18), sound: 'latch', gain: 0.25, pitch: 0.92 },
        { t: s.down[0], ...at(2.4, 0, 0.22), sound: 'release', gain: 0.29, pitch: 1.29 },
        { t: s.down[1] - 0.041, ...at(-1.7, 0, 0.15), sound: 'drop', gain: 0.54, pitch: 0.88 },
        { t: s.down[1] - 0.013, ...at(1.7, 0, 0.15), sound: 'drop', gain: 0.43, pitch: 1.06 },
      );
      s.corners.forEach((c, i) => {
        const f = i < 2 ? 1.7 : -1.7, side = i % 2 ? -1 : 1;
        const hub = at(f, side * 0.9, 0.36);
        const one = 1 + ((s.index + i) % 3), variation = ((s.index * 7 + i * 3) % 11) / 10;
        S.push(
          { t: Math.max(s.work, c.off - 0.32), end: c.off, ...hub, sound: `gun${one}`, gain: 0.43, pitch: 1.50 + 0.19 * variation },
          { t: c.off + 0.1, ...at(f, side * 1.65, 0.3), sound: 'wheel', gain: 0.35, pitch: 0.86 + variation * 0.22 },
          { t: c.on - 0.03, ...hub, sound: 'hub', gain: 0.27, pitch: 1.05 + variation * 0.24 },
          { t: c.on + 0.02, end: c.done, ...hub, sound: `gun${1 + (one % 3)}`, gain: 0.50, pitch: 1.31 + 0.17 * variation },
        );
      });
    }
    // Follow the contacts in data/scripts/race/incidents.py. Race control
    // and the ticker sometimes report an incident after the visible impact.
    for (const [t, driver, sound, gain, pitch] of [
      [1793.6, 11, 'contact', 0.85, 1.18],
      [1797.1, 11, 'barrier', 0.57, 1.18],
      [4037.7, 44, 'contact', 0.74, 1.46],
      [4997.0, 63, 'barrier', 1.02, 1.04],
    ] as const) {
      const index = telemetry.index(driver);
      if (index < 0) continue;
      telemetry.pose(index, t, pose);
      S.push({ t, x: pose.x, y: pose.y + 0.45, z: pose.z, sound, gain, pitch });
    }
    bangs.forEach((b, i) => {
      const pitch = clamp(1.16 - b.power * 0.2 + ((i * 7) % 5) * 0.022, 0.8, 1.22);
      // Every shell gets its own short report. Only large ones carry a long rolling tail.
      S.push({ ...b, sound: `shell${1 + (i % 2)}`, gain: 11 * b.power, pitch });
      if (b.power > 0.8) S.push({ ...b, t: b.t + 0.055, sound: `boom${1 + (i % 3)}`, gain: 5.8 * b.power, pitch });
    });
    for (const e of race.events) {
      const k = { start: 1, finish: 1.25, lead: 0.75, overtake: 0.34, incident: 0.7, retirement: 0.3, safetyCar: 0.25 }[e.kind as string];
      if (!k) continue;
      const i = race.drivers.findIndex((d) => d.number === e.drivers?.[0]);
      if (i >= 0) telemetry.pose(i, e.t, pose);
      const big = e.kind === 'start' || e.kind === 'finish';
      if (i >= 0 && (e.kind === 'lead' || e.kind === 'incident')) {
        // Place the reaction in the nearest actual grandstand, behind the fence.
        let nearest = 250, stand: number[] | undefined;
        for (const s of this.stands) {
          for (const p of [s.a, s.b]) {
            const d = Math.hypot(p[0] - pose.x, p[2] - pose.z);
            if (d < nearest) { nearest = d; stand = p; }
          }
        }
        if (stand) S.push({ t: e.t + 0.36, x: stand[0], y: stand[1], z: stand[2],
          sound: 'reaction', gain: 1.8 * k, pitch: 0.94 + (i % 5) * 0.03 });
      }
      this.moods.push({
        t: e.t - (e.kind === 'start' ? 4 : 0),
        k,
        x: pose.x,
        z: pose.z,
        everywhere: big,
        hold: e.kind === 'finish' ? 45 : big ? 14 : 3.5,
      });
    }
    S.sort((a, b) => a.t - b.t);
  }

  /** How loud this stand cheers at race time t. People need a moment to react. */
  private excitement(s: Stand, t: number) {
    let v = 0.07;
    const x = (s.a[0] + s.b[0]) / 2,
      z = (s.a[2] + s.b[2]) / 2;
    for (const m of this.moods) {
      const u = t - m.t - 0.35;
      if (u < 0 || u > m.hold + 26) continue;
      const near = m.everywhere ? 1 : Math.max(0.16, Math.exp(-Math.hypot(m.x - x, m.z - z) / 260));
      v += m.k * near * (1 - Math.exp(-u / 0.7)) * (u > m.hold ? Math.exp(-(u - m.hold) / 6) : 1);
    }
    return Math.min(1.3, v);
  }

  private open(stand: number): Voice {
    const { ctx } = this,
      pan = new PannerNode(ctx, { panningModel: 'HRTF', distanceModel: 'linear', rolloffFactor: 0 }),
      tone = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 6000, Q: 0.3 }),
      talk = new GainNode(ctx, { gain: 0 }),
      cheer = new GainNode(ctx, { gain: 0 }),
      nodes: AudioBufferSourceNode[] = [];
    talk.connect(tone);
    cheer.connect(tone);
    tone.connect(pan).connect(this.crowd);
    for (const [n, g, len] of [
      ['talk', talk, 20],
      ['cheer', cheer, 10],
    ] as const) {
      const src = new AudioBufferSourceNode(ctx, {
        buffer: this.buffers.get(n)!,
        loop: true,
        loopStart: 0.25,
        loopEnd: 0.25 + len,
        playbackRate: 0.96 + ((stand * 7) % 5) * 0.02,
      });
      src.connect(g);
      src.start(0, 0.25 + ((stand * 3.7) % (len - 1)));
      nodes.push(src);
    }
    return { stand, pan, talk, cheer, tone, nodes };
  }

  frame(t: number, dt: number, rate: number, playing: boolean, jumped: boolean, ear: Listener) {
    const { ctx } = this,
      now = ctx.currentTime,
      set = useSound.getState();
    const live = playing && rate <= 4;
    if (jumped || live !== this.active) {
      this.since = 1;
      this.active = live;
      this.fx.gain.setTargetAtTime(live ? 1 : 0, now, 0.009);
      if (!live) this.crowd.gain.setTargetAtTime(0, now, 0.015);
      for (const b of this.busy) b.stop(now + (live ? 0 : 0.045));
      this.busy.clear();
      this.roarAt = undefined;
      // Lower bound, including a shot that lands exactly on the seek time.
      let lo = 0,
        hi = this.shots.length;
      while (lo < hi) {
        const m = (lo + hi) >> 1;
        if (this.shots[m].t < t) lo = m + 1;
        else hi = m;
      }
      this.next = lo;
    }
    // A stereo pair catches the whole crowd at the start and flag. Keep
    // this behind the local stands and resume at the right point after a seek.
    const roar = this.buffers.get('roar');
    if (live && rate === 1 && roar) {
      for (const event of this.moods) {
        if (!event.everywhere || this.roarAt === event.t) continue;
        const age = t - event.t - 0.35;
        if (age < 0 || age >= roar.duration) continue;
        const source = new AudioBufferSourceNode(ctx, { buffer: roar });
        const room = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 3200, Q: 0.45 });
        const swell = new GainNode(ctx, { gain: 0 });
        swell.gain.setTargetAtTime((ear.aboard ? 0.38 : 0.78) * event.k, now, 0.24);
        source.connect(room).connect(swell).connect(this.crowd);
        source.start(now, age);
        this.roarAt = event.t;
        this.busy.add(source);
        source.onended = () => {
          this.busy.delete(source);
          swell.disconnect();
        };
      }
    }
    // --- Grandstands, ten times a second
    this.since += dt;
    if (live && this.since > 0.1 && this.buffers.has('cheer') && this.buffers.has('talk')) {
      this.since = 0;
      const at = this.stands
        .map((s, i) => {
          const dx = s.b[0] - s.a[0],
            dz = s.b[2] - s.a[2],
            q = dx * dx + dz * dz,
            u = q ? clamp(((ear.x - s.a[0]) * dx + (ear.z - s.a[2]) * dz) / q, 0.06, 0.94) : 0,
            x = s.a[0] + dx * u,
            y = s.a[1],
            z = s.a[2] + dz * u;
          return { i, x, y, z, d: Math.hypot(x - ear.x, y - ear.y, z - ear.z) };
        })
        .sort((a, b) => a.d - b.d)
        .slice(0, 4)
        .filter((q) => q.d < 420);
      for (const v of [...this.voices])
        if (!at.some((q) => q.i === v.stand)) {
          v.talk.gain.setTargetAtTime(0, now, 0.15);
          v.cheer.gain.setTargetAtTime(0, now, 0.15);
          v.nodes.forEach((n) => n.stop(now + 1));
          v.nodes[0].onended = () => v.pan.disconnect();
          this.voices.splice(this.voices.indexOf(v), 1);
        }
      for (const q of at) {
        let v = this.voices.find((w) => w.stand === q.i);
        const fresh = !v;
        if (!v) this.voices.push((v = this.open(q.i)));
        const s = this.stands[q.i],
          near = (s.size * 24) / (q.d + 24),
          e = this.excitement(s, t - q.d / SOUND),
          k = fresh ? 0.02 : 0.08;
        v.pan.positionX.setTargetAtTime(q.x, now, k);
        v.pan.positionY.setTargetAtTime(q.y, now, k);
        v.pan.positionZ.setTargetAtTime(q.z, now, k);
        v.tone.frequency.setTargetAtTime(clamp(9000 * (70 / (q.d + 70)), 900, 9000), now, 0.1);
        v.talk.gain.setTargetAtTime(near * 0.32, now, 0.25);
        v.cheer.gain.setTargetAtTime(near * e * 1.12, now, 0.3);
      }
    }
    if (live) this.crowd.gain.setTargetAtTime(set.crowd ? (ear.visor ? 0.018 : ear.aboard ? 0.043 : 0.24) : 0, now, 0.12);
    // --- Moments: fixed to the race clock, heard when the sound has covered the distance
    if (live) {
      while (this.next < this.shots.length && this.shots[this.next].t < t + 0.09 * rate) {
        const shot = this.shots[this.next++];
        if (rate <= 2) this.fire(shot, now, (shot.t - t) / rate, rate, ear);
      }
    }
    this.talkback(t, rate, playing, jumped, set.on && set.radio && set.volume > 0, set.volume);
    const want = this.clip && !this.clip.el.paused && this.clip.el.readyState >= 3 ? 1 : 0;
    this.duck += (want - this.duck) * Math.min(1, dt * 4);
  }

  private fire(s: Shot, now: number, wait: number, rate: number, ear: Listener) {
    const { ctx } = this,
      d = Math.hypot(s.x - ear.x, s.y - ear.y, s.z - ear.z);
    const boom = s.sound.startsWith('boom') || s.sound.startsWith('shell'),
      reaction = s.sound === 'reaction',
      hit = s.sound === 'contact' || s.sound === 'barrier';
    const buffer = this.buffers.get(s.sound);
    if (!buffer || d > (boom ? 1800 : reaction ? 420 : hit ? 250 : 140)) return;
    const start = now + Math.max(0, wait + d / SOUND),
      g = (hit ? 19 / (d + 20) : reaction ? 75 / (d + 65) : 10 / (d + 8)) * s.gain *
        (ear.aboard && !reaction ? (boom ? 0.33 : hit ? 0.8 : 0.48) : 1),
      src = new AudioBufferSourceNode(ctx, { buffer, playbackRate: s.pitch }),
      gain = new GainNode(ctx, { gain: Math.min(1.2, g) }),
      tone = new BiquadFilterNode(ctx, {
        type: 'lowpass', Q: 0.52,
        frequency: Math.min(ear.visor ? 2600 : 15500, 14500 / (1 + d / (boom ? 170 : 65))),
      }),
      pan = new PannerNode(ctx, {
        panningModel: 'HRTF',
        distanceModel: 'linear',
        rolloffFactor: 0,
        positionX: s.x,
        positionY: s.y,
        positionZ: s.z,
      });
    if (s.end !== undefined) {
      // A wheel gun stops at the crew's release, even at a different replay rate.
      const duration = Math.max(0.03, Math.min(buffer.duration / s.pitch, (s.end - s.t) / rate));
      gain.gain.setValueAtTime(Math.min(1.2, g), start + duration - 0.024);
      gain.gain.linearRampToValueAtTime(0, start + duration);
    }
    src.connect(gain).connect(tone).connect(pan).connect(reaction ? this.crowd : this.fx);
    src.start(start);
    this.busy.add(src);
    src.onended = () => {
      this.busy.delete(src);
      pan.disconnect();
    };
  }

  /** The real messages, from Formula 1's own server, at the moment they went out. */
  private talkback(t: number, rate: number, playing: boolean, jumped: boolean, on: boolean, volume: number) {
    const c = this.clip;
    if (c && (jumped || !on || rate > 1 || t < c.m.t - 0.5)) {
      c.el.pause();
      c.el.removeAttribute('src');
      this.clip = null;
    }
    if (this.clip) {
      const { el } = this.clip;
      el.volume = Math.min(1, volume * 1.1);
      if (el.ended) this.clip = null;
      else if (!playing && !el.paused) el.pause();
      else if (playing && el.paused && t >= this.clip.m.t)
        void el.play().catch(() => {
          this.clip = null;
        });
      return;
    }
    if (!on || !playing || rate > 1) return;
    const m = this.radio.find((q) => (jumped ? t > q.t && t < q.t + 8 : t >= q.t && t < q.t + 0.4));
    if (!m) return;
    const el = new Audio(m.url);
    el.volume = Math.min(1, volume * 1.1);
    el.currentTime = Math.max(0, t - m.t);
    this.clip = { el, m };
    el.onerror = () => {
      if (this.clip?.el === el) this.clip = null;
    };
    void el.play().catch(() => {
      if (this.clip?.el === el) this.clip = null;
    });
  }
  silence() {
    this.clip?.el.pause();
  }
}
