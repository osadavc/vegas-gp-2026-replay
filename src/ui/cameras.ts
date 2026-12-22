import type { CameraMode } from '../types';
import type { IconName } from './icons';

export const CAMERAS: { mode: CameraMode; name: string; about: string; icon: IconName; group: 'On board' | 'From outside' }[] = [
  { mode: 'cockpit', name: "Driver's eyes", about: 'What the driver sees', icon: 'cockpit', group: 'On board' },
  { mode: 'visor', name: 'Inside the helmet', about: 'Through the visor', icon: 'visor', group: 'On board' },
  { mode: 'tcam', name: 'Above the driver', about: 'The classic TV on-board', icon: 'tcam', group: 'On board' },
  { mode: 'nose', name: 'On the nose', about: 'Low and fast', icon: 'nose', group: 'On board' },
  { mode: 'rear', name: 'Looking back', about: 'Who is chasing', icon: 'rear', group: 'On board' },
  { mode: 'chase', name: 'Behind the car', about: 'Follows close behind', icon: 'chase', group: 'From outside' },
  { mode: 'tv', name: 'TV cameras', about: 'Cuts around the track', icon: 'tv', group: 'From outside' },
  { mode: 'heli', name: 'Helicopter', about: 'High above the car', icon: 'heli', group: 'From outside' },
  { mode: 'orbit', name: 'Look around', about: 'Drag to circle the car', icon: 'orbit', group: 'From outside' },
  { mode: 'map', name: 'Whole track', about: 'Every car at once', icon: 'map', group: 'From outside' },
];
export const cameraByKey = (key: string) => (/^[0-9]$/.test(key) ? CAMERAS[(Number(key) + 9) % 10] : undefined);
