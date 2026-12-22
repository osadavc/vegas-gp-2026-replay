/**
 * Pit stops performed by the crews.
 *
 * For the car renderer: `pitStopState(driverIndex, t)` tells how high the car stands on the jacks and which wheels to show.
 * `driverIndex` is the index in race.drivers. It is a pure function of t, allocates nothing and is cheap enough to call for every car each frame.
 * The returned object is reused per driver: read it, do not keep it.
 *
 *   const s = pitStopState(i, clock.t);
 *   car.position.y += s.lift * PIT_LIFT;                        // 0..1, metres on the jacks
 *   s.wheels.forEach((w, k) => wheel[k].visible = w !== 'none') // FL FR RL RR; 'new' wears s.after, 'old' wears s.before
 *
 * While a wheel is 'none' this module draws it in the hands of the crew, so hide it on the car.
 * `lift` replaces the jack value of CarSampler: during a time penalty (`holding`) the car must stay on its wheels.
 *
 * For whoever builds the pit lane: this module draws 22 people per team, loose wheels, wheel guns with a short hose, jacks and the red/green
 * release light. Please leave these out of the static scenery. Places in the frame of a pit.boxes entry (metres, left = garage side):
 *   release light   3.75 forward, 1.05 left, 2.3 up, on a thin rod that ends 3.0 up; a boom from the garage could hold it there
 *   garage front    assumed 8.2 left (from the OSM outline of the building)
 *   idle crew       9.1 to 11.3 left, up to 3.6 forward or back, standing at the height of the box; an engineer at 7.4 left, 4.6 forward
 *   keep clear      6 back to 6 forward, 3.7 right to 7 left
 */
import { useReplay } from '../../../store';
import type { Telemetry } from '../../../data/telemetry';
import type { RaceMeta } from '../../../types';
import { buildStops, pitState, stateAt, type PitStopState, type Stop } from './schedule';

export type { PitStopState, WheelState } from './schedule';
export { LIFT as PIT_LIFT } from './choreography';
export { PitSystem, pitLight } from './system';

let forRace: RaceMeta | null = null, forTelemetry: Telemetry | null = null, stops: Stop[] = []; const states: PitStopState[] = [];
export function pitStopState(driverIndex: number, t: number): PitStopState {
  const { race, telemetry } = useReplay.getState(); const out = (states[driverIndex] ??= pitState());
  if (race !== forRace || telemetry !== forTelemetry) { forRace = race; forTelemetry = telemetry; stops = race && telemetry ? buildStops(race, telemetry) : []; }
  return stateAt(stops, driverIndex, t, out);
}
