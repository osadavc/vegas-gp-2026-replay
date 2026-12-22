# Las Vegas Strip Circuit 2026: how the model was made, and what is not certain

**Measured** (FIA drawings, telemetry, solved cameras): lap length 6194.7 m in our frame (official 6201 m), pit straight, start line, grid, Turn 1 and its paint, Turn 5 escape road and paint (+-1.5 m), Turn 8 infield wall and panel (+-2 m).

**Scaled** (from the 2026 pole-lap onboard, about 4 %): wall distances (widths.md), board ranges (+-5 m), beam positions (+-5 m) and heights (+-0.4 m), lamp height 11 m (+-1 m), pit entry paint (+-2 m).

**Estimated**: distance boards at Turns 5 and 14 on the 50 m pattern, vertical banners on Koval (+-10 m), yellow gates and cranes (seen, placed to about 10 m), depth of the escape road, pit entry right wall, street cracks and patches.

## Known differences
- TAG Heuer clock at the pit exit is a rectangle; the real one has a shield outline in blue neon (paddock model).
- Louis Vuitton boards: the real wall has gold panels near s 5820 that are not built.
- Left wall inside Turn 7 stands further back than in the onboard (seen, distance not measured).
- Grandstand structures, marshal posts and light panels are not built.
- Wall lamps: boards on the lit side are about a third as bright as in the video (linear), boards on the dark side up to five times brighter.

## Correction of the pole-lap strip, s 4560 to 6066 (2026-12-22)
Everything read from the 2026 pole-lap onboard was placed by a strip distance (speed added up, pinned at the sector lines). After the south Strip that distance falls behind the FIA drawing. **Do not use a raw strip distance in this range.** `data/scripts/geo/stripfix.py` holds the table; survey, lines, boards, lamps, fixtures and walls all go through it. Between the rows, interpolate.

| strip s | add (m) | rests on |
|---|---|---|
| 4560 | 0 | surveyed footbridges at 4440, 4450 and 4566 agree within 5 m |
| 4848 | 13.5 | stop line in the aerial photo |
| 4940 | 13.5 | crosswalk in the aerial photo |
| 5190 | 14.5 | Turn 14, frames 812 to 830 of the pole lap solved together (camera path and outer wall, 3 px): the outer wall only clears the FIA track edge at Turn 15 with 13 to 17 |
| 5236 | 14 | same solution, end of that wall inside Turn 15 |
| 5484 | 10 | crosswalk and stop line in the aerial photo |
| 5702 | 9 | stop line and end of the median in the aerial photo |
| 5717 | 10 | same |
| 6025 | 8 | **one marking only** (end of the yellow line and stop bar on Harmon) |
| 6066 | 0 | pit entry and Turn 17, solved on their own |

Accuracy: about 3 m on the crosswalks and at Turns 14 and 15, about 5 m between 5250 and 5484 and between 5717 and 6040. A first estimate of 18 to 20 m from the middle of the kerbs was too much: at Turn 12, where the strip is right, the kerb also lies 8 m before the apex. The Qatar Airways footbridge is the monorail crossing of the survey, true s 5733; the onboard reading (5709) was 14 m further off than the table and is not used. The rest of the lap was checked the same way: crosswalks, bridges and kerbs agree within 8 m, so nothing else was moved.
New places: Turn 14 kerb 5196 to 5213 (was 5182 to 5199), Turn 15 kerb 5240 to 5256 (was 5226 to 5242).

- **Turn 14 escape road** (measured, pole-lap frames 812 to 830 fitted together, +-2 m near the corner, +-10 m for the far end): the closed Strip runs straight on, 31 m wide, to an end barrier at about z 266. MSC wall on its east side, with four upper panels, back to Turn 15. Checked afterwards with evidence not used in the fit: race still 364 (Perez onboard) and the end of his telemetry (x -727.4, z 127.3), which lies 5.7 m from the wall, nose first. The padded MSC barrier there is about 1.2 m high (scaled).
- **Turn 3 run-off** (measured, 13 pole-lap frames, 23 panel joints, F1 board pitch 9.4 m against 9.0 m known, +-2 m; first part to the corner +-6 m): outer wall 20 to 45 m from the centreline, data/geo/t3_runoff.json. Red and white paint read from a top view of the same frames (+-2 m, the thin bands +-4 m, seen in stills 63, 580, 618). wallLeft is capped at 22 m; the real wall is in the json.
- **Strip s 4900 to 5171** (scaled): both walls straightened by up to 0.7 m, because the FIA centreline weaves +-0.4 m here and the real walls run straight (stills 467, 640).
- Stands turn3a and turn3b moved 42 and 47 m back behind the new wall (depth estimated).

## State on 2026-12-23
- Live since 00:03: new fences, boards, signs, light panels, Turn 14 right wall up to 1.35 m further out (s 5184 to 5230, scaled from still 360 and the pole lap).
- Known error, left as it is: Turn 17 exit, s 6016 to 6205, up to 8 m too far left. For s 6020 to 6145 only the pole lap and stills cover the edges. Solution and steps: data/geo/pending/SWAP_T17.md.
- Not checked: Turn 9, right wall s 2200 to 2250 may stand too close to the road (hint from one TV camera).
- Sideways places of the south Strip signs come from the pole lap (s 4901, 5003, 5085, about 5 m); s 4802 and 4610 are estimated (about 30 m).
