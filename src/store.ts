import { create } from 'zustand';
import type { CameraMode, RaceMeta, TrackData } from './types';
import type { Telemetry } from './data/telemetry';

/** The 60 fps clock. Read it inside frame loops; React components should use `uiTime` instead. */
export const clock = { t: 0, rate: 1, playing: false, dt: 0 };

/** Keep the live instruments in step with the picture, including single frames after paused seeks. */
const frameListeners = new Set<() => void>();
export function onPicture(listener: () => void) {
  frameListeners.add(listener);
  return () => { frameListeners.delete(listener); };
}
export function pictureReady() { frameListeners.forEach((listener) => listener()); }

export interface ReplayState {
  race: RaceMeta | null;
  track: TrackData | null;
  telemetry: Telemetry | null;
  /** 0..1 over all assets needed for the first frame. */
  loadProgress: number;
  loadLabel: string;
  ready: boolean;

  /** Copy of clock.t refreshed about 10 times a second for the interface. */
  uiTime: number;
  /** While dragging, the clock follows the pointer and the panels keep their normal 10 Hz cadence. */
  scrubbing: boolean;
  playing: boolean;
  rate: number;
  focus: number;
  camera: CameraMode;
  /** Hide every panel for a clean picture. */
  uiHidden: boolean;
  labels: boolean;

  play(): void;
  pause(): void;
  toggle(): void;
  seek(t: number, preview?: boolean): void;
  setRate(rate: number): void;
  setFocus(driver: number): void;
  setCamera(camera: CameraMode): void;
  set(partial: Partial<ReplayState>): void;
}

const clampTime = (t: number, race: RaceMeta | null) => (race ? Math.min(race.tEnd, Math.max(race.tStart, t)) : t);

export const useReplay = create<ReplayState>((set, get) => ({
  race: null, track: null, telemetry: null,
  loadProgress: 0, loadLabel: 'Warming up', ready: false,
  uiTime: 0, scrubbing: false, playing: false, rate: 1, focus: 3, camera: 'tv', uiHidden: false, labels: true,

  play: () => { clock.playing = true; set({ playing: true }); },
  pause: () => { clock.playing = false; set({ playing: false, uiTime: clock.t }); },
  toggle: () => (get().playing ? get().pause() : get().play()),
  seek: (t, preview = false) => {
    clock.t = clampTime(t, get().race);
    set(preview ? { scrubbing: true } : { scrubbing: false, uiTime: clock.t });
  },
  setRate: (rate) => { clock.rate = rate; set({ rate }); },
  setFocus: (focus) => set({ focus }),
  setCamera: (camera) => set({ camera }),
  set: (partial) => set(partial),
}));

let sinceUi = 0;
/** Called once per frame by the engine with the real elapsed seconds. */
export function advanceClock(dt: number) {
  const { race } = useReplay.getState();
  clock.dt = clock.playing ? dt * clock.rate : 0;
  if (clock.playing) {
    clock.t = clampTime(clock.t + clock.dt, race);
    if (race && clock.t >= race.tEnd) useReplay.getState().pause();
  }
  sinceUi += dt;
  if (sinceUi >= 0.1) { sinceUi = 0; if (useReplay.getState().uiTime !== clock.t) useReplay.setState({ uiTime: clock.t }); }
}
