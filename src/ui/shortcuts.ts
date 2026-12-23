import { useEffect } from 'react';
import { useSound } from '../audio/settings';
import { clock, useReplay } from '../store';
import { cameraByKey, CAMERAS } from './cameras';
import type { Facts } from './facts';
import { RATES } from './format';
import { stepCar, stepMoment, useUi } from './state';

export const SHORTCUTS: [keys: string[], what: string][] = [
  [['Space'], 'Play or pause'],
  [['←', '→'], 'Back or forward 5 seconds'],
  [['Shift', '←', '→'], 'Back or forward one lap'],
  [[',', '.'], 'Previous or next moment'],
  [['↑', '↓'], 'Follow the car in front or behind'],
  [['1', 'to', '0'], 'Choose a camera'],
  [['C'], 'Next camera'],
  [['-', '+'], 'Slower or faster'],
  [['D'], 'Race data'],
  [['N'], 'Names above the cars'],
  [['O'], 'Small onboard picture'],
  [['M'], 'Sound on or off'],
  [['H'], 'Hide everything'],
  [['F'], 'Full screen'],
];

export function toggleFullscreen() { void (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {}); }

export function useShortcuts(facts: Facts | null) {
  /* A mouse click should not leave focus behind, or the next press of space would press that button again. */
  useEffect(() => {
    const click = (e: MouseEvent) => { if (e.detail > 0) (e.target as HTMLElement).closest<HTMLElement>('button,[role=slider]')?.blur(); };
    addEventListener('click', click);
    return () => removeEventListener('click', click);
  }, []);

  useEffect(() => {
    if (!facts) return;
    const { race } = facts;
    const onKey = (e: KeyboardEvent) => {
      const ui = useUi.getState(), app = useReplay.getState(), target = e.target as HTMLElement;
      if (e.metaKey || e.ctrlKey || e.altKey || ui.intro || ui.help) return;
      if (target.closest('select,input,textarea')) return;
      const arrows = e.key.startsWith('Arrow'), owned = arrows && target.closest('[role=radiogroup],[role=tablist],[data-own-arrows]');
      if (owned || ((e.key === ' ' || e.key === 'Enter') && target.closest('button,a,[role=radio]'))) return;
      const lap = race.leaderLapStart;
      const jumpLap = (by: 1 | -1) => {
        const next = by > 0 ? lap.find((t) => t > clock.t + 0.1) : lap.findLast((t) => t < clock.t - 2);
        app.seek(next ?? (by > 0 ? race.tEnd : race.tStart));
      };
      const onBar = target.getAttribute('role') === 'slider';
      const faster = (by: 1 | -1) => app.setRate(RATES[Math.min(RATES.length - 1, Math.max(0, RATES.findIndex((r) => r >= app.rate) + by))]);
      const actions: Record<string, () => void> = {
        ' ': app.toggle, k: app.toggle,
        ArrowLeft: () => (e.shiftKey ? jumpLap(-1) : app.seek(clock.t - 5)), ArrowRight: () => (e.shiftKey ? jumpLap(1) : app.seek(clock.t + 5)),
        ArrowUp: () => (onBar ? jumpLap(1) : stepCar(facts, -1)), ArrowDown: () => (onBar ? jumpLap(-1) : stepCar(facts, 1)),
        PageUp: () => jumpLap(1), PageDown: () => jumpLap(-1),
        ',': () => stepMoment(facts, -1), '.': () => stepMoment(facts, 1),
        '-': () => faster(-1), '+': () => faster(1), '=': () => faster(1),
        c: () => app.setCamera(CAMERAS[(CAMERAS.findIndex((x) => x.mode === app.camera) + 1) % CAMERAS.length].mode),
        d: () => ui.set({ drawer: !ui.drawer }), n: () => app.set({ labels: !app.labels }), o: () => ui.set({ onboard: !ui.onboard }),
        m: () => useSound.getState().set({ on: !useSound.getState().on }),
        h: () => app.set({ uiHidden: !app.uiHidden }), f: toggleFullscreen, '?': () => ui.set({ help: true }),
        Home: () => app.seek(0), End: () => app.seek(facts.winnerFinish),
        Escape: () => (app.uiHidden ? app.set({ uiHidden: false }) : ui.set({ drawer: false })),
      };
      const camera = cameraByKey(e.key);
      const action = camera ? () => app.setCamera(camera.mode) : actions[e.key.length === 1 ? e.key.toLowerCase() : e.key];
      if (action) { e.preventDefault(); action(); }
    };
    addEventListener('keydown', onKey);
    return () => removeEventListener('keydown', onKey);
  }, [facts]);
}
