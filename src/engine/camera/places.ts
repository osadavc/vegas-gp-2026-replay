/**
 * The trackside cameras of the 2026 race broadcast (race2026_tsn_extended). Each was solved by least squares: a still belongs to a known race time, so the
 * telemetry gives the cars in it as boxes of known size and place, and one position has to explain several stills. `px` is the error left over, rms and median,
 * in a picture 1280 wide. Method, stills and lenses: research/track/benchmarks.json and research/track/tv_shots.md.
 */
export interface TvPlace {
  name: string;
  /** Lap distance abreast of the camera: where the cars pass it. */
  s: number;
  /** On the wall at the driver's left or right, `h` metres above the road; the wall itself comes from the track file. */
  side?: 'L' | 'R'; h?: number;
  /** Cameras that do not stand on a wall: x, y, z in the world. `solved` keeps the place found from the footage where ours differs: at turns 1, 3 and 9 our fence hides the road from there, and at turn 17 the walls in the model still have to move (then s 6130, h 1.5). */
  at?: readonly [number, number, number];
  solved?: readonly [number, number, number];
  /** Metres across the picture at the followed car, by its lap distance: what the operator does with the zoom. */
  zoom: readonly (readonly [s: number, metres: number])[];
  /** Widest lens this place uses, vertical degrees. */
  widest?: number;
  /** A picture held almost still, solved whole: yaw, pitch, roll, vertical field of view. */
  held?: readonly [number, number, number, number];
  /** After the pass the lens opens towards the Sphere. */
  sphere?: boolean;
  /** rms / median error in pixels, or `estimated`. */
  px: string;
  seen: string;
}

export const TV_PLACES = {
  start: { name: 'start line', s: 157.5, at: [293.39, 8.13, -27.92], held: [-48.61, 1.156, 0.698, 9.05], zoom: [[6190, 18], [26, 16], [107, 13.3], [160, 12], [246, 18]], px: '9.6 / 3.0', seen: '0047, 0137' },
  t1low: { name: 'turn 1', s: 345, at: [417.6, 9.66, -186.2], solved: [442.3, 9.66, -217], zoom: [[6190, 15], [60, 14], [200, 11.5], [300, 11], [378, 15], [400, 20]], px: '28 / 6.9', seen: '0053, 0157, 0200, 0787' },
  t1high: { name: 'turn 1, high', s: 332, at: [448.607, 36.568, -224.868], held: [310.023, -15.066, -3.616, 23.619], zoom: [[190, 38], [420, 38]], px: '1.0', seen: '0056, 0660' },
  t2: { name: 'turn 2', s: 469, side: 'R', h: 1.81, zoom: [[390, 20], [420, 19], [437, 15], [448, 10], [475, 7.4], [488, 8], [510, 14], [540, 20]], px: '6.9 / 2.6', seen: '0161, 0162, 0576, 0577, 0614, 0615, 0663, 0728' },
  t3: { name: 'turn 3', s: 592, at: [128, 9.58, -93], solved: [137.86, 9.82, -75.31], zoom: [[480, 20], [510, 17.5], [540, 18], [569, 16], [600, 16.5], [643, 17], [664, 18], [700, 18]], px: '7.8 / 2.7', seen: '0062, 0063, 0164, 0165, 0166, 0578, 0579, 0580, 0616, 0618' },
  t4: { name: 'turn 4', s: 773, side: 'L', h: 1.14, zoom: [[690, 12], [740, 8], [773, 6.5], [810, 11], [873, 32], [960, 44]], px: '2.2 / 1.6', seen: '0066, 0669' },
  koval: { name: 'Koval straight', s: 1148, side: 'R', h: 1.39, zoom: [[930, 20], [1009, 15], [1090, 11], [1148, 7.5], [1190, 12], [1330, 22]], px: '4.1 / 1.6', seen: '0068, 0070, 0624, 0735, 0736, 0738' },
  t5high: { name: 'turn 5, Pirelli wall', s: 1590, at: [21.64, 10.58, -1074.57], zoom: [[1230, 20], [1466, 17.6], [1528, 14.3], [1590, 13], [1720, 16]], px: '3.0 / 2.1', seen: '0505, 0690' },
  t5exit: { name: 'turn 5 exit', s: 1826, side: 'R', h: 1.08, zoom: [[1690, 20], [1712, 18], [1770, 8], [1790, 7.5], [1826, 9], [1870, 17], [2030, 34]], px: '1.2 / 0.9', seen: '0512, 0513, 0514' },
  t7: { name: 'turn 7, Sphere', s: 2044, side: 'R', h: 1.58, sphere: true, widest: 62.5, zoom: [[1920, 26], [1967, 18], [2008, 15], [2036, 14], [2050, 27], [2064, 42], [2090, 50], [2130, 62]], px: '3.8 / 1.9', seen: '0462, 0517, 0518, 0519, 0520, 0521' },
  t8: { name: 'turn 8', s: 2150, side: 'L', h: 1.4, zoom: [[2040, 19.2], [2092, 13.6], [2120, 11.6], [2150, 10.1], [2180, 11.0], [2215, 16.6]], px: 'estimated', seen: '0255, 0256, 0265' },
  t9: { name: 'turn 9', s: 2243, side: 'R', h: 1.4, solved: [391.62, 1.95, -1407.22], zoom: [[2130, 16], [2177, 14], [2205, 13], [2243, 13.4], [2262, 17], [2300, 20], [2380, 21], [2560, 30]], px: '17.1 / 3.6', seen: '0523, 0524, 0525, 0526, 0527' },
  sands: { name: 'Sands Avenue', s: 2651, side: 'L', h: 2.09, zoom: [[2394, 14], [2462, 10], [2560, 9.5], [2600, 6.5], [2651, 9], [2700, 14]], px: '6.0 / 3.5', seen: '0530, 0533, 0804, 0805' },
  t10: { name: 'turn 10', s: 2769, side: 'L', h: 1.93, zoom: [[2665, 25], [2710, 17], [2746, 9.9], [2790, 11], [2830, 16]], px: '3.4 / 0.7', seen: '0809' },
  t11: { name: 'turn 11', s: 2993, side: 'R', h: 1.72, widest: 34, zoom: [[2787, 32], [2890, 26], [2965, 12], [2993, 12], [3030, 18], [3160, 26]], px: '2.9 / 2.1', seen: '0810, 0811, 0812' },
  t12: { name: 'turn 12 exit', s: 3225, at: [-468.2, 7.2, -1774.46], zoom: [[3060, 18], [3200, 13], [3292, 11.7], [3380, 15], [3540, 24]], px: '3.3 / 2.6', seen: '0293' },
  lenovo: { name: 'Strip north, Lenovo wall', s: 3652, side: 'R', h: 1.65, zoom: [[3380, 20], [3480, 17], [3598, 14.3], [3652, 15], [3740, 20]], px: '1.4 / 0.9', seen: '0296, 0821' },
  t13: { name: 'turn 13', s: 3878, side: 'R', h: 1.75, zoom: [[3660, 16], [3813, 11.1], [3850, 13.7], [3913, 15], [4000, 22], [4260, 40]], px: '1.9 / 1.1', seen: '0105, 0106, 0827, 0828' },
  openai: { name: 'Strip, OpenAI wall', s: 4467, side: 'R', h: 1.84, zoom: [[4060, 20], [4200, 14], [4290, 8.2], [4376, 6.8], [4445, 14], [4510, 16]], px: '7.8 / 5.2, along the wall only good to 30 m', seen: '0109, 0110, 0111' },
  t14high: { name: 'turn 14, high', s: 5215, at: [-773.05, 21.81, 258.48], zoom: [[4280, 10], [4399, 10.5], [4895, 20], [5031, 18], [5107, 17.5], [5140, 15.5], [5187, 10], [5215, 10.5], [5230, 12], [5400, 18]], px: '2.8 / 1.1', seen: '0090, 0467, 0549, 0640, 0842, 0830' },
  t14low: { name: 'turn 14, low', s: 5195, at: [-774.43, 18.74, 114.73], zoom: [[4420, 20], [4929, 12.6], [5089, 9.9], [5150, 7], [5185, 4.6], [5200, 4.8], [5222, 10], [5245, 18]], px: '2.5 / 0.9', seen: '0767, 0769, 0771' },
  t16: { name: 'turns 15 and 16', s: 5354, side: 'R', h: 1.77, zoom: [[5205, 9], [5250, 6.5], [5290, 5.5], [5334, 6.5], [5392, 10], [5430, 14]], px: '8.4 / 3.3', seen: '0123, 0124, 0126, 0318, 0319' },
  harmon: { name: 'Harmon', s: 5707, side: 'L', h: 1.34, zoom: [[5390, 15], [5480, 11], [5560, 7.5], [5640, 6.6], [5690, 8], [5745, 13.4], [5800, 18]], px: '5.4 / 1.1', seen: '0323, 0325, 0845, 0846, 0847, 0848' },
  t17: { name: 'turn 17', s: 6115, side: 'R', h: 2.08, zoom: [[5740, 17], [5900, 17], [5987, 16.8], [6060, 9.5], [6098, 7.2], [6150, 11], [50, 20]], solved: [142.93, 9.04, 138.5], px: '9.9 / 1.8', seen: '0435, 0479, 0480, 0481' },
} as const satisfies Record<string, TvPlace>;
export type TvId = keyof typeof TV_PLACES;

/** Two pit lane cameras, estimated from tsn 0378, 0380 (above the way in, by the pit wall) and 0400, 0402 (low by the pit wall at the way out): lap distance, metres left of the road's middle, height. */
export const PIT_IN = [6164, 18, 5] as const;
export const PIT_OUT = [300, 9.2, 1.9] as const;
/** Middle of the Sphere on the ground plan, and how high its middle sits. */
export const SPHERE = [203.1, 36, -1314.3] as const;
/**
 * On which side of the cars the helicopter flies: compass degrees (0 = +Z, 90 = +X) at even steps round the lap. Found by rays against the whole scene: the calmest ring from which
 * no building, screen or bridge hides the cars for long (estimated: the real flight path is not known, only its distance, about 330 m, and its angle, 35 to 50 degrees down).
 */
export const HELI_SIDE = [140, 140, 140, 140, 140, 140, 140, 140, 140, 130, 120, 110, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 90, 80, 70, 60, 60, 60, 60, 50, 40, 30, 20, 20, 20, 20, 20, 20, 20, 20, 20, 10, 10, 0, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, -10, 0, 10, 20, 30, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 50, 60, 70, 80, 90, 100, 100, 100, 100, 110, 120, 120, 120, 120, 130, 130, 140, 140, 140, 140, 140, 140, 140] as const;
/**
 * The three parts of the lap on which the television view cuts to the helicopter. It flies lower there, as in the real pictures (tsn 0084, 0169, 0697, 0815). `side` turns from
 * the first to the second bearing; `across` is the measured picture width in metres. Bearings were read from the slope of the road in the stills (+-15 degrees), heights are estimated.
 */
export const HELI_LEGS = [
  { from: 1690, to: 1985, side: [30, 40], r: 275, h: 185, across: 98 },
  { from: 3100, to: 3480, side: [190, 140], r: 235, h: 232, across: 77 },
  { from: 4030, to: 4396, side: [280, 230], r: 235, h: 232, across: 157 },
] as const;
/**
 * What the real broadcast showed on some laps, by lap number less one (tsn, shot list in research/track/tv_shots.md). Other laps draw their pictures by lot.
 * t1: start line, low or high camera; strip: the long, high or low view of turn 14, the helicopter or an onboard camera; the rest is onboard or helicopter instead of the usual place.
 */
export interface Choice { t1: 'low' | 'start' | 'high' | 'tcam'; koval: 'tv' | 'tcam'; exit: 'tv' | 'heli'; t12: 'tv' | 'heli'; strip: 'long' | 'high' | 'low' | 'heli' | 'tcam high' | 'tcam low'; t8: boolean }
export const ON_AIR: Record<number, Partial<Choice>> = {
  0: { exit: 'tv', t12: 'tv', strip: 'heli' }, 1: { strip: 'low' }, 2: { t1: 'start' }, 3: { t1: 'low', koval: 'tv' }, 7: { strip: 'heli' }, 11: { t8: true }, 16: { t12: 'tv', strip: 'tcam low' }, 17: { strip: 'high' }, 33: { t1: 'tcam' }, 22: { exit: 'tv', strip: 'high' },
  25: { t1: 'low', koval: 'tcam', exit: 'tv' }, 27: { strip: 'tcam high' }, 28: { t1: 'low', koval: 'tv' }, 35: { strip: 'high' }, 36: { t1: 'high', koval: 'tv' }, 37: { koval: 'tv', exit: 'heli' },
  48: { strip: 'low' }, 49: { t1: 'low', koval: 'tv', t12: 'heli', strip: 'long' },
};
