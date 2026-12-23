/** The sound of the race. The cars live on the audio thread (vegas.worklet.js); this side tells it the time and where the ears are, and adds everything that is not a car (scene.ts). */
import type * as THREE from 'three';
import { raw } from '../data/telemetry';
import { clock, useReplay } from '../store';
import type { CameraMode } from '../types';
import { raceMessage, type DriveInfo } from './race';
import { SoundScene } from './scene';
import { useSound } from './settings';
import type { EngineSpec, MotorBank } from './tables';
import workletUrl from './vegas.worklet.js?url';

export interface View {
  camera: THREE.Camera;
  as: CameraMode;
  who: number;
  cut: string;
  /** the picture is flying from one camera to the next */ flying: boolean;
  jumped: boolean;
  cars: readonly { x: number; y: number; z: number; yaw: number }[];
}
const ABOARD = /tcam|nose|rear|visor|cockpit/,
  base = `${import.meta.env.BASE_URL}audio/`;

export class RaceSound {
  private ctx: AudioContext | null = null;
  private node: AudioWorkletNode | null = null;
  private engines!: GainNode;
  private master!: GainNode;
  private limiter!: DynamicsCompressorNode;
  private scene: SoundScene | null = null;
  private told = -Infinity;
  private previousTime?: number;
  private last = { playing: false, rate: 1 };
  private starting = false;
  private off: (() => void)[] = [];
  /** For tests. */
  stats: Record<string, number> = {};

  constructor(private bangs: () => { t: number; x: number; y: number; z: number; power: number }[]) {
    const wake = () => {
        void this.start();
        if (this.ctx?.state === 'suspended' && !document.hidden) void this.ctx.resume();
      },
      hide = () => {
        if (!this.ctx) return;
        if (document.hidden) {
          this.scene?.silence();
          void this.ctx.suspend();
        } else void this.ctx.resume();
      };
    for (const e of ['click', 'keydown', 'pointerup'] as const) {
      addEventListener(e, wake);
      this.off.push(() => removeEventListener(e, wake));
    }
    document.addEventListener('visibilitychange', hide);
    this.off.push(() => document.removeEventListener('visibilitychange', hide));
    this.off.push(useSound.subscribe(() => this.level()));
  }

  private level() {
    if (this.ctx)
      this.master.gain.setTargetAtTime(useSound.getState().on ? useSound.getState().volume ** 1.6 * 1.25 : 0, this.ctx.currentTime, 0.04);
  }

  async start() {
    if (this.starting || !raw.telemetry) return;
    this.starting = true;
    try {
      const ctx = (this.ctx = new AudioContext({ latencyHint: 'balanced' })),
        { race, telemetry } = useReplay.getState();
      this.master = new GainNode(ctx, { gain: 0 });
      this.engines = new GainNode(ctx, { gain: 1 });
      this.limiter = new DynamicsCompressorNode(ctx, { threshold: -9, knee: 7, ratio: 12, attack: 0.002, release: 0.18 });
      this.engines.connect(this.master);
      this.master.connect(this.limiter).connect(ctx.destination);
      const scene = new SoundScene(ctx, this.master, race!, telemetry!),
        json = (n: string) => fetch(base + n).then((r) => r.json());
      const binary = (name: string) =>
        fetch(base + name).then((r) => {
          if (!r.ok) throw new Error(`Could not load ${name} (${r.status})`);
          return r.arrayBuffer();
        });
      const [, spec, drive, bytes, bank, motors] = await Promise.all([
        ctx.audioWorklet.addModule(workletUrl),
        json('engine.json') as Promise<EngineSpec>,
        json('drive.json') as Promise<DriveInfo>,
        binary('drive.bin'),
        json('motors.json') as Promise<MotorBank>,
        binary('motors.bin'),
        scene.load(this.bangs()),
      ]);
      if (this.ctx !== ctx) return;
      const node = new AudioWorkletNode(ctx, 'vegas-sound', { numberOfInputs: 0, outputChannelCount: [2] });
      node.port.onmessage = (e) => {
        this.stats = e.data;
      };
      const data = raceMessage(race!, raw.telemetry!, spec, drive, bytes, ctx.sampleRate, bank, motors);
      node.port.postMessage(data, [data.pcm.buffer, bytes]);
      node.connect(this.engines);
      this.node = node;
      this.scene = scene;
      this.level();
      useSound.setState({ running: true });
    } catch (e) {
      console.error('The sound did not start.', e);
      this.starting = false;
      void this.ctx?.close();
      this.ctx = null;
    }
  }

  /** Once per picture, after the camera has moved. */
  frame(dt: number, v: View) {
    const { ctx, node, scene } = this;
    if (!ctx || !node || !scene || ctx.state !== 'running') return;
    const now = ctx.currentTime,
      { t, rate, playing } = clock,
      late = (ctx.outputLatency || ctx.baseLatency || 0) * (playing ? rate : 0);
    // Audio can finish loading well into a replay. Don't fire earlier
    // one-shots, or play the previous viewpoint on the first frame after a seek.
    const jumped = v.jumped || this.previousTime === undefined || Math.abs(t - this.previousTime - clock.dt) > 0.06;
    this.previousTime = t;
    if (jumped || playing !== this.last.playing || rate !== this.last.rate || now - this.told > 0.08) {
      node.port.postMessage({ kind: 'clock', t: t + late, at: now, rate, playing, jump: jumped });
      this.told = now;
      this.last = { playing, rate };
    }
    const c = v.camera.matrixWorld.elements,
      car = v.cars[v.who],
      aboard = ABOARD.test(v.as);
    let x = c[12],
      y = c[13],
      z = c[14],
      fx = -c[8],
      fz = -c[10];
    const flat = Math.hypot(fx, fz);
    // Looking straight down there is no "ahead" on the ground: the top of the picture is.
    if (flat < 0.35) {
      fx = c[4];
      fz = c[6];
    }
    const n = Math.hypot(fx, fz) || 1;
    fx /= n;
    fz /= n;
    let key = `tv:${v.cut}:${v.who}`,
      ear: Record<string, unknown> = { car: -1, focus: v.who };
    if (aboard) {
      const muffle = v.as === 'visor';
      key = `in:${v.who}`;
      ear = { car: v.who, inside: true, mic: v.as, muffle, others: muffle ? 0.065 : 0.105 };
    } else if (v.as === 'chase' || v.as === 'orbit') {
      key = `by:${v.who}`;
      ear = { car: v.who, inside: false, focus: v.who, chase: true };
    }
    // Nobody records sound from the helicopter or the map: the ears hang above the road behind the car instead.
    else if (v.as === 'heli' || v.as === 'map') {
      key = `over:${v.who}`;
      ear = { car: v.who, inside: false };
      const h = v.as === 'map' ? 55 : 30;
      x = car.x - Math.sin(car.yaw) * h;
      z = car.z - Math.cos(car.yaw) * h;
      y = car.y + h * 0.7;
    }
    const high = Math.min(40, Math.max(0.4, y - car.y));
    node.port.postMessage({
      kind: 'ear',
      ear: {
        inside: false,
        others: 1,
        muffle: false,
        ...ear,
        id: key,
        high,
        fade: v.flying ? 0.45 : v.as === 'tv' ? 0.46 : 0.18,
        fx,
        fz,
        ...((ear.car as number) >= 0 ? { x: x - car.x, y: y - car.y, z: z - car.z } : { x, y, z }),
      },
    });
    const L = ctx.listener;
    if (L.positionX) {
      L.positionX.value = x;
      L.positionY.value = y;
      L.positionZ.value = z;
      L.forwardX.value = fx;
      L.forwardY.value = 0;
      L.forwardZ.value = fz;
    } else {
      L.setPosition(x, y, z);
      L.setOrientation(fx, 0, fz, 0, 1, 0);
    }
    scene.frame(t, dt, rate, playing, jumped, { x, y, z, aboard });
    this.engines.gain.setTargetAtTime(1 - 0.62 * scene.duck, now, 0.05);
  }

  /** For tests: the sound as a stream that can be recorded. */
  tap() {
    const d = this.ctx!.createMediaStreamDestination();
    this.limiter.connect(d);
    return d.stream;
  }
  dispose() {
    this.off.forEach((f) => f());
    this.scene?.silence();
    void this.ctx?.close();
    this.ctx = null;
    this.node = null;
    useSound.setState({ running: false });
  }
}
