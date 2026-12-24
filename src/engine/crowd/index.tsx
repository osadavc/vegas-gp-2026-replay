/**
 * <Crowd /> : spectators, marshals, photographers and the pit crews with their stops.
 * Reads the track, race and telemetry from the store and the time from `clock.t`; everything it shows is a pure function of that time.
 * Mount it after the camera rig, so that culling uses this frame's camera.
 */
import { useFrame, useThree } from '@react-three/fiber';
import { useEffect, useRef, useState } from 'react';
import type { PerspectiveCamera } from 'three';
import { clock, useReplay } from '../../store';
import { loadCrowdAssets, type CrowdAssets } from './assets';
import { buildPeople } from './people';
import { PitSystem } from './pit';
import { Stands } from './stands';
import { CrowdSystem } from './system';
import { loadZones, type Zone } from './zones';

export { CrowdSystem, crowdLight } from './system';
export type { CrowdStats } from './system';
export { pitStopState } from './pit';
export type { PitStopState } from './pit';

export interface CrowdProps {
  /** The main scene may skip a refresh on fast displays. */
  draw?: React.RefObject<boolean>;
  /** Most people on the whole circuit. */
  limit?: number;
  /** Fill plausible test stands when crowd_zones.json is missing. */
  fallback?: boolean;
  onReady?: (system: CrowdSystem) => void;
}

export function Crowd({ limit = 80000, fallback = true, onReady, draw }: CrowdProps) {
  const gl = useThree((s) => s.gl); const track = useReplay((s) => s.track), race = useReplay((s) => s.race);
  const telemetry = useReplay((s) => s.telemetry); const [assets, setAssets] = useState<CrowdAssets | null>(null), [pit, setPit] = useState<PitSystem | null>(null), [staff, setStaff] = useState<Zone[]>([]);
  const [system, setSystem] = useState<CrowdSystem | null>(null); const ready = useRef(onReady); ready.current = onReady;
  useEffect(() => {
    if (!track) return; let made: CrowdSystem | null = null, stands: Stands | null = null, gone = false;
    void (async () => {
      const [assets, { zones, staff, lenses }] = await Promise.all([loadCrowdAssets(), loadZones(track, { fallback })]); if (gone) return;
      setAssets(assets); setStaff(staff); made = new CrowdSystem(gl, assets, buildPeople(zones, assets, track, limit, lenses), race, track); stands = new Stands(zones, made.shared, track); made.group.add(stands.group); setSystem(made); ready.current?.(made);
    })().catch((e) => console.error('Crowd could not load', e));
    return () => { gone = true; stands?.dispose(); made?.dispose(); setSystem(null); };
  }, [gl, track, race, limit, fallback]);
  useEffect(() => {
    if (!system || !assets || !track || !race || !telemetry) return; let made: PitSystem | null = null;
    try { made = new PitSystem(assets, system.shared, track, race, telemetry, staff, system.mood.cars); setPit(made); } catch (e) { console.error('Pit crews could not load', e); }
    return () => { made?.dispose(); setPit(null); };
  }, [system, assets, track, race, telemetry, staff]);
  useFrame(({ camera }) => {
    if (!system || draw?.current === false) return;
    const { telemetry, race: r } = useReplay.getState(), busy = pit ? pit.stats.mid * 1.7 : 0;
    if (Math.abs(busy - system.share) > 45) system.share = busy;
    system.update(clock.t, camera as PerspectiveCamera, telemetry, r);
    pit?.update(clock.t, camera as PerspectiveCamera);
  });
  return system ? <><primitive object={system.group} dispose={null} />{pit && <primitive object={pit.group} dispose={null} />}</> : null;
}
