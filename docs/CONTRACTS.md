# Vegas Replay: shared contract

A three.js + React site that rebuilds the whole 2026 Las Vegas Grand Prix (night race, 50 laps, 22 cars) from OpenF1 data
(session 11420). The user wants: cars and track as exact and photorealistic as possible, cheering crowds, an extremely clean and
cheerful UI, a scrubbable timeline, and views from every car including inside the cockpit. Sound: `docs/SOUND.md`.

Read this whole file first. Everything here is fixed unless the lead changes it; if something cannot work, message `main`.

## Ground rules
- Write only inside the folders you own (table below). Never edit another agent's files; message the lead instead.
- No git commands. No deploys. Do not touch the user's running Blender (port 9876): use background copies through `tools/bl`.
- Blender: `tools/bl <script.py> [-- args]` runs a headless Blender with at most 3 at once machine-wide. Browser shots:
  `node tools/shot.mjs ...` (at most 2 at once). The machine has 24 GB RAM and 15 cores shared by ~18 agents: keep renders small
  (<= 1600 px, EEVEE or Cycles <= 64 samples), run one heavy job at a time, never leave processes running.
- The machine was overloaded (load 142, swap nearly full). Rules: at most ONE heavy process per agent at a time (over 1 core or 1 GB); never decode a
  whole video, use the shared stills `research/video/stills/<video>/<second>.jpg` or `tools/frames.sh` for single frames; limit threads (`-threads 2`,
  `OMP_NUM_THREADS=3`); run other heavy scripts through `python3 -I tools/slot.py heavy 3 <command>`. `tools/bl` now allows 3 Blenders at once.
- Python with packages: `uv run --with numpy --with pandas --with pillow python script.py`.
- Web requests: use a generic client name. Never send the user's name, email or this project's details to any site. If a site
  refuses automated access (401/403/robots), use another source; do not work around it. Wikimedia Commons API is a good photo source.
- Photos are references only: keep them in `research/**`, never in `public/**`.
- Be honest: mark each number as `measured` (from data or a regulation), `scaled` (measured from a photo) or `estimated`.
- LOOK at your output. Render or screenshot it, open the image with Read, compare with real photos side by side, and iterate.
  "It ran without errors" is not done.
- Finish with a short report to the lead: what is done, what files, what is approximate, what is missing.

## Folder ownership
| Folder | Owner |
|---|---|
| `src/types.ts`, `src/store.ts`, `docs/`, `tools/`, configs | lead |
| `data/scripts/race/`, `public/data/race.json`, `public/data/*.bin`, `src/data/` | race-data |
| `data/geo/`, `data/scripts/geo/`, `public/data/track.json`, `public/data/crowd_zones.json`, `public/data/floodlights.json`, `blender/env/circuit/`, `public/models/env/circuit*`, `research/track/` | circuit |
| `blender/env/paddock/`, `public/models/env/paddock*`, `public/models/env/safetycar*`, `research/paddock/` | paddock |
| `blender/env/city/`, `public/models/env/city*`, `research/city/` | city |
| `src/engine/` (except `crowd/`), `public/textures/engine/` | engine |
| `src/engine/crowd/`, `blender/env/crowd/`, `public/models/env/crowd*` | crowd |
| `src/ui/`, `src/App.tsx`, `src/main.tsx`, `src/index.css`, `index.html`, `public/ui/` | ui |
| `blender/lib/`, `research/cars/regs/`, `public/textures/tyres/` | car-base |
| `blender/cars/<team>/`, `research/cars/<team>/`, `public/models/cars/<team>*` | car-<team> |

Team ids: `mclaren redbull mercedes ferrari astonmartin williams alpine racingbulls audi haas cadillac`

## World frame (three.js / glTF): TRUE metres, Y up, right-handed
Defined by `data/geo/frame.json` (lat/lon to world, scale 1.0), which `circuit` fitted to the FIA's 2026 circuit drawing (6201 m centreline), OSM and
aerial imagery. World +X is roughly east, world -Z roughly north. In Blender (Z up): `(X, -Z, Y)`; the standard glTF exporter (+Y up) does the rest.
Env models are exported directly in world coordinates (no offsets).
The OpenF1 `location` feed is only approximately in this frame (`X ~ x/10`, `Z ~ -y/10`, `Y ~ z/10 - 600`): it is about 0.3% small and up to about
8 m sideways of the real centreline in places. Use it for distance along the lap, never for raw world positions.

## Time
`t` = seconds since lights out (`race.json.t0Iso`). Negative before the start. The replay covers `[tStart, tEnd]`.

## `public/data/track.json` (type `TrackData` in `src/types.ts`)
Centreline samples about every 2 m, `s = 0` at the TIMING (finish) line, increasing in race direction. The start line is separate, about 94 m
further on, so grid slots P1-P12 have positive `s` and P13 back wrap to just under the lap length. Lap = floor(dist / length) + 1. Lateral offset `d` is positive to
the LEFT of travel. A draft built from the MultiViewer line exists already; the circuit agent replaces it with the real one.

## `public/data/race.json` + `public/data/telemetry.bin` (types `RaceMeta`, `ChannelSpec`)
Per-driver channels packed as typed arrays; `race.json.channels` gives type, rate, scale and byte offset for each. Car positions are
already cleaned: smooth, on the road, no cars overlapping, consistent with official lap/sector times.
Measured: position along the track, speed, gear, throttle, brake, times. Estimated: position across the road (the feed snaps every car to one
line), except for moments with a published source.

## Car models
Car frame in glTF/three: **+Z forward, +Y up, +X left**, metres, origin on the ground at the middle of the wheelbase.
In Blender that is: forward = -Y, up = +Z, left = +X. Never leave unapplied scale.
Design frame for measurements and livery art, in **mm**: `x` = rearward from the front axle, `y` = left from the centreline, `z` = up from
the ground. Blender: `X = y/1000`, `Y = (x - wheelbase/2)/1000`, `Z = z/1000`.

Files per team in `public/models/cars/`: `<team>_lod0.glb` (<= 220k tris, <= 10 MB), `<team>_lod1.glb` (<= 40k, <= 2.5 MB),
`<team>_lod2.glb` (<= 6k, <= 500 KB), textures `<team>_<number>_livery.webp` (4096 for lod0) and `_livery_1k.webp`, plus `<team>.json`
(type `CarManifest`). Compress with meshopt + webp.

Node names (all LODs unless noted). Rotation axes are the node's local axes, origins at the real pivot:
- `body` (static bodywork, floor, wings, suspension), `halo`
- `steer_FL`, `steer_FR`: rotate about Y; children `wheel_FL`, `wheel_FR`. `wheel_RL`, `wheel_RR` at the root. Wheels roll about X
  (forward roll = +X rotation). Tyre, rim and cover are inside the wheel node; brake caliper/drum is under `steer_*`/`body`.
- `fw_flap_L`, `fw_flap_R`, `rw_flap`: 2026 active aero. Each node's rest rotation puts its LOCAL X on the true (swept) hinge line. Extras
  `{closedDeg, openDeg}`: signed degrees about local X, closed = corner mode, 0 = as modelled; `openDeg` may exceed 180 (flaps that flip over).
  The engine sets `quaternion = restQuaternion * rotX(deg)`, interpolating the ANGLE (no slerp, never write `rotation.x`). In all LODs
- `tcam_housing`: the T-shaped camera housing on the roll hoop, its own node (the engine hides it in the T-cam view)
- lod0 only: `steering_wheel` (rotates about its local Z), `wheel_display` (a quad, UV 0..1, drawn live by the engine), `driver`
  (torso + arms), `driver_helmet`, `mirror_L`, `mirror_R` (quads for reflections), `cockpit` (interior)
- empties: `cam_cockpit` (driver's eyes), `cam_tcam`, `cam_nose`, `cam_rear`, `cam_visor`; looking along car +Z unless extras say otherwise
Material names the engine changes at runtime: `M_Livery` (per-driver map), `M_Helmet` (per-driver map), `M_TCam` (black or yellow, from
`drivers[n].tcam` in the manifest; optional `drivers[n].suit` and `drivers[n].glove`, hex colours for `M_Suit` and `M_Glove`, else the model's own colour stays; which car has which comes from photos, not from the car number order), `M_TyreWall` (map per compound from `public/textures/tyres/`), `M_TyreTread`, `M_BrakeDisc`
(emissive under braking), `M_RainLight` (emissive), `M_Display`. Paint uses clearcoat; carbon has a visible weave up close.

## Environment models
Each env agent writes `public/models/env/<name>.json` (type `EnvManifest`): a list of GLBs with a load priority and view distance.
Night scene: neon, signs, windows and floodlights are emissive (use `KHR_materials_emissive_strength`; bloom starts above 1.0).
Whole environment budget in view: <= 2.5M tris, <= 400 draw calls, <= 120 MB downloaded. Merge by material; instance repeats.

Names the engine uses. Circuit: `M_Asphalt`, `M_AsphaltPit`, `M_AsphaltRunoff` (shaded by the engine; UV in metres, u = d, v = s), `M_Paint*`,
`M_Kerb*`, `M_Concrete`, `M_Fence` (alpha-tested), `M_LedBoard*`, `M_Floodlight*`, nodes `startlight_1..5`; lamp positions in
`public/data/floodlights.json` = `{lights: [{x, y, z, s, side}]}`. City: `M_SphereScreen`, `M_Water*`, `M_Neon_Flicker*`, `M_Neon_Chase*`,
`M_Screen*`, nodes `highroller_wheel`, `bellagio_lake`, `fountain_center {length, yaw}`. No lights inside GLBs.
Emissive strength: windows 0.3-1.5, LED screens 1.5-3, neon and lamp faces 4-10.

**Light reference (scene-linear, before exposure and tone mapping; measured from the 2026 footage).** Everyone calibrates to these fixed numbers, not to
what the app shows today: floodlit asphalt 0.20, night sky 0.005, floodlit hotel fronts 0.07, unlit towers 0.01, lit windows 0.3-1.0, LED boards 1.5-3,
neon and lamp faces 4-10. The engine keeps the asphalt at 0.20 and sets exposure and film curve so that it shows as 110-140 out of 255.

**Grade is FINAL (engine).** Scene-linear value -> shown 0-255: 0.005 -> 20, 0.01 -> 28, 0.07 -> 77, 0.20 -> 125, 0.3 -> 146, 1.0 -> 197, 2 -> 221, 3 -> 230. TV, chase,
heli and orbit get a slightly warm balance (red x1.045, blue x0.88); on-car cameras are nearly neutral. Lit (not baked) materials: the floodlights give a white
surface (albedo 1.0) about 1.5 at track level, so use real albedos: asphalt 0.13, bare concrete 0.2-0.3, white paint 0.8.

**Pit side of the main straight (s = -16 to 281 m, LEFT).** paddock: pit wall (face at wallLeft, 7.55 m left of the centreline), its boards, fence and team stands, all paint
and lettering between wall and garages, and the light concrete slab from 14.95 m left to the garage doors (+1 cm). circuit: no left wall or fence there, but the ground up to
the garage doors, the pit entry and exit walls outside that range, gantries over the track, screens and floodlights. Both use the frame of `blender/env/paddock/frame.py`
for the FIA pit CAD (turned 0.15 degrees from the centreline).

**Who builds what trackside.** circuit: everything inside the walls, the walls and fences, every truss, floodlight, gantry, screen and banner (also those hung on
footbridges), stands. paddock: the pit building with its terraces and roof lights, garages, pit wall with team stands, pit lane equipment, the safety car. city: permanent footbridges over the track, monorail track, traffic-signal masts and street-name signs, palms, street
lamps, everything outside the walls.

## App
Dev server: `bun run dev` on port 5199 (the lead keeps it running; do not start another). `src/store.ts` holds shared state; the 60 fps
clock is `clock.t` (not React state). `?pose=x,y,z,yaw,pitch,roll,fov` puts the camera exactly there (metres, degrees; yaw 0 = +Z and positive
towards +X, pitch up and roll clockwise positive, vertical fov; no motion blur). URL parameters for repeatable screenshots: `?t=<sec>&cam=<mode>&car=<number>&ui=0&paused=1`.
The engine sets `window.__READY__ = true` when the first complete frame is drawn and exposes `window.__replay` (`seek`, `setCamera`,
`setFocus`, `setRate`, `play`, `pause`). `node tools/shot.mjs out.png "t=100&cam=chase&car=3"`.
