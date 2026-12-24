import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { Component, lazy, Suspense, useEffect, useRef, type ComponentType, type ReactNode, type RefObject } from 'react';
import * as THREE from 'three';
import { smallPicture } from '../onboard';
import { pictureReady, useReplay } from '../store';
import { Engine } from './engine';

// The crowd is a separate module that may not exist yet; a missing or broken crowd must never stop the race.
type CrowdComponent = ComponentType<{ draw: RefObject<boolean> }>;
const crowdModules = import.meta.glob<{ Crowd?: CrowdComponent; default?: CrowdComponent }>('./crowd/index.{ts,tsx}');
const loadCrowd = Object.values(crowdModules)[0];
const Crowd = loadCrowd ? lazy<CrowdComponent>(async () => { const m = await loadCrowd(); return { default: m.Crowd ?? m.default ?? (() => null) }; }) : null;
class Quiet extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(e: unknown) { console.warn('optional scenery skipped', e); }
  render() { return this.state.failed ? null : this.props.children; }
}

function Stage({ tags }: { tags: RefObject<HTMLDivElement | null> }) {
  const gl = useThree((s) => s.gl) as THREE.WebGLRenderer, scene = useThree((s) => s.scene), camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const invalidate = useThree((s) => s.invalidate);
  const engine = useRef<Engine | null>(null);
  const draw = useRef(false), timing = useRef({ last: 0, next: 0, dt: 0 });
  useEffect(() => {
    const wake = () => { if (!document.hidden) invalidate(); };
    const e = new Engine(gl, scene, camera, gl.domElement, wake);
    engine.current = e; tags.current?.append(e.labels.root);
    smallPicture.invalidate = wake;
    const unsubscribe = useReplay.subscribe((s, prev) => {
      if (s.playing && !prev.playing) timing.current.last = timing.current.next = 0;
      if (!s.playing || !prev.playing) wake();
    });
    const visibility = () => { timing.current.last = timing.current.next = 0; wake(); };
    document.addEventListener('visibilitychange', visibility);
    e.start().catch((err) => { console.error('3D start failed', err); });
    if (import.meta.env.DEV) (window as unknown as { __engine: Engine }).__engine = e;
    return () => {
      unsubscribe(); document.removeEventListener('visibilitychange', visibility);
      smallPicture.invalidate = null; e.dispose(); engine.current = null;
    };
  }, [gl, scene, camera, tags, invalidate]);
  // Pace all three passes together, including the crowd between update and render.
  // Use display timestamps so a long frame doesn't change the replay speed or cause a burst of catch-up draws.
  useFrame(() => {
    const e = engine.current, time = timing.current;
    draw.current = false;
    if (!e || document.hidden) return;
    const now = Number(document.timeline.currentTime ?? performance.now());
    if (now < time.next - 1) { invalidate(); return; }
    time.dt = time.last ? Math.min(0.1, (now - time.last) / 1000) : 0;
    time.last = now;
    time.next = e.automatic ? Math.max(time.next || now, now - 1000 / 120) + 1000 / 60 : 0;
    draw.current = true;
    e.update(time.dt);
  }, -10);
  useFrame((s) => {
    const e = engine.current, time = timing.current;
    if (!e || !draw.current) return;
    const { width, height } = s.size, dpr = e.pixelRatio(width, height);
    if (dpr !== s.viewport.dpr) s.setDpr(dpr);
    e.render(width, height, dpr, time.dt);
    pictureReady();
    if (e.needsFrame) invalidate();
    else if (!useReplay.getState().scrubbing) time.last = time.next = 0;
  }, 1);
  const ready = useReplay((s) => s.ready);
  return (<>
    {ready && Crowd && <Quiet><Suspense fallback={null}><Crowd draw={draw} /></Suspense></Quiet>}
  </>);
}

/** The whole 3D picture. Waits for race, track and telemetry in the store; needs no props. */
export function Scene() {
  const loaded = useReplay((s) => !!(s.race && s.track && s.telemetry));
  const tags = useRef<HTMLDivElement>(null);
  return (
    <div style={{ position: 'absolute', inset: 0, background: '#0b0a14', overflow: 'hidden' }}>
      {loaded && (
        <Canvas
          dpr={1} flat frameloop="demand" camera={{ fov: 50, near: 0.1, far: 14000, position: [0, 200, 0] }}
          gl={(p) => new THREE.WebGLRenderer({ ...(p as THREE.WebGLRendererParameters), antialias: false, depth: false, stencil: false, alpha: false, powerPreference: 'high-performance', reversedDepthBuffer: true })}
        >
          <Stage tags={tags} />
        </Canvas>
      )}
      <div ref={tags} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }} />
    </div>
  );
}
export default Scene;
