# Shot list of the 2026 race broadcast

Source: `research/video/stills/race2026_tsn_extended/NNNN.jpg`, one still per second, so cuts are good to one second. Race time of a still, and every solved camera with its lens: `benchmarks.json` (ids `tv_*`) and `moments.json`. `s` is the lap distance of `track.json`.
This is a highlights film: within a lap parts are left out, so real shots are at least as long as listed.

## Statistics (stills 0000-0894)

- Time on air: trackside 72 % (133 shots), onboard 11 % (15 shots), heli 7 % (9 shots), pit 6 % (10 shots), other 4 % (15 shots).
- Shot length on the road (trackside, onboard, helicopter), seconds at 10 / 25 / 50 / 75 / 90 %: 2 / 3 / 4 / 7 / 9; mean 5.1.
- Tightness, width of the followed car as a share of the picture width, measured by hand in 51 trackside shots, per cent at 10 / 25 / 50 / 75 / 90 %:
  - first picture 10 / 12 / 14 / 18 / 26
  - middle 11 / 14 / 19 / 26 / 37
  - last picture 12 / 17 / 26 / 42 / 62
  - all three together 11 / 13 / 18 / 28 / 42
- Wide pictures (car below 8 %): 3 % of the measured pictures; close ones (above 30 %): 20 %.
- Helicopter: picture width at the car about 200 m (0084), 157 (0169), 98 (0697), 77 (0815), 71 (0819), 49 (0754); looks down 35 to 50 degrees (estimated). Buildings cross the picture for a moment (0087, 0172). Five of the nine shots follow cars (0082, 0167, 0695, 0752, 0813; 34 s, 4 % of the film), always with two or more cars in the picture; the rest shows the city, the pit building and the fireworks. Turn 12 on lap 1 is not in the film.

What an operator does: starts with 10 to 18 % car width, zooms in while the car comes closer, is tightest at the pass or just before it, and lets the car shrink on the exit. The order round the lap hardly changes; turn 1 (low, start line or high), turn 14 (high or low), the helicopter and the onboard pictures are what varies.

## Cameras solved from the footage

World metres (Y up), vertical lens in degrees, error in a picture 1280 wide. Method: a still belongs to a known race time, so telemetry gives the cars in it as boxes of known size and place; one position has to explain all stills of a camera, least squares over position, aim, roll, lens and a small time offset.

| Place | x, y, z | lens | px rms / median | stills | remark |
|---|---|---|---|---|---|
| start line, right wall | 293.39, 8.13, -27.92 | 9.1-11.6 | 9.6 / 3.0 | 0047 0137 | place and still 0047 solved by the circuit agent from eight grid slots, the pit wall and the painted edge (0 to 12 px of 1920, Verstappen 27) |
| turn 2, right wall | 246.0, 8.16, -171.03 | 11.7-19.3 | 6.9 / 2.6 | 0161 0162 0576 0577 0614 0615 0663 0728 | from the cars only, along the wall +-16 m |
| turn 3, about 10 m behind the outer wall of the run-off | 137.86, 9.82, -75.31 | 5.3-14.5 | 7.8 / 2.7 | 0062 0063 0164 0165 0166 0578 0579 0580 0616 0618 | cars in ten stills together with the left wall, the painted edge and three board edges of still 0164 (walls and edges within 20 px, median 4) |
| turn 4, left wall | 46.0, 5.48, -251.77 | 13.2-23.9 | 2.2 / 1.6 | 0066 0669 |  |
| Koval straight, right wall | 46.17, 6.06, -627.48 | 3.1-12.6 | 4.1 / 1.6 | 0068 0070 0624 0735 0736 0738 | from the cars only |
| turn 5, high, above the Pirelli wall | 21.64, 10.58, -1074.57 | 4.4-6.8 | 3.0 / 2.1 | 0690 0505 |  |
| turn 5 exit, right wall | 278.53, 2.48, -1077.02 | 3.4-9.0 | 1.2 / 0.9 | 0512 0513 0514 |  |
| turn 7 towards the Sphere, right wall | 396.57, 2.59, -1255.48 | 12.7-63.9 | 3.8 / 1.9 | 0517 0518 0519 0520 0521 0462 |  |
| turn 9, right wall | 391.62, 1.95, -1407.22 | 5.4-23.4 | 17.1 / 3.6 | 0523 0524 0525 0526 0527 | from the aramco wall (tall boards s 2134 to 2160, both rows end at 2160) in stills 0523, 0525 and 0526 and the cars |
| Sands Avenue, left wall | -36.43, 5.71, -1434.16 | 1.8-5.2 | 6.0 / 3.5 | 0533 0804 0805 0530 | from the cars only, no board edge in the picture |
| turn 10, left wall | -143.41, 6.65, -1488.23 | 12.1-12.1 | 3.4 / 0.7 | 0809 | two cars in one still only: distance +-10 m |
| turn 11, right wall | -236.59, 6.06, -1693.98 | 8.8-32.3 | 2.9 / 2.1 | 0810 0811 0812 |  |
| turn 12 exit | -468.2, 7.2, -1774.46 | 9.1-9.1 | 3.3 / 2.6 | 0293 | one still only |
| Strip north, Lenovo wall, right wall | -656.32, 10.79, -1420.03 | 8.5-8.5 | 1.4 / 0.9 | 0296 | one still only |
| turn 13, right wall | -732.34, 13.33, -1206.84 | 5.5-18.4 | 1.9 / 1.1 | 0105 0106 0827 0828 |  |
| Strip, OpenAI wall, right wall | -771.39, 15.97, -619.19 | 1.5-21.3 | 7.8 / 5.2 | 0109 0110 0111 | place along the wall +-30 m |
| turn 14, high, on the closed Strip | -775.19, 21.81, 258.48 | 1.2-2.4 | 2.8 / 1.1 | 0090 0467 0549 0640 0842 | from the cars only |
| turn 14, low, on the closed Strip | -774.43, 18.74, 114.73 | 1.5-6.2 | 2.5 / 0.9 | 0767 0769 0771 | from the cars only |
| turns 15 and 16, right wall | -635.36, 17.79, 180.18 | 2.4-8.8 | 8.2 / 4.2 | 0123 0124 0126 0318 0319 | from the cars only |
| Harmon, left wall | -282.05, 14.93, 158.61 | 1.4-10.8 | 5.4 / 1.1 | 0845 0846 0847 0848 0323 0325 | from the cars only |
| turn 17, right wall | 142.93, 9.04, 138.5 | 3.6-12.9 | 9.9 / 1.8 | 0479 0480 0481 0435 | solved against the corrected walls that are not live yet (data/geo/pending/track_t17.json): cars moved with the road, painted left edge, the star on the pit entry floor |
| turn 1, low | 442.3, 9.66, -217 | | 28 / 6.9 | 0053 0157 0200 0787 | weak: use as a direction only |
| turn 1, high | 448.6, 36.57, -224.9 | 23.6 | 1.0 | 0056 0660 | from walls and paint |
| pit cable camera | 319.0, 15.48, -68.5 | | 3.5 rms | rewind 0520, 0391 | moves along a cable |

Estimated, not solved: turn 8 (left wall near s 2130 to 2150; 0255, 0256, 0265), pit entry (0376 to 0379) and pit exit (0400), the helicopter's path (its bearing was read from the slope of the road in 0084, 0169, 0697, 0815, +-15 degrees; its height was not).

## Shots

Tightness is start/middle/end in per cent. Several shots of the same camera share the remark on its movement.

| Stills | s | What | Camera | Tightness | Movement |
|---|---|---|---|---|---|
| 0000-0002 | 3 | title |  |  |  |
| 0003-0008 | 6 | heli city |  |  | moving |
| 0009-0013 | 5 | heli pit building, T1 |  |  | moving |
| 0014-0018 | 5 | graphic grid |  |  |  |
| 0019-0023 | 5 | grid close Verstappen, zoom in |  |  |  |
| 0024-0026 | 3 | grid close Russell |  |  |  |
| 0027-0029 | 3 | grid front, low |  |  |  |
| 0030-0030 | 1 | wipe |  |  |  |
| 0031-0033 | 3 | onboard RUS |  |  | moving |
| 0034-0039 | 6 | onboard VER |  |  | moving |
| 0040-0051 | 12 | start static: lights and launch | s 158, right wall, 1.8 m | 10/11/14 | static |
| 0052-0054 | 3 | T1low | outside turn 1, 3 m | 18/18/15 | pan, zoom out at the end |
| 0055-0058 | 4 | T1high | outside turn 1, 30 m |  | almost static |
| 0059-0060 | 2 | T2 | s 469, right wall, 1.8 m | 15/15/70 | pan, whip at the pass |
| 0061-0064 | 4 | T3 | red run-off left of turn 3, 3 m | 12/14/14 | pan through 90 degrees and more |
| 0065-0067 | 3 | T4 | s 773, left wall, 1.1 m | 30/45/13 | whip, then zoom out on the exit |
| 0068-0071 | 4 | Koval | s 1148, right wall, 1.4 m | 15/15/12 | zoom in, whip |
| 0072-0078 | 7 | T5high | above the Pirelli wall, 5 m | 12/20/37 | zoom in, slow pan |
| 0079-0081 | 3 | T5exit | s 1826, right wall, 1.1 m | 8/13/42 | zoom in, whip, zoom out |
| 0082-0088 | 7 | heli Strip T13 to T14 |  |  | moving |
| 0089-0101 | 13 | T14high | closed Strip 151 m past turn 14, 5.8 m | 12/22/21 | long lens, follows the group, zoom in at the corner |
| 0102-0103 | 2 | Harmon Louis Vuitton boards | s 5707, left wall, 1.3 m |  | zoom in all the way |
| 0104-0107 | 4 | T13 | s 3878, right wall, 1.8 m | 18/22/6 | zoom in, pan, zoom out |
| 0108-0111 | 4 | OpenAI | s 4467, right wall, 1.8 m | 13/24/18 | zoom in, whip |
| 0112-0120 | 9 | T14low | same line, about 11 m past the corner, 2.6 m | 9/27/37 | zoom in, very tight at the corner |
| 0121-0122 | 2 | T14low towards the MSC wall | same line, about 11 m past the corner, 2.6 m |  | zoom in, very tight at the corner |
| 0123-0126 | 4 | T16 | s 5354, right wall, 1.8 m | 44/23/23 | pan, very tight |
| 0127-0130 | 4 | Harmon | s 5707, left wall, 1.3 m | 14/20/30 | zoom in all the way |
| 0131-0135 | 5 | T17 | s 6115, right wall, 2.1 m | 16/12/19 | held, then zoom in and whip |
| 0136-0138 | 3 | start | s 158, right wall, 1.8 m |  | static |
| 0139-0141 | 3 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0142-0143 | 2 | onboard RUS |  |  | moving |
| 0144-0144 | 1 | T16 | s 5354, right wall, 1.8 m |  | pan, very tight |
| 0145-0148 | 4 | Harmon | s 5707, left wall, 1.3 m |  | zoom in all the way |
| 0149-0154 | 6 | T17 | s 6115, right wall, 2.1 m | 11/16/42 | held, then zoom in and whip |
| 0155-0160 | 6 | T1low | outside turn 1, 3 m | 15/16/26 | pan, zoom out at the end |
| 0161-0163 | 3 | T2 | s 469, right wall, 1.8 m | 14/20/78 | pan, whip at the pass |
| 0164-0166 | 3 | T3 | red run-off left of turn 3, 3 m | 12/21/53 | pan through 90 degrees and more |
| 0167-0173 | 7 | heli Strip |  |  | moving |
| 0174-0182 | 9 | T14high | closed Strip 151 m past turn 14, 5.8 m |  | long lens, follows the group, zoom in at the corner |
| 0183-0186 | 4 | T16 | s 5354, right wall, 1.8 m |  | pan, very tight |
| 0187-0190 | 4 | Harmon | s 5707, left wall, 1.3 m |  | zoom in all the way |
| 0191-0195 | 5 | T17 | s 6115, right wall, 2.1 m |  | held, then zoom in and whip |
| 0196-0203 | 8 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0204-0205 | 2 | T2 | s 469, right wall, 1.8 m |  | pan, whip at the pass |
| 0206-0209 | 4 | onboard RUS |  |  | moving |
| 0210-0210 | 1 | wipe |  |  |  |
| 0211-0215 | 5 | T17 | s 6115, right wall, 2.1 m | 24/46/24 | held, then zoom in and whip |
| 0216-0227 | 12 | T1low | outside turn 1, 3 m | 17/28/27 | pan, zoom out at the end |
| 0228-0231 | 4 | T3 | red run-off left of turn 3, 3 m | 11/26/6 | pan through 90 degrees and more |
| 0232-0245 | 14 | T5high | above the Pirelli wall, 5 m | 5/16/31 | zoom in, slow pan |
| 0246-0250 | 5 | T5exit | s 1826, right wall, 1.1 m | 16/11/53 | zoom in, whip, zoom out |
| 0251-0254 | 4 | T7 | s 2044, right wall, 1.6 m | 18/31/17 | zoom in, whip, opens to 61-64 degrees for the Sphere |
| 0255-0257 | 3 | T8 | left wall near s 2130 to 2150 (estimated) | 28/28/47 | pan |
| 0258-0263 | 6 | replay high moving camera T7 to T9 |  |  |  |
| 0264-0264 | 1 | wipe |  |  |  |
| 0265-0267 | 3 | replay T8 | left wall near s 2130 to 2150 (estimated) |  | pan |
| 0268-0270 | 3 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0271-0273 | 3 | Koval | s 1148, right wall, 1.4 m |  | zoom in, whip |
| 0274-0281 | 8 | T5high | above the Pirelli wall, 5 m |  | zoom in, slow pan |
| 0282-0286 | 5 | T5exit | s 1826, right wall, 1.1 m |  | zoom in, whip, zoom out |
| 0287-0291 | 5 | T7 and Sphere | s 2044, right wall, 1.6 m |  | zoom in, whip, opens to 61-64 degrees for the Sphere |
| 0292-0293 | 2 | T12 | outside turn 12, 1.8 m |  | pan, holds the exit |
| 0294-0297 | 4 | Lenovo | s 3652, right wall, 1.7 m |  | zoom in |
| 0298-0309 | 12 | onboard HAD |  |  | moving |
| 0310-0317 | 8 | T14low | same line, about 11 m past the corner, 2.6 m |  | zoom in, very tight at the corner |
| 0318-0320 | 3 | T16 | s 5354, right wall, 1.8 m |  | pan, very tight |
| 0321-0325 | 5 | Harmon | s 5707, left wall, 1.3 m |  | zoom in all the way |
| 0326-0330 | 5 | T17 | s 6115, right wall, 2.1 m | 26/41/77 | held, then zoom in and whip |
| 0331-0332 | 2 | onboard HAD |  |  | moving |
| 0333-0333 | 1 | T4 whip | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0334-0337 | 4 | Koval | s 1148, right wall, 1.4 m |  | zoom in, whip |
| 0338-0345 | 8 | T5high | above the Pirelli wall, 5 m |  | zoom in, slow pan |
| 0346-0350 | 5 | T5exit | s 1826, right wall, 1.1 m |  | zoom in, whip, zoom out |
| 0351-0354 | 4 | T7 | s 2044, right wall, 1.6 m |  | zoom in, whip, opens to 61-64 degrees for the Sphere |
| 0355-0362 | 8 | replay T14high (360 side-on) | closed Strip 151 m past turn 14, 5.8 m |  | long lens, follows the group, zoom in at the corner |
| 0363-0368 | 6 | replay onboard PER |  |  | moving |
| 0369-0372 | 4 | stopped car of Perez, hand camera |  |  |  |
| 0373-0375 | 3 | T17 pit entry, low | s 6115, right wall, 2.1 m |  | held, then zoom in and whip |
| 0376-0379 | 4 | pit entry, high |  |  |  |
| 0380-0381 | 2 | pit lane entrance |  |  |  |
| 0382-0384 | 3 | pit cable camera over the pit lane |  |  |  |
| 0385-0389 | 5 | box Red Bull |  |  |  |
| 0390-0390 | 1 | box Ferrari |  |  |  |
| 0391-0399 | 9 | pit cable camera |  |  |  |
| 0400-0403 | 4 | pit exit, low |  |  |  |
| 0404-0409 | 6 | Sands | s 2651, left wall, 2.1 m |  | zoom in, whip |
| 0410-0412 | 3 | T11 | s 2993, right wall, 1.7 m |  | zoom in, pan |
| 0413-0427 | 15 | onboard HAM |  |  | moving |
| 0428-0435 | 8 | T17 pit entry, side-on at the end | s 6115, right wall, 2.1 m | 10/7/42 | held, then zoom in and whip |
| 0436-0442 | 7 | replay onboard LIN |  |  | moving |
| 0443-0453 | 11 | box Ferrari |  |  |  |
| 0454-0454 | 1 | wipe |  |  |  |
| 0455-0461 | 7 | heli city |  |  | moving |
| 0462-0465 | 4 | T7 and Sphere | s 2044, right wall, 1.6 m |  | zoom in, whip, opens to 61-64 degrees for the Sphere |
| 0466-0472 | 7 | T14high | closed Strip 151 m past turn 14, 5.8 m |  | long lens, follows the group, zoom in at the corner |
| 0473-0473 | 1 | wipe |  |  |  |
| 0474-0476 | 3 | Harmon | s 5707, left wall, 1.3 m |  | zoom in all the way |
| 0477-0482 | 6 | T17 | s 6115, right wall, 2.1 m | 13/14/63 | held, then zoom in and whip |
| 0483-0491 | 9 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0492-0495 | 4 | T3 | red run-off left of turn 3, 3 m |  | pan through 90 degrees and more |
| 0496-0498 | 3 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0499-0504 | 6 | onboard ANT |  |  | moving |
| 0505-0510 | 6 | T5high | above the Pirelli wall, 5 m | 12/11/23 | zoom in, slow pan |
| 0511-0516 | 6 | T5exit | s 1826, right wall, 1.1 m | 31/50/9 | zoom in, whip, zoom out |
| 0517-0522 | 6 | T7 and Sphere | s 2044, right wall, 1.6 m | 12/37/11 | zoom in, whip, opens to 61-64 degrees for the Sphere |
| 0523-0528 | 6 | T9 | s 2270, right wall, 1.2 m | 16/18/28 | pan, holds the exit |
| 0529-0533 | 5 | Sands | s 2651, left wall, 2.1 m | 19/20/23 | zoom in, whip |
| 0534-0534 | 1 | wipe |  |  |  |
| 0535-0548 | 14 | onboard RUS |  |  | moving |
| 0549-0556 | 8 | T14high | closed Strip 151 m past turn 14, 5.8 m | 13/15/24 | long lens, follows the group, zoom in at the corner |
| 0557-0560 | 4 | T16 | s 5354, right wall, 1.8 m |  | pan, very tight |
| 0561-0568 | 8 | T17 | s 6115, right wall, 2.1 m | 11/11/62 | held, then zoom in and whip |
| 0569-0575 | 7 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0576-0577 | 2 | T2 | s 469, right wall, 1.8 m |  | pan, whip at the pass |
| 0578-0581 | 4 | T3 | red run-off left of turn 3, 3 m |  | pan through 90 degrees and more |
| 0582-0583 | 2 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0584-0585 | 2 | Koval | s 1148, right wall, 1.4 m |  | zoom in, whip |
| 0586-0587 | 2 | Harmon | s 5707, left wall, 1.3 m |  | zoom in all the way |
| 0588-0592 | 5 | T17 | s 6115, right wall, 2.1 m |  | held, then zoom in and whip |
| 0593-0598 | 6 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0599-0606 | 8 | onboard RUS |  |  | moving |
| 0607-0608 | 2 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0609-0612 | 4 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0613-0615 | 3 | T2 | s 469, right wall, 1.8 m |  | pan, whip at the pass |
| 0616-0618 | 3 | T3 | red run-off left of turn 3, 3 m |  | pan through 90 degrees and more |
| 0619-0621 | 3 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0622-0625 | 4 | Koval | s 1148, right wall, 1.4 m |  | zoom in, whip |
| 0626-0633 | 8 | T5high | above the Pirelli wall, 5 m |  | zoom in, slow pan |
| 0634-0641 | 8 | T14high | closed Strip 151 m past turn 14, 5.8 m | 14/16/30 | long lens, follows the group, zoom in at the corner |
| 0642-0644 | 3 | T16 | s 5354, right wall, 1.8 m |  | pan, very tight |
| 0645-0649 | 5 | Harmon | s 5707, left wall, 1.3 m | 12/14/14 | zoom in all the way |
| 0650-0653 | 4 | T17 | s 6115, right wall, 2.1 m |  | held, then zoom in and whip |
| 0654-0656 | 3 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0657-0661 | 5 | T1high | outside turn 1, 30 m |  | almost static |
| 0662-0664 | 3 | T2 | s 469, right wall, 1.8 m |  | pan, whip at the pass |
| 0665-0666 | 2 | T3 | red run-off left of turn 3, 3 m |  | pan through 90 degrees and more |
| 0667-0669 | 3 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0670-0671 | 2 | Koval | s 1148, right wall, 1.4 m |  | zoom in, whip |
| 0672-0677 | 6 | onboard VER |  |  | moving |
| 0678-0679 | 2 | T5high | above the Pirelli wall, 5 m |  | zoom in, slow pan |
| 0680-0680 | 1 | wipe |  |  |  |
| 0681-0681 | 1 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0682-0685 | 4 | Koval | s 1148, right wall, 1.4 m |  | zoom in, whip |
| 0686-0694 | 9 | T5high | above the Pirelli wall, 5 m | 17/16/34 | zoom in, slow pan |
| 0695-0699 | 5 | heli T5 exit |  |  | moving |
| 0700-0706 | 7 | replay T7 and Sphere | s 2044, right wall, 1.6 m |  | zoom in, whip, opens to 61-64 degrees for the Sphere |
| 0707-0708 | 2 | T9 | s 2270, right wall, 1.2 m |  | pan, holds the exit |
| 0709-0716 | 8 | replay T8 | left wall near s 2130 to 2150 (estimated) |  | pan |
| 0717-0722 | 6 | box Ferrari garage |  |  |  |
| 0723-0726 | 4 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0727-0728 | 2 | T2 | s 469, right wall, 1.8 m |  | pan, whip at the pass |
| 0729-0731 | 3 | T3 | red run-off left of turn 3, 3 m |  | pan through 90 degrees and more |
| 0732-0734 | 3 | T4 | s 773, left wall, 1.1 m | 18/40/17 | whip, then zoom out on the exit |
| 0735-0738 | 4 | Koval | s 1148, right wall, 1.4 m | 10/15/80 | zoom in, whip |
| 0739-0751 | 13 | T5high | above the Pirelli wall, 5 m |  | zoom in, slow pan |
| 0752-0758 | 7 | replay heli T5 |  |  | moving |
| 0759-0763 | 5 | box Wolff on the pit wall |  |  |  |
| 0764-0765 | 2 | onboard NOR |  |  | moving |
| 0766-0772 | 7 | T14low | same line, about 11 m past the corner, 2.6 m | 15/20/29 | zoom in, very tight at the corner |
| 0773-0773 | 1 | T16 | s 5354, right wall, 1.8 m |  | pan, very tight |
| 0774-0777 | 4 | T16 | s 5354, right wall, 1.8 m |  | pan, very tight |
| 0778-0786 | 9 | T17 | s 6115, right wall, 2.1 m | 14/13/14 | held, then zoom in and whip |
| 0787-0793 | 7 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0794-0796 | 3 | T2 | s 469, right wall, 1.8 m |  | pan, whip at the pass |
| 0797-0799 | 3 | T3 | red run-off left of turn 3, 3 m |  | pan through 90 degrees and more |
| 0800-0802 | 3 | T4 | s 773, left wall, 1.1 m |  | whip, then zoom out on the exit |
| 0803-0807 | 5 | Sands | s 2651, left wall, 2.1 m | 41/17/10 | zoom in, whip |
| 0808-0809 | 2 | T10 | s 2769, left wall, 1.9 m | 8/8/40 | pan |
| 0810-0812 | 3 | T11 | s 2993, right wall, 1.7 m | 7/30/20 | zoom in, pan |
| 0813-0820 | 8 | heli T11 to T12 |  |  | moving |
| 0821-0823 | 3 | Lenovo | s 3652, right wall, 1.7 m | 14/20/24 | zoom in |
| 0824-0829 | 6 | T13 | s 3878, right wall, 1.8 m | 13/13/18 | zoom in, pan, zoom out |
| 0830-0843 | 14 | T14high (cars at s 4400 at first, fov 0.44) | closed Strip 151 m past turn 14, 5.8 m | 19/19/43 | long lens, follows the group, zoom in at the corner |
| 0844-0848 | 5 | Harmon | s 5707, left wall, 1.3 m | 19/28/37 | zoom in all the way |
| 0849-0854 | 6 | T17 | s 6115, right wall, 2.1 m | 20/26/45 | held, then zoom in and whip |
| 0855-0859 | 5 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0860-0868 | 9 | onboard RUS |  |  | moving |
| 0869-0877 | 9 | T1low | outside turn 1, 3 m |  | pan, zoom out at the end |
| 0878-0882 | 5 | Koval | s 1148, right wall, 1.4 m |  | zoom in, whip |
| 0883-0891 | 9 | heli fireworks |  |  | moving |
| 0892-0894 | 3 | finish line, flag |  |  |  |
