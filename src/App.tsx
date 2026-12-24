import { AnimatePresence } from 'motion/react';
import { Component, lazy, Suspense, useEffect, useMemo, useState, type ComponentType, type ReactNode } from 'react';
import { loadRace } from './data';
import { advanceClock, pictureReady, useReplay } from './store';
import { CAMERAS } from './ui/cameras';
import { makeFacts } from './ui/facts';
import { Overlay } from './ui/Overlay';
import { useShortcuts } from './ui/shortcuts';
import { FactsContext, useUi, type Tab } from './ui/state';
import { Welcome } from './ui/Welcome';

/* A glob rather than a plain import, so the interface still runs when the 3D engine is not there. */
const engine = Object.values(import.meta.glob<Record<string, ComponentType>>('./engine/index.{ts,tsx}'))[0];
const Scene = lazy(async () => {
  const module = await engine?.();
  return { default: module?.Scene ?? module?.default ?? StillPicture };
});

const params = new URLSearchParams(location.search);

/** Repeatable views for screenshots and links: ?t=100&cam=chase&car=3&ui=0&paused=1&rate=2&panel=laps */
function applyLink() {
  const app = useReplay.getState(), num = (k: string) => (params.has(k) ? Number(params.get(k)) : null);
  const t = num('t'), car = num('car'), rate = num('rate'), cam = CAMERAS.find((c) => c.mode === params.get('cam')), tab = params.get('panel');
  if (car != null && app.race?.lapRows.some((r) => r.driver === car)) app.setFocus(car);
  if (cam) app.setCamera(cam.mode);
  if (rate) app.setRate(rate);
  if (tab) useUi.getState().set({ drawer: true, tab: tab as Tab });
  if (params.get('ui') === '0') app.set({ uiHidden: true });
  app.seek(t ?? 0);
  const straightIn = params.get('intro') !== '1' && (t != null || params.get('ui') === '0' || tab != null);
  if (straightIn) { useUi.getState().set({ intro: false }); if (params.get('paused') !== '1') app.play(); }
}

let started = false;

export function App() {
  const race = useReplay((s) => s.race), track = useReplay((s) => s.track);
  const telemetry = useReplay((s) => s.telemetry), set = useReplay((s) => s.set);
  const [error, setError] = useState<string | null>(null);
  const intro = useUi((s) => s.intro);
  const facts = useMemo(() => (race && track && telemetry ? makeFacts(race, track, telemetry) : null), [race, track, telemetry]);
  useShortcuts(facts);

  useEffect(() => {
    if (started) return;
    started = true;
    loadRace((fraction, label) => set({ loadProgress: fraction * 0.25, loadLabel: label }))
      .then((data) => { set({ ...data }); applyLink(); })
      .catch((e) => { console.error(e); setError('The race data did not load.'); });
  }, [set]);

  return (
    <>
      <div className={`fixed inset-0 [&_.vegas-tags]:transition-opacity [&_.vegas-tags]:duration-500 ${intro ? '[&_.vegas-tags]:opacity-0' : ''}`}><SceneGuard><Suspense fallback={null}><Scene /></Suspense></SceneGuard></div>
      <div className="pointer-events-none fixed inset-0 *:pointer-events-auto [&>main]:pointer-events-none">
        {facts && <FactsContext value={facts}><Overlay /></FactsContext>}
        <AnimatePresence>{intro && <Welcome key="welcome" error={error} />}</AnimatePresence>
      </div>
    </>
  );
}

/** Keeps the race running on a plain night backdrop when there is no 3D picture. */
function StillPicture() {
  const loaded = useReplay((s) => s.telemetry != null);
  useEffect(() => {
    if (!loaded) return;
    useReplay.getState().set({ ready: true, loadProgress: 1 });
    Object.assign(window, { __READY__: true });
    let id = 0, last = performance.now();
    const loop = (now: number) => { advanceClock(Math.min(0.1, (now - last) / 1000)); pictureReady(); last = now; id = requestAnimationFrame(loop); };
    id = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(id);
  }, [loaded]);
  return <div className="absolute inset-0 bg-linear-to-b from-[#151029] to-[#2a1a3a]" />;
}

class SceneGuard extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(error: unknown) { console.error('The 3D scene stopped', error); }
  render() {
    return this.state.failed
      ? <><StillPicture /><p role="alert" className="absolute inset-x-0 top-1/3 text-center text-soft">The 3D picture could not start in this browser. The race data still works.</p></>
      : this.props.children;
  }
}
