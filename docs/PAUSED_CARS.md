# Paused cars (22 December 2026): all finished the same evening, see docs/STATUS.md

**Restarted on 22 December in the evening, after the user approved all nine.** Before that: the user paused nine cars to save cost. Red Bull and Mercedes go on; if they and the track look good, these nine continue. Nothing was thrown away.

**Where things are**
- Working files stay in place: `research/cars/<team>/` (photos, dossier, spec) and `blender/cars/<team>/` (build script, artwork, `out/`).
- Restore copy of the same moment, with each team's temporary working files (camera fits, video stills, test renders):
  `research/paused/2026-12-22/project/` and `research/paused/2026-12-22/work/<team>/`. Installed Python packages were left out.
- None of the nine is published. On the site they appear as the shared demo car in team colours.

**To restart a car**
1. Resume its agent with the ID below. If that session no longer exists, start a new agent with docs/CONTRACTS.md, docs/CAR_TEAM_BRIEF.md, this file and the team's dossier and spec.
2. Read "Library changes since 16:40" at the end of docs/CAR_TEAM_BRIEF.md and rebuild once: the shared library changed after most of these builds.
3. The agents were stopped mid-task and their last steps were not reviewed: compare a render with a photo before trusting the newest files.

| Car | State when paused | Next steps | Agent |
|---|---|---|---|
| Cadillac | all LODs, both liveries and helmets; just rebuilt after the height check | confirm the heights (rear wing was 907 mm, rule 935; front flap node 335 mm), artwork lines, missing marks, wheels, publish | a86bbae1cacc78454 |
| Racing Bulls | LOD0, both liveries and helmets | apply the triangulated sidepod and cockpit side points, spec tag audit, LOD1/2, publish | ab8b3eaf0550c57a3 |
| McLaren | LOD0, artwork, one livery and helmet baked | finish `livery/_draw.py` (colour must be a hex string, floor_marks expression), yellow hub ring, OKX flap, floor marks; wheelbase is 3250 | a8252a710e1623df1 |
| Williams | LOD0 with corrected stance, artwork, one livery baked | separate inner endplate art per side (came out mirrored), correct the dossier's stance note, second livery, helmets | a5887a6d8bb675d0e |
| Ferrari | artwork, first LOD0 | the tail lip fault it was chasing is fixed in the library: rebuild; closed rear flap leading edge has a 35 mm conflict | ad62de1075c9bf137 |
| Audi | LOD0, artwork | check that the height correction z = z_read - (12.7 + 26.3 x / 3400) is applied everywhere, use the library halo; the flap node reached 1033 mm; bake | a6610d471716cc1ed |
| Haas | LOD0, no artwork | the fold beside the cockpit (x 1006-1111) is gone in its newest files, confirm after a rebuild; rear endplate foot; livery artwork | a455d9344ab3f99b7 |
| Alpine | LOD0 on the newer library, no artwork | dossier, livery artwork, bake; its own body_tracks patch can go | a9bccff3d63a0a749 |
| Aston Martin | LOD0, artwork started (6 files) | height check (rear wing node 977 mm, rule 935), dossier, artwork; 117 values are estimates | a447a7670cb73fcba |

**Also on hold:** passing sides and accident paths from video (race-data, aedbfbf7743e9b645).
**Finished, can be resumed:** shared car library ab04cd8c890e1667a (open: the demo car's engine cover, fin and board area still differ from the FIA drawing), crowd a9fbaaeacb52c7b74, interface a42b0c28e00a431fb.

Overall status: docs/STATUS.md
