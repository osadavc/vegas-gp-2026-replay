/** Shared data contract. Owned by the lead; see docs/CONTRACTS.md. World frame: metres, Y up. */

export type TeamId =
  | 'mclaren' | 'redbull' | 'mercedes' | 'ferrari' | 'astonmartin' | 'williams'
  | 'alpine' | 'racingbulls' | 'audi' | 'haas' | 'cadillac';

export type Compound = 'SOFT' | 'MEDIUM' | 'HARD' | 'INTERMEDIATE' | 'WET';

/* ---------- track.json ---------- */
export interface TrackData {
  name: string;
  /** Lap length in metres along the centreline. */
  length: number;
  /** Distance between samples in metres. The line is closed: the last sample connects to the first. */
  step: number;
  count: number;
  /** Sample 0 is on the timing (finish) line; the start line is about 94 m further on. */
  x: number[]; y: number[]; z: number[];
  /** Unit vector pointing LEFT of travel, horizontal. */
  leftX: number[]; leftZ: number[];
  /** Asphalt half-widths from the centreline to the track edge (white line). */
  widthLeft: number[]; widthRight: number[];
  /** Distance from the centreline to the wall on each side (>= width). */
  wallLeft: number[]; wallRight: number[];
  sectors: [number, number];
  corners: { number: number; letter?: string; name?: string; s: number; x: number; z: number; direction: 'L' | 'R' }[];
  /** Places where the 2026 active aero may open. */
  straightModeZones: { from: number; to: number }[];
  /** Distances of painted lines and timing points along the lap. */
  lines?: { timing: number; start: number; sc1: number; sc2: number; speedTrap: number; straightModeLowGrip: number[] };
  /** 2026 overtake-mode detection and activation points, when known. */
  overtakeMode?: { detection: number; activation: number }[];
  grid: { position: number; x: number; y: number; z: number; yaw: number; s: number; d: number }[];
  pit: {
    entryS: number; exitS: number; speedLimitKph: number;
    x: number[]; y: number[]; z: number[];
    /** Distance along the pit path of the speed-limit lines. */
    limitStart: number; limitEnd: number;
    boxes: { team: TeamId; x: number; y: number; z: number; yaw: number; pathS: number }[];
  };
  kerbs: { from: number; to: number; side: 'L' | 'R'; width: number; kind: 'flat' | 'sausage' | 'serrated' }[];
}

/* ---------- race.json ---------- */
export interface DriverMeta {
  number: number;
  /** Three letters, e.g. VER. */
  code: string;
  firstName: string; lastName: string;
  country: string;
  team: TeamId; teamName: string;
  /** Team colour chosen to read well on both light and dark UI. */
  color: string;
  gridPosition: number | null;
  /** Official classified position, null if not classified. */
  finishPosition: number | null;
  status: string;
  gapToWinner: string;
  points: number;
  penalties: { t: number; lap: number; text: string; seconds?: number }[];
  bestLap: { lap: number; time: number } | null;
}
export interface LapRow {
  driver: number; lap: number; tStart: number; tEnd: number | null;
  time: number | null; s1: number | null; s2: number | null; s3: number | null;
  speedTrap: number | null; position: number; compound: Compound | null; tyreAge: number | null;
  pitIn: boolean; pitOut: boolean;
}
export interface StintRow { driver: number; stint: number; compound: Compound; lapStart: number; lapEnd: number; ageAtStart: number; tStart: number; tEnd: number }
export interface PitRow { driver: number; lap: number; tIn: number; tOut: number; laneSeconds: number; stopSeconds: number | null; from: Compound | null; to: Compound | null }
export type EventKind = 'start' | 'overtake' | 'lead' | 'pit' | 'safetyCar' | 'yellow' | 'penalty' | 'incident' | 'retirement' | 'fastestLap' | 'radio' | 'finish';
export interface RaceEvent {
  id: string; t: number; tEnd?: number; lap: number; kind: EventKind;
  /** Plain-language title a newcomer understands, e.g. "Russell takes the lead". */
  title: string; detail?: string; drivers: number[]; s?: number;
  /** 1 = race-defining, 2 = notable, 3 = minor. */
  importance: 1 | 2 | 3;
}
export type TrackStatus = 'green' | 'yellow' | 'safetyCar' | 'vsc' | 'red' | 'chequered';
export interface WeatherRow { t: number; air: number; track: number; humidity: number; pressure: number; wind: number; windDir: number; rain: boolean }

export type ChannelName =
  | 'x' | 'y' | 'z' | 'yaw'      // world pose; forward = (sin yaw, 0, cos yaw)
  | 'dist'                       // race distance in metres from the start line, monotonic
  | 'd'                          // lateral offset, + = left
  | 'speed' | 'rpm' | 'gear' | 'throttle' | 'brake'   // km/h, rpm, 0-8, 0-100, 0-100
  | 'position' | 'gap' | 'interval'                   // seconds; NaN when unknown
  | 'flags';                     // see FLAG_*
export const FLAG_PIT = 1, FLAG_STOPPED = 2, FLAG_VISIBLE = 4, FLAG_STRAIGHT_MODE = 8, FLAG_OFF_TRACK = 16;
export interface ChannelSpec {
  name: ChannelName; type: 'f32' | 'u16' | 'i16' | 'u8'; hz: number;
  /** Real value = stored * scale. */
  scale: number;
  /** Byte offset of driver 0; driver i starts at offset + i * stride. */
  offset: number; stride: number; count: number;
}
export interface TrackEffect {
  t: number; tEnd: number; driver: number;
  /** sparks: from the floor. smoke: tyres in a spin or slide. lockup: smoke from the named front wheels. dust: pale haze behind a car off the usual line. */
  kind: 'sparks' | 'smoke' | 'lockup' | 'dust';
  /** 0..1 */
  strength: number;
  wheels?: ('FL' | 'FR' | 'RL' | 'RR')[];
  /** seen: in the race video. estimated: likely from speed and braking. */
  basis: 'seen' | 'estimated'; source?: string;
}

export interface BroadcastItem {
  id: string;
  /** Race seconds: show from t to tEnd. */
  t: number; tEnd: number;
  kind: 'raceControl' | 'newLeader' | 'fastestLap' | 'penalty' | 'pitStop' | 'lapsToGo' | 'finalLap' | 'battle' | 'flag';
  title: string; detail?: string; drivers: number[];
  /** battle: the place they fight for. Live gaps come from the telemetry, not from this list. */
  place?: number;
  basis: 'official' | 'computed';
}

export interface RaceMeta {
  sessionKey: number; name: string; circuit: string; dateLocal: string;
  t0Iso: string; tStart: number; tEnd: number; laps: number;
  drivers: DriverMeta[];
  channels: ChannelSpec[];
  lapRows: LapRow[]; stints: StintRow[]; pits: PitRow[]; events: RaceEvent[];
  trackStatus: { t: number; status: TrackStatus }[];
  /** Time the leader starts each lap; index 0 = lap 1. */
  leaderLapStart: number[];
  weather: WeatherRow[];
  raceControl: { t: number; lap: number | null; category: string; flag: string | null; message: string; driver: number | null }[];
  /** Estimated safety car pose while it is out (not in the feed). */
  safetyCar?: { hz: number; tStart: number; x: number[]; y: number[]; z: number[]; yaw: number[] }[];
  notes: string[];
  /** Smoke, sparks and dust, sorted by time. The place is the car's own position at that time. */
  effects?: TrackEffect[];
  /** What the television graphics announce, sorted by time. */
  broadcast?: BroadcastItem[];
}

/* ---------- models ---------- */
export interface CarManifest {
  team: TeamId; name: string;
  lods: { file: string; maxDistance: number }[];
  wheelbase: number; length: number; width: number; height: number;
  tyreRadiusFront: number; tyreRadiusRear: number;
  drivers: Record<string, { livery: string; liverySmall: string; helmet?: string; tcam: 'black' | 'yellow'; numberColor?: string; /** Race suit and glove colours as hex; without them the model's own colours stay. */ suit?: string; glove?: string }>;
  colors: { primary: string; secondary: string; accent: string };
  sources: string[]; approximations: string[];
}
export interface EnvManifest {
  name: string;
  chunks: { file: string; priority: 0 | 1 | 2; viewDistance?: number; castShadow?: boolean; receiveShadow?: boolean }[];
}

/* ---------- app ---------- */
export type CameraMode = 'tv' | 'chase' | 'cockpit' | 'visor' | 'tcam' | 'nose' | 'rear' | 'heli' | 'orbit' | 'map';
