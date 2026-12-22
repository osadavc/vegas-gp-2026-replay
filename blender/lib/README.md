# f1base: 2026 F1 cars in Blender 5.2

Shared library for the 11 team cars. You describe your car in numbers, replace any part whose shape is special, and draw the livery as flat artwork.
Everything is rebuilt from scratch by one script. Regulation numbers: `research/cars/regs/regs2026.md`. Example to copy: `blender/lib/demo/`.

**Frame** (design frame, mm): `x` rearward from the front axle, `y` to the car's left, `z` up from the ground. `xc` = rear of the cockpit (FIA XC=0).

## Start a team car

```
blender/cars/<team>/build.py          geometry (below)
blender/cars/<team>/livery/*.svg      artwork + livery.json
```

```python
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from f1base import spec, build, bodywork as B, running as R
from f1base.geom import *

S = spec.merge(spec.DEFAULT, {                       # only what differs from the neutral car
    'team': 'ferrari', 'name': 'Ferrari SF-26', 'wheelbase': 3390,
    'body': {'tracks': {**spec.DEFAULT['body']['tracks'], 'pod_side': [[1235, 640, 440], [1500, 700, 440], [2300, 500, 350], [3345, 180, 300]]}},   # tracks are replaced as a whole
    'front_wing': {'open_deg': -26}, 'suspension': {'rear': {'type': 'pull'}},
    'colors': {'primary': '#d40000', 'secondary': '#ffffff', 'accent': '#ffed00'}})

car = build.Car(S)
O = build.OUT; car.save_atlas(f'{O}/atlas.npz')          # build.OUT = blender/cars/<team>/out, for everything
maps = {'M_Livery': f'{O}/ferrari_16_livery_1k.webp', 'M_Livery_orm': f'{O}/livery_orm.webp', 'M_Helmet': f'{O}/ferrari_16_helmet.webp'}
maps = {k: v for k, v in maps.items() if os.path.exists(v)}
for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, maps=maps)
car.manifest({'16': {'tcam': 'black', 'helmet': 'ferrari_16_helmet.webp'}, '44': {'tcam': 'yellow', 'helmet': 'ferrari_44_helmet.webp'}},
             sources=['...'], approximations=['...'])
```

```
tools/bl blender/cars/<team>/build.py                 # geometry, atlas.npz, GLBs, manifest
uv run --with numpy --with pillow python blender/lib/f1base/livery.py templates blender/cars/<team>/livery blender/cars/<team>/out/atlas.npz
uv run --with numpy --with pillow python blender/lib/f1base/livery.py bake      blender/cars/<team>/livery blender/cars/<team>/out/atlas.npz
tools/bl blender/cars/<team>/build.py                 # once more, so the 1k livery is embedded
node blender/lib/f1base/validate.mjs <team>           # must print PASS
python3 tools/publish_car.py <team>                   # only when finished: puts the car on the live site
```

**Everything is written to `blender/cars/<team>/out/`** (GLBs, liveries, helmets, manifest, atlas). `public/models/cars` is the owner's open site: the library refuses to write there,
and `publish_car.py` copies a complete set with the manifest last.

Use `-- 0` after build.py to export only LOD0 while you iterate. **The atlas depends on the geometry**: after any shape change, build, bake, build.
Not from Blender? `spec.load(path)` reads your research `spec.json`; `merge` unwraps `{"value": .., "tag": ..}` entries, but the keys must be the ones below.

## Spec keys (`f1base/spec.py` is the full list, with comments)

A table such as `[[x, value], ...]` is interpolated smoothly, so add points where the shape changes and nowhere else. Lists replace, dicts merge, except `body.tracks` and `body.on_chassis`: these replace the neutral set as a whole.

| Key | What it shapes |
|---|---|
| `chassis` | Nose and survival cell: `top`, `bottom` (z), `half_width`, `top_width`, `bottom_width`, `waist` (height share of the widest line), radii, `tip`, cockpit `opening` |
| `body.tracks` | Sidepods and engine cover as character lines `[x, y, z]`, from the floor up to the spine. Give every line; the order you write is the order on the surface, and the last one must be `ridge`. To change one line, start from `{**spec.DEFAULT['body']['tracks'], ...}`. `on_chassis` (also given as a whole) makes lines hug the survival cell ahead of the cockpit's rear: a height share each, or a table `[[x, z], ...]`. The build stops when `ridge` is not last or when the surface folds over itself, and names the place. `inlet` rolls the lip between two named lines |
| `airbox`, `fin` | Roll hoop inlet stations `[x, z_top, z_bottom, half_top, half_bottom]`, legs, splitter; fin outline |
| `floor`, `boards` | Plan edge, heights, edge curl, diffuser kick, fences; in-washing boards ahead of the pods |
| `front_wing` | `elements`: per element, stations `[y, x_le, z_le, chord, angle, thickness, camber]`. `moving`, `hinge`, `open_deg`, endplate, footplate, diveplane, pylons, `hangers` |
| `rear_wing` | Same, x from the rear axle; `flap_y`, `hinge`, endplate rows `[z, y, x0, x1]`, `pylons`, `actuator` |
| `halo`, `mirrors`, `suspension`, `wheels`, `details` | Paths, arm pickup points, cover style, T-cam, antennas |
| `cockpit` | `eye_dx` (driver's eyes), `wheel_dx`, `wheel_tilt`, `helmet_dx`, `head_pitch`, `headrest`, `windscreen`, `glove_label`, `layout`: all x from `xc` |
| `details.tcam` | Housing position, and `lens` `[x from xc, y, z]`, `pitch`, `fov` for the T-cam view (solved from 2026 Las Vegas footage: leave them unless your airbox differs) |
| `finish`, `materials` | `{'M_Livery': 'matte'}` (gloss, metallic, satin, matte, chrome) or `{'M_Carbon': {'roughness': .3}}` |
| `chart_scale`, `lod_tol` | More texture for a part, `{'rw_endplate_L': 1.5}`; pin a LOD tolerance in mm |

**Wheelbase.** Set `wheelbase` and `xc`; wheels, rear wing, tail, lights and cameras follow. Tables with absolute x behind the cockpit (`body.tracks`, `fin`, `airbox`, `floor`) that you did
not give yourself are fitted to your rear axle, and the build prints which ones. Your own numbers are never moved.

## Cockpit, gloves and arms

```python
from f1base import layout as LY
S = spec.merge(S, {'cockpit': {'glove_label': 'alpinestars',                    # LY.GLOVE_LABELS; None = plain gloves
                               'layout': {'BUTTONS': [*LY.BUTTONS[:-1], (72, -18, 6.4, LY.R, 'BOX')]}},      # any name in layout.py: OUTLINE, ROTARIES, DISPLAY, ...
                   'materials': {'M_Suit': {'color': '#0a1230'}, 'M_Glove': {'color': '#101014'}}})
```

If you change the layout, draw its face too: `textures.wheel({'BUTTONS': [...]}, out='blender/cars/<team>/out')`, then pass `maps={'M_WheelFace': '.../wheel_face.webp', 'M_Button': '.../buttons.webp'}` to `export`.
Nodes for the engine: `steering_wheel` (gloves turn with it), `wheel_display` and `shift_lights` (UV 0..1 across the quad), and `upperarm_L/R`, `forearm_L/R`, whose local +Z runs along the bone and
whose extra `length` is in metres, so a two-bone solve can keep each wrist on the empties `grip_L/R` while the wheel turns. `tcam_housing` is its own node so that the T-cam view can hide it.

## Replace or add a part

A component is `fn(spec) -> [Patch]`. A `Patch` is one grid of points `(rows, columns, 3)` in design mm; LODs, normals, UVs and AO are derived from it, so sample densely.

```python
def my_airbox(spec):                                   # 1. start from the stock part and edit it
    ps = B.airbox(spec)
    for p in ps: p.P[..., 1] *= 1 + .1*np.clip((p.P[..., 2]-900)/80, 0, 1)
    return ps

def wide_pod(spec):                                    # 2. or loft your own from character lines
    L = loft([[[1200, 600, 560], [2000, 560, 470], [3300, 170, 360]], [[1200, 690, 440], [2000, 620, 380], [3300, 190, 300]],
              [[1200, 500, 200], [2000, 540, 180], [3300, 210, 210]]], nu=120, nv=48)
    p = Patch('pod_L', L, 'M_Livery', part='body', out=[2200, 0, 350]); return [p, p.mirror()]

def gills(spec):                                       # 3. extra parts
    out = []
    for j in range(7):
        a = [(2100+j*55, 330-j*12, 560), (2130+j*55, 420-j*14, 520)]; q = Patch(f'gill{j}_L', plate(ruled(a, A(a)+[34, 0, 6], 4), 3), 'M_Carbon', lod=0); out += [q, q.mirror()]
    return out

car = build.Car(S, override={'airbox': my_airbox, 'fin': None}, extra=[gills], post=lambda patches, spec: patches)
```

Components: `chassis body airbox fin floor boards tail suspension front_wing rear_wing halo mirrors details cockpit steering_wheel driver`, plus `wheel=` and `corner=`
(functions `(spec, 'front'|'rear')`, built as a left wheel at the origin). `None` drops one. `post` sees every patch last: rename, recolour, `p.mat = 'M_Carbon'`, delete.

`Patch(name, P, mat, node='body', chart=None, lod=2, tol=1, part=None, out='auto', double=False, ...)`
- `lod`: last LOD that keeps the part (0 = only LOD0). Small parts must be 0 or 1, or LOD2 cannot meet its budget.
- `out`: which way it faces. `'auto'` = away from its own centre, `'in'` = ducts, or a point it should face away from. A part that renders black has this wrong.
- `part`: name used by `livery.json`. `chart`: `'livery'` gives it space in the atlas, a number is mm per texture repeat (carbon = 32).
- `node`: `body`, `fw_flap_L`, `rw_flap`, `steering_wheel`, ... `p.mirror()` swaps `_L`/`_R` in name, part and node.

Geometry helpers in `geom.py`: `loft`, `wing`, `airfoil`, `sweep`, `tube`, `revolve`, `plate` (thick panel from a mid-surface), `ruled`, `rbox`, `rolled_edge`, `crom` (smooth curve), `prof`.

## Livery

Draw each view as you **see** the car: text is never mirrored. 1 SVG unit = 1 mm. Run `templates` first and trace over `_template_*.svg` (files starting with `_` are not baked).

| File | svg x | svg y | |
|---|---|---|---|
| `side_L.svg` | x | -z | viewBox `-1300 -1200 5700 1200` |
| `side_R.svg` | **-x** | -z | viewBox `-4400 -1200 5700 1200`, nose to the right |
| `top.svg` | x | y | viewBox `-1300 -1000 5700 2000`, nose to the left, car's left at the bottom |
| `front.svg` / `rear.svg` | y / -y | -z | viewBox `-1000 -1200 2000 1200` |
| `wing_front.svg` | x | y | front wing seen from above |
| `wing_rear.svg`, `wing_rear_top.svg` | -y / x | -z / y | rear wing seen from behind, from above |
| `endplates_L.svg`, `endplates_R.svg` | as side_L, side_R | | `endplates.svg` alone is mirrored to the right: only without text |
| `helmet_<n>.svg` | azimuth, deg | -elevation | viewBox `-180 -90 360 150`, 0,0 = middle of the visor, right = driver's left |
| `<view>.<part>.svg` | as the view | | any part, for example `side_L.mirror_L.svg`, `top.halo.svg`, `side_L.cover.svg` (wheel cover: origin at the hub) |

Each texel takes the view it faces most, so nothing stretches. Transparent art falls through to the next view, then to the base colour.
A part that has its own file (`wing_front`, `endplates_L`, `side_L.cover`, ...) ignores the general views; its other faces get the base colour (`"general": true` under `parts` brings them back). Colour splits must meet where
views hand over (roughly the 45 degree line of the surface); `bias` moves that line. Fonts: any installed font; outline a mark as a path when no font is close.

Per driver: `{number}`, `{code}` or any key you put under `drivers` is replaced in the SVG text; `data-driver="16"` or `data-driver="!16"` on an element limits it to some cars.

`livery.json` (all optional):

```json
{ "base": "#c8102e",
  "drivers": { "16": {"code": "LEC"}, "44": {"code": "HAM"} },
  "parts":  { "halo": {"base": "#111215", "views": []}, "board_*": {"base": "#111215"} },
  "bias":   { "body": {"side_L": 2, "side_R": 2} },
  "finish": { "#111215": [0.5, 0.0], "#c8102e": [0.32, 0.1] },
  "decals": [ {"file": "decal_number.svg", "at": [2140, 150, 880], "dir": "left", "size": [230, 160], "rot": 0, "parts": ["body", "fin"], "driver": "16"} ] }
```

`parts.<name>.views: []` = plain base colour. `finish` maps a painted colour to `[roughness, metallic]`, which is how matte and gloss areas share one car.
A decal is projected straight along `dir` (`left right top front rear` or a vector), so it stays undistorted on curved panels: use it for numbers and big logos.
The bake waits for a machine-wide slot, uses 2 threads and stays under 1 GB. Use `--size 1024 --only 16` while iterating.

## Check your work

After changing the library itself: `uv run --with numpy --with pillow python blender/lib/f1base/test_geom.py`.

```
tools/bl blender/lib/f1base/render.py -- blender/cars/<team>/out/<team>_lod0.glb <outdir> --views side,f34,r34,top --livery blender/cars/<team>/out/<team>_16_livery.webp
uv run --with pillow python blender/lib/f1base/sheet.py sheet.jpg --cols 2 <images>
uv run --with numpy --with pillow python blender/lib/f1base/overlay.py out.jpg photo.jpg side_studio.jpg --pts "812,640>390,300 2210,650>1210,302" --mode edges
```

Views: `side side_r front rear top f34 f34_low f34_high r34 nose pod pod_f tail rw fw halo wheel wheel_r cockpit_out eyes visor tcam nosecam mirror`.
Flags: `--mode studio|night|clay` (clay shows surfacing faults best), `--open` (active aero open), `--compound soft`, `--size`, `--samples`, `--engine CYCLES`.
Side, front, rear and top are orthographic: 5.7 m wide for side and top, 2.2 m for front and rear.

`validate.mjs <team>` reads `blender/cars/<team>/out` (`--dir` for another folder) and checks budgets, node and material names, pivots, tyre radii, wheelbase and width limits, livery UVs, texture sizes, and for `fw_flap_L/R` and `rw_flap`
in every LOD that `closedDeg`/`openDeg` exist, that local X lies on the hinge line and that opening flattens the flap. `--draft` turns missing textures into warnings.
