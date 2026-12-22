/**
 * Crowd test page: /src/engine/crowd/dev/index.html?view=trackside&t=100
 * view: line | trackside | cockpit | tv | aerial | behind | area   play=1 runs the clock   fake=1 uses made-up cars   bench=1 and gpu=1 measure
 * boxes=1 adds test pit boxes and a terrace   event=lead:60:6000 adds an event at t=60, s=6000 (leave out s to use the driver's position)
 */
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import * as THREE from 'three';
import { loadRace } from '../../../data';
import { advanceClock, clock, useReplay } from '../../../store';
import type { TrackData } from '../../../types';
import { Pipeline } from '../../render/pipeline';
import { Crowd, type CrowdSystem } from '..';
import { loadZones, trackAt, type Zone } from '../zones';
import { fakeCars } from './fakeCars';

const q = new URLSearchParams(location.search); const num = (k: string, d: number) => (q.has(k) ? Number(q.get(k)) : d); const view = q.get('view') ?? 'trackside';
declare global { interface Window { __crowd?: CrowdSystem; __seek?: (t: number) => void } }
const win = window as unknown as { __READY__: boolean; __stats: unknown };

function place(track: TrackData, camera: THREE.PerspectiveCamera, zones: Zone[]) {
  const L = track.length; const s = num('s', L - 120); const at = (s0: number, d: number, h: number) => { const p = trackAt(track, s0); return new THREE.Vector3(p.x + p.lx * d, p.y + h, p.z + p.lz * d); };
  const look = (from: THREE.Vector3, to: THREE.Vector3, fov: number) => { camera.position.copy(from); camera.up.set(0, 1, 0); camera.lookAt(to); camera.fov = fov; camera.near = .1; camera.far = 4000; camera.updateProjectionMatrix(); camera.updateMatrixWorld(); };
  const w = trackAt(track, s).wr;
  if (view === 'trackside') look(at(s, -w + 1, 1.7), at(s + 9, -w - 24, 6), num('fov', 50));
  else if (view === 'line') look(at(s, -w - 4.5, 3.4), at(s + 2, -w - 12, 3.2), num('fov', 42));
  else if (view === 'cockpit') look(at(s - 40, 0, 1.05), at(s + 40, -5, 3), num('fov', 72));
  else if (view === 'tv') look(at(s - 60, w + 10, 7), at(s + 30, -w - 16, 6), num('fov', 22));
  else if (view === 'aerial') look(at(s - 170, 60, 95), at(s + 60, -20, 0), num('fov', 45));
  else if (view === 'behind') look(at(s, -w - 34, 19), at(s + 12, 0, 2), num('fov', 50));
  else {
    const z = zones.find((k) => k.kind === (q.get('kind') ?? 'standing') && (!q.has('zone') || k.id === q.get('zone')))!; const i = num('i', 0); const point = z.points?.[i]; const poly = z.polygon ?? [];
    const c = new THREE.Vector3(); if (poly.length) { for (const p of poly) c.add(new THREE.Vector3(...p)); c.divideScalar(poly.length); } else if (point) c.set(point[0], point[1], point[2]);
    const yaw = z.yaw ?? point?.[3] ?? 0, r = num('r', 14); look(c.clone().add(new THREE.Vector3(Math.sin(yaw + .35) * r, num('h', 2.2), Math.cos(yaw + .35) * r)), c.clone().add(new THREE.Vector3(0, 1.2, 0)), num('fov', 45));
  }
}

function Scenery({ track, zones }: { track: TrackData; zones: Zone[] }) {
  const parts = useMemo(() => {
    type P = ReturnType<typeof trackAt>;
    const strip = (from: (p: P) => number, to: (p: P) => number, h0: number, h1: number, color: number) => {
      const pos: number[] = [], idx: number[] = []; const n = 1500; for (let i = 0; i <= n; i++) { const p = trackAt(track, (i / n) * track.length); const a = from(p), b = to(p); pos.push(p.x + p.lx * a, p.y + h0, p.z + p.lz * a, p.x + p.lx * b, p.y + h1, p.z + p.lz * b); if (i < n) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide }));
    };
    const group = new THREE.Group(); group.add(strip((p) => p.wl, (p) => -p.wr, 0, 0, 0x3a3a3f), strip((p) => p.wl, (p) => p.wl, 0, 1.05, 0x55565c), strip((p) => -p.wr, (p) => -p.wr, 0, 1.05, 0x55565c), strip((p) => p.wl + 90, (p) => p.wl, -.05, 0, 0x121217), strip((p) => -p.wr, (p) => -p.wr - 90, 0, -.05, 0x121217));
    const rows = zones.flatMap((z) => z.rows ?? []); const steps = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0x15161b }), rows.length * 2); const m = new THREE.Matrix4(), e = new THREE.Euler();
    rows.forEach((r, i) => {
      const len = Math.hypot(r.b[0] - r.a[0], r.b[2] - r.a[2]); e.set(0, r.yaw, 0); const fx = Math.sin(r.yaw), fz = Math.cos(r.yaw); const c = [(r.a[0] + r.b[0]) / 2, (r.a[1] + r.b[1]) / 2, (r.a[2] + r.b[2]) / 2]; const rot = new THREE.Quaternion().setFromEuler(e);
      m.compose(new THREE.Vector3(c[0] - fx * .05, c[1] - .21, c[2] - fz * .05), rot, new THREE.Vector3(len, .42, .82)); steps.setMatrixAt(i * 2, m); m.compose(new THREE.Vector3(c[0] - fx * .21, c[1] + .40, c[2] - fz * .21), rot, new THREE.Vector3(len, .05, .40)); steps.setMatrixAt(i * 2 + 1, m);
    });
    steps.frustumCulled = false; group.add(steps); return group;
  }, [track, zones]);
  return <primitive object={parts} />;
}

function Cars() {
  const ref = useRef<THREE.InstancedMesh>(null); const pose = useMemo(() => ({ x: 0, y: 0, z: 0, yaw: 0, speed: 0, steer: 0, flags: 0 }), []);
  useFrame(() => {
    const { telemetry, race } = useReplay.getState(); const mesh = ref.current; if (!mesh || !telemetry || !race) return; const m = new THREE.Matrix4(), r = new THREE.Quaternion();
    race.drivers.forEach((_, i) => { telemetry.pose(i, clock.t, pose); r.setFromAxisAngle(new THREE.Vector3(0, 1, 0), pose.yaw); m.compose(new THREE.Vector3(pose.x, pose.y + .45, pose.z), r, new THREE.Vector3(1.9, .9, 5.3)); mesh.setMatrixAt(i, m); }); mesh.instanceMatrix.needsUpdate = true;
  });
  return <instancedMesh ref={ref} args={[undefined, undefined, 22]} frustumCulled={false}><boxGeometry /><meshBasicMaterial color={0xb0b4bc} /></instancedMesh>;
}

function Loop({ track, zones, system }: { track: TrackData; zones: Zone[]; system: CrowdSystem | null }) {
  const { gl, scene, size } = useThree(); const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera; const pipe = useMemo(() => new Pipeline(gl, { msaa: 4, motionBlur: false } as never), [gl]);
  const count = useRef(0); const cpu = useRef<number[]>([]); const frames = useRef<number[]>([]);
  useEffect(() => { place(track, camera, zones); }, [track, camera, zones]);
  useFrame((_, dt) => {
    if (q.has('play')) { clock.playing = true; advanceClock(Math.min(dt, .05)); }
    if (q.has('bench')) { const s = num('s', track.length - 330) + ((count.current * 1.4) % 420); const p = trackAt(track, s), a = trackAt(track, s + 30); camera.position.set(p.x, p.y + 1.05, p.z); camera.lookAt(a.x, a.y + 2, a.z); camera.fov = 72; camera.updateProjectionMatrix(); clock.t += 1 / 60; }
    pipe.resize(size.width * gl.getPixelRatio(), size.height * gl.getPixelRatio()); gl.setRenderTarget(pipe.scene); gl.setClearColor(0x05060d, 1); gl.clear(); gl.info.autoReset = false; gl.info.reset(); gl.render(scene, camera); const draws = gl.info.render.calls; pipe.finish(camera, null, dt);
    if (!system || (q.has('gpu') && count.current >= 11)) return; count.current++; cpu.current.push(system.stats.cpuMs); frames.current.push(dt * 1000); if (cpu.current.length > 240) { cpu.current.shift(); frames.current.shift(); }
    const at = (list: number[], f: number) => { const s = [...list].sort((a, b) => a - b); return +s[Math.floor((s.length - 1) * f)].toFixed(3); }; const c = camera.position;
    win.__stats = { ...system.stats, cpuMs: at(cpu.current, .5), cpuP95: at(cpu.current, .95), frameMs: at(frames.current, .5), frameP95: at(frames.current, .95), level: +system.levelNear(c.x, c.z).toFixed(2), glDraws: draws };
    // gpu=1: GPU timer queries for the scene with and without the crowd (alternating, so that clock changes even out).
    if (q.has('gpu') && count.current === 11) {
      const c2 = gl.getContext() as WebGL2RenderingContext, ext = c2.getExtension('EXT_disjoint_timer_query_webgl2') as { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number } | null; const stats = win.__stats as Record<string, unknown>;
      if (!ext) { stats.gpu = 'no timer queries'; win.__READY__ = true; return; }
      const jobs: { q: WebGLQuery; on: boolean }[] = []; const times = { on: [] as number[], off: [] as number[] }; let left = 80;
      const step = () => {
        for (let i = jobs.length - 1; i >= 0; i--) if (c2.getQueryParameter(jobs[i].q, c2.QUERY_RESULT_AVAILABLE)) { if (!c2.getParameter(ext.GPU_DISJOINT_EXT)) times[jobs[i].on ? 'on' : 'off'].push(c2.getQueryParameter(jobs[i].q, c2.QUERY_RESULT) / 1e6); jobs.splice(i, 1); }
        if (left > 0) { const on = left-- % 2 === 0; system.group.visible = on; const query = c2.createQuery()!; c2.beginQuery(ext.TIME_ELAPSED_EXT, query); gl.setRenderTarget(pipe.scene); gl.clear(); gl.render(scene, camera); gl.setRenderTarget(null); c2.endQuery(ext.TIME_ELAPSED_EXT); jobs.push({ q: query, on }); system.group.visible = true; }
        else if (!jobs.length) { stats.gpuWith = at(times.on, .5); stats.gpuWithout = at(times.off, .5); stats.samples = times.on.length; win.__READY__ = true; return; }
        requestAnimationFrame(step);
      };
      step();
    }
    if (count.current === (q.has('gpu') ? -1 : q.has('bench') ? 300 : 12)) win.__READY__ = true;
  }, 1);
  return null;
}

function App() {
  const [data, setData] = useState<{ track: TrackData; zones: Zone[] } | null>(null); const [system, setSystem] = useState<CrowdSystem | null>(null);
  useEffect(() => {
    void loadRace(() => {}).then(async ({ track, race, telemetry }) => {
      if (q.has('boxes') && !track.pit.boxes.length) track.pit = { ...track.pit, boxes: (['mclaren', 'redbull', 'mercedes', 'ferrari', 'astonmartin', 'williams', 'alpine', 'racingbulls', 'audi', 'haas', 'cadillac'] as const).map((team, i) => { const s = 60 + i * 17, p = trackAt(track, s), d = p.wl + 12; return { team, x: p.x + p.lx * d, y: p.y, z: p.z + p.lz * d, yaw: 0, pathS: s }; }) };
      if (q.has('event')) { const [kind, t, s] = q.get('event')!.split(':'); race.events = [...race.events, { id: 'test', kind: kind as 'lead', t: Number(t), s: s ? Number(s) : undefined, lap: 1, title: 'Test', drivers: [3], importance: 1 }]; }
      clock.t = num('t', 100); window.__seek = (t) => { clock.t = t; }; const { zones } = await loadZones(track, { fallback: true });
      useReplay.setState({ track, race, telemetry: q.has('fake') ? fakeCars(track) : telemetry }); setData({ track, zones });
    });
  }, []);
  if (!data) return null;
  return (
    <Canvas dpr={num('dpr', 1)} gl={{ antialias: false, reversedDepthBuffer: q.has('reversed') }} flat>
      <Scenery {...data} /><Cars /><Crowd limit={num('limit', 60000)} onReady={(s) => { window.__crowd = s; setSystem(s); }} /><Loop {...data} system={system} />
    </Canvas>
  );
}
createRoot(document.getElementById('root')!).render(<App />);
