# Quality pass (started 2026-12-22, wrapped up 2026-12-23: only finish what is nearly done, start nothing new)
The owner's words: "just go ahead and do everything you can to improve this except sound for now. let's try to get this up to the quality of the video".
Cost is not the limit any more; quality is. Read `docs/CONTRACTS.md` (ground rules, folders) and `docs/VIDEO.md` first.

## The target
`research/video/stills/race2026_tsn_extended/NNNN.jpg` (one per second) is the broadcast. Good frames to start from:
| What | Frames |
|---|---|
| Pit lane full of crews, both decks full of people, lights | 395, 400, 380, 440 to 455 |
| Recovery trucks, crane, marshals behind an opening | 405, 430, 610 |
| Marshals, photographers, camera operator at the fence, close | 372 |
| Sphere animations (face, bees, balloon), Aramco boards, purple stand light | 462, 520, 500 |
| Turn 1, Turn 14, Pirelli wall, Globant wall, start of the lap | 66 to 110, 610, 640, 690, 670 |
| Side-on pans with streaked background | 360, 435, 230, 580, 812 |
| Onboards (T-cam) | 300, 415 to 425, 440, 500, 540 |
| City at night, helicopter | 752, 890 |
Other videos: table in `docs/VIDEO.md`.

## How to judge
`uv run -q --with pillow --with numpy python tools/versus.py --out shots/compare/<you>.jpg <ids>` puts real and ours side by side and prints numbers (real/ours).
Add your own places to `research/track/moments.json` through the tv-cameras agent (it owns that file) or use `tools/compare.sh`.
Look at the picture yourself at full size. List the differences, fix the biggest, repeat until the remaining ones are small. At least three rounds.

## Who owns what in this pass
| Work | Agent | Files |
|---|---|---|
| Fences as real mesh, boards, road surface, paint, marshal posts, light panels, signs | circuit | as in CONTRACTS |
| Pit lane and trackside equipment, vehicles, garages | paddock | as in CONTRACTS, plus new `public/models/env/trackside*` |
| People: crews, marshals, photographers, guests, stands | crowd | as in CONTRACTS |
| City, Sphere shows, screens, lit stands and towers | city | as in CONTRACTS |
| Lens, light, smoke, dust, blur, car shading, road shading | engine | `src/engine/**` except `crowd/` and `camera/` |
| Real TV camera positions and shot choice | tv-cameras | `src/engine/camera/`, `research/track/benchmarks.json`, `research/track/moments.json` |
| Which side each pass happened on, racing lines | race-data | as in CONTRACTS |
| Television graphics | ui | as in CONTRACTS |
| Car details | car-<team> | as in CONTRACTS |
Need something in a file you do not own? Message its agent with one precise request (or the lead if it is not running). Do not edit it.

## Changed by the lead just before this pass (do not undo)
Fence shading, coloured zones, thin haze, camera moods, timing tower with small onboard picture: see the last section of `docs/STATUS.md`. A thick haze was tried and
rejected: it made everything flat and grey. Median road colour on television is 119/117/110, fence about 108/110/109.

## Limits
- Speed: at 1600x900 the page must stay above 70 frames a second uncapped with the small picture on (now 91 TV, 97 chase, 94 T-cam). Budget per area: about 1 ms a frame. Measure with
  `node src/engine/dev/bench.mjs` before and after, alone, and report both.
- Download: everything together is 121 MB; an area may add 12 MB at most. Compress with the tools already used.
- No z-fighting, no shimmer: `src/engine/dev/zfight.mjs` and `still.mjs` must stay clean in your area. The owner noticed it once and disliked it.
- Never put footage, photos or video frames into `public/`. Draw artwork yourself. If a site refuses automated access, leave it and use another source.
- The site at http://localhost:5199 is open while everybody works: publish only complete files, never half-written ones; keep `npx tsc --noEmit -p .` at zero errors.
- The machine is shared by about a dozen agents: use the slot tools, one heavy job at a time, small test renders, scripts of a minute at most, nothing left running.
- Restore copy from before the pass: `research/restore/2026-12-22-before-quality/`. Never write there or in `research/paused/`.

## Test pictures: wait for complete cars
`window.__READY__` only means the page can be drawn. `window.__STREAMED__` becomes true when everything has loaded and the car whose camera fills the picture is complete, and goes back to
false after a jump that needs another car. `tools/shot.mjs` and `tools/appshot.mjs` wait for it; your own scripts must do the same, otherwise you compare half-loaded cars with the video.

## Waiting for a slot
`tools/slot.py` is first come, first served since 2026-12-22 23:59, and the browser pool has three places. Ask once and wait; starting the same job again puts you at the end of the line.
Put several pictures into one call instead of many calls, and keep one call under about two minutes.

## Report to the lead at the end (short)
What changed, before/after sheet path, speed before/after, what is still different from the video, what is estimated. Say plainly what you could not check.

## Contacts (SendMessage `to`)
| Agent | Address |
|---|---|
| lead | main |
| circuit | a6d26c3f46806cd49 |
| paddock | a99359db679ae024b |
| crowd | a9fbaaeacb52c7b74 |
| city | a95078d2baa5a224a |
| engine | a5dc0fb37aa0a8df6 |
| tv-cameras | a849f7716e9945931 |
| race-data | aedbfbf7743e9b645 |
| ui | a42b0c28e00a431fb |
Keep messages short and exact: what you need, where, by which name. A message to an agent that has finished wakes it up again, so send that kind to the lead instead.
