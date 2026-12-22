# Brief for each car agent (one agent per 2026 team)

You own one team's car from research to finished model. Read `docs/CONTRACTS.md` first. The goal: someone who knows F1 looks at a
render next to a photo from the 2026 Las Vegas Grand Prix and sees the same car.

## Phase A: research (do this now, then report and stop)
Do NOT model yet: the shared Blender library is being built by `car-base`. You will be woken for phase B with your research in memory.

1. Find out exactly what this car looked like **in Las Vegas, 19-21 November 2026**: chassis name, any one-off Las Vegas livery, late-season
   upgrades (nose, front wing, sidepods, floor, engine cover, rear wing), wheel cover design, both drivers' numbers, helmets (including
   Las Vegas specials) and which car has the black or yellow T-camera. Check sources against each other. If no Vegas photo exists, use the closest race
   and say which.
2. Collect 15-30 good reference photos in `research/cars/<team>/photos/` with a `photos.csv` (file, url, source, date/event, view, what it
   shows). You need: pure side (both sides), front, rear, front 3/4, rear 3/4, top/overhead, cockpit/halo, nose and front wing close up,
   sidepod inlet, engine cover, rear wing, floor edge, wheels, steering wheel, both helmets. LOOK at every photo with Read and delete
   the wrong ones (other years, renders of other cars, show cars in launch spec where the race car differs).
   The 2026 cars are new: smaller, no DRS, active front and rear wings. Do not rely on memory of older cars.
3. Measure. In side views use known sizes to set the scale: the tyre diameters and the wheelbase from
   `research/cars/regs/regs2026.json` (car-base writes it early; until then check back or scale by the 18-inch rim). Correct for
   perspective by preferring long-lens photos. Write `research/cars/<team>/spec.json`, in the design frame (mm; x rearward from the front axle, y left,
   z up), each value tagged `measured|scaled|estimated`:
   - `wheelbase`, overall length, front/rear overhang
   - `top_profile`: about 25 (x, z) points along the centreline from nose tip over the chassis, airbox, engine cover to the tail
   - `bottom_profile`, and nose underside height
   - `plan_half_width`: about 25 (x, y) points of the main body; separately the sidepod outline in plan and in side view
     (inlet shape and position, undercut depth, downwash/waterslide line, where it ends)
   - airbox opening shape, engine cover fin, cockpit opening, mirror position and shape, halo fairing
   - front wing: span, chord, number of elements, nose attachment, endplate shape, spanwise curve of each element
   - rear wing: span, elements, endplate shape, pillar type; beam/diffuser features visible from behind
   - front and rear suspension type (push/pull rod) and arm angles; wheel cover pattern
   - what makes this car recognisable from 50 m away: 5-10 features in order of importance
4. Livery artwork in `blender/cars/<team>/livery/` as SVG, in design-frame mm (1 SVG unit = 1 mm): `side_L.svg`, `side_R.svg`
   (x to the right = rearward for L and mirrored for R, z up), `top.svg`, `front.svg`, `rear.svg`, plus `wing_front.svg`, `wing_rear.svg`,
   `endplates.svg` and `helmet_<number>.svg` for each driver. Exact colours (sample photos taken in neutral light; note matte/satin/gloss per
   area and where bare carbon shows), colour splits, stripes, sponsor marks, numbers and driver names at the right place and size. Draw marks as
   vector paths or text in the closest font. Rasterise with sharp or Pillow and compare with the photos.
5. Write `research/cars/<team>/dossier.md`: findings, sources with links, uncertainties.

Report in under 300 words: what is solid, what is uncertain, the recognisability list.

6. Footage (added): `docs/VIDEO.md` lists real Las Vegas 2026 video in `research/video/`. It is the best evidence for the livery, helmets, wheel covers
   and T-camera colour as raced. Start with `quali2026_highlights` (T-cam, nose and trackside shots of many cars), then the `race2026_*` files.
   Extract stills of your car with `tools/frames.sh`, look at them, and correct your spec and artwork. Video beats launch photos.

7. More sources (found by car-williams): the FIA "Car Presentation Submissions" PDF of each race lists every team's declared upgrades, including Las Vegas
   (https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf). Its orthographic car drawing is a
   GENERIC 2026 car: never use it for your team's silhouette. The motorsport.com/autosport Las Vegas galleries and Speedcafe's Las Vegas livery article have
   photos of several teams from that weekend.

8. Warning from car-cadillac: official reveal images can differ from the race car (theirs: nose 85 mm shorter, other front suspension, missing cooling slot, more fin
   steps, another livery). Check every feature against photos or video from late 2026, best of all Las Vegas.

9. Reference photos and every source your manifest cites live in `research/cars/<team>/` in the project, not in the scratchpad (a reboot can clear it).

10. Tags must be earned: the default tag is `estimated`. Use `scaled` only for a value read from a calibrated photo (name the photo and the error), `measured` only for the
   regulations or a published figure. Say in the manifest's `approximations` what was never measured (underfloor, hidden suspension points, wing sections ...).

11. **Ride height.** Studio and launch cars stand on their tyres, but often nose-down with the body too high (Audi's: +13 mm at the front axle, +39 mm at the rear). Wheels and
   scale still look right, so the error is easy to miss. Test: in the design frame the rear wing's top edge is at z 935, the roll hoop top at about 1012, the halo band top at 891.
   If yours differ by more than about 15 mm, fit the reference plane and correct every body height read with those cameras (not the wheels and outer suspension points).

## Phase B: model (START AS SOON AS PHASE A IS DONE; do not stop and wait)
The library is ready and checked by the lead: read `blender/lib/README.md`, copy `blender/lib/demo/`. When Phase A is complete, send `main` your short Phase A
summary as a message and carry on.
- Milestone 1, quickly: your own numbers and livery on all three LODs, manifest written, `node blender/lib/f1base/validate.mjs <team>` run. Message `main` when it is in
  `public/models/cars/`, so that it appears in the app. Milestone 2: iterate against real photos and video until differences are hard to find.
- Cockpit, driver, helmet and steering wheel are in the library now: `validate.mjs` must pass without breaches.
- Default shapes will still change. Set your own numbers for everything visible, so your car does not depend on defaults.
- Library bug or missing feature: message `main` with a small example, and use a local override meanwhile. Do not edit `blender/lib/`.
- Compare in the same view and lens as the real photo. Check against video stills too (T-cam views show halo, mirrors, nose and cockpit surround).

Use the shared library in `blender/lib/` (read its README). `blender/cars/<team>/build.py` must rebuild everything from scratch.
Match silhouettes by overlaying renders on photos from the same camera angle, then surface detail, then livery, then LODs, then the
manifest. Compare at least 6 angles with real photos and iterate until differences are hard to find.

**Publishing rule.** The owner has the site open. `public/models/cars/<team>.json` switches the site to your car, so write it (and the files it names) only when the car has
its livery, all three LODs and no visible holes or overlaps. Until then export to `blender/cars/<team>/out/` and check there. Publish with
`python3 tools/publish_car.py <team>` (`--check` only tests): it copies out/ to public, manifest last, and stops if a file or a cited source is missing.

**Known library issues.** The four listed here before (line order in `spec.merge`, normals at the last station, `on_chassis`/`chassis_skin` limits, the `endplates.svg` crash) are
fixed; see the next section. Still true:
- The fold check looks at every 6th section and ignores loops under 12 mm. It checks patches with `body` at the start of their name, not other hulls you build yourself.
- `overlay.py` has not been tested by car-base: check its result by eye.

## Library changes since 16:40

**First: rebuild.** Any `out/` made before 16:53 comes from an older library. On 22 December these were older: Alpine, Aston Martin, Ferrari, Haas, McLaren, Racing Bulls and
(same minute, so unsure) Williams. Order: build, `livery.py bake`, build again, then `validate.mjs <team>` and look at the renders.

What changed:
1. **`body.tracks` and `body.on_chassis` replace the neutral set as a whole**, in the order you write. Give every line, `ridge` last. To change one line:
   `{**spec.DEFAULT['body']['tracks'], 'pod_side': [...]}`.
2. **The build stops** when `ridge` is not last, when `on_chassis` names a missing line, or when the sidepod/engine-cover surface folds over itself. The message gives the place and the
   nearest lines. `'allow_folds': True` in the spec skips the fold check: only for a fold that you have looked at and that cannot be seen. `validate.mjs` does not check this.
3. **`on_chassis` also takes heights**: `[[x, z], ...]` instead of one share. Values above the rim stop at the rim, and a line can no longer sink into the lower lip and close the inlet.
4. **Tail lip** folds inwards now (it flared 30 mm outwards and showed as a dark collar). The fix is in `rolled_edge` for sides `u1` and `v0`: pass the normal `inset` sign and do not flip it.
5. **`endplates.svg`** is ignored, with a note, when `endplates_L.svg` and `endplates_R.svg` both exist. With only one of them it fills the other side.
6. **Measured parts** (evidence in `research/cars/regs/regs2026.json`): tyre section width 340/426 mm (tread 280/375 as before), halo rear legs, darker carbon, T-camera housing
   and lens. The halo height is unchanged: do not raise it.
7. **Output**: everything goes to `blender/cars/<team>/out/`; the library refuses to write a team car to `public/`. Publish with `tools/publish_car.py`.
8. **Tests**: `uv run --with numpy --with pillow python blender/lib/f1base/test_geom.py` (`--with pillow` is new).

What to change in your `build.py`. All eleven builds, as they were at 16:59, export LOD2 with the new library, so nothing here is urgent:

| Team | To do |
|---|---|
| Alpine | Reordering the tracks after the merge is obsolete. The own `body_tracks` still works; `on_chassis` height tables can replace it. Own halo tables: compare with the new library halo |
| Aston Martin | Copying `tracks`/`on_chassis` after the merge is obsolete. Own halo tables: compare with the new library halo |
| Cadillac, Mercedes | Copying `tracks`/`on_chassis` after the merge is obsolete (harmless) |
| McLaren | Reordering the tracks after the merge is obsolete (harmless) |
| Racing Bulls | If `x_end` 1879 was only there to avoid the dark triangles, the reason is gone. `endplates.svg` may come back if you want it |
| Audi, Cadillac, Ferrari | Nothing for the tail lip: your own calls of `rolled_edge` are fixed with it. Do not add a minus sign |
| Haas | See below |
| Red Bull, Williams | Nothing. Williams' wrappers around `chassis_skin` and `body_tracks` still work |

**Haas fold.** Until 16:51 the body folded at x 1006 to 1111, beside the cockpit (for example y 262, z 631). Cause: there the inner sidepod wall, which starts at `pod_in`, lay further inboard
than the `valley` and `haunch` lines on the survival cell, and `valley` sat well below it, so the wall crossed the chassis line. The newest `haas_parts.py`/`spec.json` give `on_chassis` as
height tables that start level with `pod_in`, and the build passes without `allow_folds`. If `pod_in` or `on_chassis` changes again, keep `pod_in` outboard of `valley` ahead of x 1200.

## Restart, 22 December evening: the user has approved all nine cars

Red Bull and Mercedes are finished and set the standard: look at `shots/lead_z.jpg` and `blender/cars/mercedes/` before you go on. Your files are exactly as you left them.

**Finish line.** (1) Rebuild once with the current library and look at the result next to a real photo, because your last steps before the pause were never reviewed. (2) All three LODs, both drivers'
liveries and helmets, `validate.mjs <team>` PASS, publish. (3) One round against at least 6 real pictures from different angles: write down every difference, fix the largest ones, publish again, stop.
Do not polish past that: the user watches the cost. If something is stuck after three attempts, leave it, note it and go on.

**See your car in the real app before publishing** (nothing goes live):
`node tools/appshot.mjs <team> a.png "t=600&car=<number>&cam=chase&ui=0" b.png "at=-2600,2600,1300,1500,0,450,38&car=<number>&t=600&ui=0"`
`at=x,y,z,tx,ty,tz,fov` is a free camera in your design frame (mm). `--cams <file.json>` with `photo=<key>` repeats a solved photo camera. Look at cam = chase, tcam, cockpit, nose, tv and both sides, for BOTH drivers.
Judge paint here, under the race lights, against video stills, not in a Blender render.

**What went wrong on the first two cars, so check it on yours**
- Text or logos mirrored on one side, or on the inner faces of the endplates. Read every word on both sides.
- Wheel covers called flat from one photo; the real ones were dished with spokes. Look at a close-up.
- Body too high because the photographed car stood nose-down (rule 11 above): rear wing top 935, roll hoop about 1012, halo band 891.
- Black T-camera on one car and yellow on the other: take it from Las Vegas pictures, per driver.
- Big livery must be 4096 px. Flap opening direction and hinges must agree in all three LODs.
- Claims made without looking. Say "measured", "checked" or "matches" only for what you did check, and list what still differs.

**Rules**
- `tools/publish_car.py <team>` now also switches the site to your car (it adds the team to `public/models/cars/index.json`). Do not edit `src/`, `tools/`, `blender/lib/`, `public/` by hand or other teams' files; report problems to `main`.
- Never write to `research/paused/`: it is the restore copy.
- Blender through `tools/bl`, other heavy scripts through `python3 -I tools/slot.py heavy 3 <command>`: nine agents share 3 heavy and 2 browser slots, so waiting is normal. Keep single commands near a minute, and stop only processes you started.
- Web: if a site refuses (403, 429, a robot check), leave that site alone. Never change the user agent to look like a browser and never look for a way around it. No video downloads; stills are in `research/video/stills/`.
- Photos and video frames are for reference only and never go into `public/`. Draw every mark yourself.

**Report** (under 200 words): published or not, the validator's line, the path of one JPG with real photo and app side by side from at least 4 angles (`shots/compare/car_<team>.jpg`), the remaining differences
in order of importance, and anything you did that these rules do not allow.
