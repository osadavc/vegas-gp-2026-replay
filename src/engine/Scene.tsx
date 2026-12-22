import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { Component, lazy, Suspense, useEffect, useMemo, useRef, type ComponentType, type ReactNode, type RefObject } from 'react';
import * as THREE from 'three';
import { useReplay } from '../store';
import { Engine } from './engine';

// The crowd is a separate module that may not exist yet; a missing or broken crowd must never stop the race.
const crowdModules = import.meta.glob<{ Crowd?: ComponentType; default?: ComponentType }>('./crowd/index.{ts,tsx}');
const loadCrowd = Object.values(crowdModules)[0];
const Crowd = loadCrowd ? lazy(async () => { const m = await loadCrowd(); return { default: m.Crowd ?? m.default ?? (() => null) }; }) : null;
class Quiet extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(e: unknown) { console.warn('optional scenery skipped', e); }
  render() { return this.state.failed ? null : this.props.children; }
}

function Stage({ tags }: { tags: RefObject<HTMLDivElement | null> }) {
  const gl = useThree((s) => s.gl) as THREE.WebGLRenderer, scene = useThree((s) => s.scene), camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const engine = useRef<Engine | null>(null);
  useEffect(() => {
    const e = new Engine(gl, scene, camera, gl.domElement);
    engine.current = e; tags.current?.append(e.labels.root);
    e.start().catch((err) => { console.error('3D start failed', err); });
    if (import.meta.env.DEV) (window as unknown as { __engine: Engine }).__engine = e;
    return () => { e.dispose(); engine.current = null; };
  }, [gl, scene, camera, tags]);
  useFrame((_, dt) => engine.current?.update(dt), -10);
  useFrame((s, dt) => engine.current?.render(s.size.width, s.size.height, s.viewport.dpr, dt), 1);
  const ready = useReplay((s) => s.ready);
  return (<>
    {ready && Crowd && <Quiet><Suspense fallback={null}><Crowd /></Suspense></Quiet>}
  </>);
}

/** The whole 3D picture. Waits for race, track and telemetry in the store; needs no props. */
export function Scene() {
  const loaded = useReplay((s) => !!(s.race && s.track && s.telemetry));
  const tags = useRef<HTMLDivElement>(null);
  const dpr = useMemo(() => Math.min(window.devicePixelRatio || 1, 1.5), []);
  return (
    <div style={{ position: 'absolute', inset: 0, background: '#0b0a14', overflow: 'hidden' }}>
      {loaded && (
        <Canvas
          dpr={dpr} flat frameloop="always" camera={{ fov: 50, near: 0.1, far: 14000, position: [0, 200, 0] }}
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
