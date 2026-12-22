# Audi R26 at the 2026 Las Vegas Grand Prix

Drivers: Gabriel Bortoleto (5, yellow T-camera) and Nico Hulkenberg (27, black T-camera). The T-camera colours are the same in every Las Vegas photo and in
the qualifying highlights (0:40 to 0:43). `docs/CONTRACTS.md` expects black on "the first car", so the manifest sets it per driver.

## What raced in Las Vegas

- Chassis R26 in the Baku specification (14 changed parts, September 2026): squarer nose, front wing with a stronger outboard upsweep, larger dive plane,
  smaller front-wing actuator pods, fuller lower sidepod front, more downwash, new floor boards and longer stays, trimmed rear-wing trailing edge.
- Audi declared one new part for Las Vegas: a rear brake duct deflector, "Circuit Specific - Drag Range" (FIA submission, page 16).
- Cooling fully closed: no louvres, shoulder exits blanked (they are open in the COTA photos).
- Standard season livery. No Las Vegas special livery or helmets were found; the special ones belong to Singapore and Sao Paulo.
- Differences between the studio car (audif1.com) and the Las Vegas car, all followed in the artwork: "LBX" instead of "Libertex" on the nose; bp flower
  behind the "bp" letters; white "Revolut" on the rear endplates; "bp" instead of Castrol on the halo's top left; BRAUN on the headrest; airbox struts bare grey
  instead of red; one tall floor board instead of slats.

## How it was measured

1. Side, top, front, rear and three-quarter views from the team's configurator were solved as one camera set (up to 3 px error; wheelbase 3400 mm as scale).
2. Four photos of the raced car (Mexico, Las Vegas front, COTA rear, Las Vegas straight) were solved together on shared points, mostly within 5 mm.
3. The Las Vegas side photo was fitted separately, including its ride height.
4. Correction (22 December): the studio car stands high and nose-down (ride about 45/91 mm, race 32/52), so every body height read from it, or from race photos tied to its points,
   was too high. `height_correction` in `spec.json` gives the formula; the model applies it. The rear studio camera was also solved again (`measure/refit.py`): it stands at x 9806, not 7187,
   which moved the tail and the rear endplate foot. The front camera still leaves 7 to 9 px at the tyre edges, about +/- 10 mm.
Independent checks agree with the 2026 rules: floor edge 761 mm at x 1320, rear wing half span 575, footplate tips 900.
Cameras and helper scripts: `measure/`. Numbers with tags: `spec.json`. Photos with sources: `photos/photos.csv`.

Video evidence (`research/video/`): `quali2026_highlights` 0:40-0:43 shows both cars head on; `race2026_radio_rewind` 9:58-10:10 is Bortoleto's T-camera
on lap 27 and confirms the halo, mirror-stay, cockpit-side and headrest marks and the crown of his helmet. No other close Audi shot was seen in contact
sheets of the extended highlights, top-10 onboards and radio rewind (sampled every 2 to 4 seconds).

## The raced car in close shots (second round, 22 December)

Race photos show parts that differ from the studio car. They were read from Las Vegas photos 134309 (car 5) and 134312 (car 27), Mexico 134142 and Austin 134058. Scripts: `measure/race/`
(they use the scratch folder of that session for the full-size photos; the photo numbers are in `photos/photos.csv`). Heights here are race heights, no correction needed.

| Part | Value (mm) | How sure |
| --- | --- | --- |
| Engine cover at x 2095 | half width 163 at z 905, flat top 105 at z 985, ridge z 1012; waist 122 at z 805 | outlines in four photos within about 15 |
| Air intake | mouth plane x 1826, inner opening 256 wide, z 834 to 988, widest at z 940; lip 19 deep, 12 thick at the bottom; red from the inner half of the lip | three photos within 8 |
| Roll hoop legs | from (1826, 9, 1001) to (1798, 113, 736), about 14 wide and 26 deep, bare silver | within 10 |
| Camera bar | x 1884 to 1988 (tail to 2038), z 1077 to 1112, half length 133; coloured wrap to 82; three black fins to z 1150 | within 8 |
| Nose pods | centre (-258, 480), chord 148, 31 thick, y 140 to 263, plain, no lens | within 10 |
| Mirror housing | y 481 to 678, z 704 to 753; chord 85 at the inner end, about 15 at the outer end, S-shaped front | four photos solved together, 3 rms; outer end +/- 14 |
| Mirror stay | from (1086, 533, 700) down to a bend at (1158, 530, 585), then a flat foot on the pod from x 1192 to 1345 | same solution |
| Joint between cover and outer sidepod panel | sharp V: (1875, 555, 506), (1950, 550, 463), (2025, 541, 420), (2100, 524, 374), (2250, 524, 326) | two photos; estimated behind x 2175 |
| Halo legs | merge into the shoulder near x 1760 | two photos |
| Front wing endplate | toed: y 662 at x -803, 641 at x -513 (z 210) | two photos, +/- 15 |
| Footplate arch | front edge (640,156) (732,136) (808,187) (842,199) (901,121) as y, z | two photos, +/- 15 |

- Wheel nuts: red teeth on the left, yellow-green on the right (both visible in Las Vegas).
- Cockpit onboard view (`race2026_radio_rewind` 6:04, 9:58; `race2026_top10_onboards`): lens at (1884, 109, 1082), 1.5 degrees to the right, solved from the halo and nose marks.
- FIA badge on the nose flank: two dark ovals with a white band; yellow-green rings on the chassis side at x -142, z 566 and 440.
- Upper front arm: chord 96; "Extreme networks" and the E sign sized from photo 134312.
- Front flap opening is estimated: 20 degrees (28 failed the model checker with this hinge line).

## Rear wing in straight mode

The upper two elements turn together about a line close to their middle: the trailing edge drops and the leading edge rises (The Race, Motorsport.com,
F1technical). Hinge from photos: x 3930, z 915. The opening angle is not published and every photo and video frame found shows the wing closed, so -28 degrees is an
estimate (plausible -22 to -34). One unverified forum post says the direction changed in July.

## Uncertain

- Body heights: about +/- 10 mm after the ride-height correction.
- The seal around the halo mounts is left out.
- Overall length: 5369 +/- 30 mm from photos, 5440 mm published (Wikipedia, no primary source).
- Front-wing heights outboard: +/- 25 mm. Board thickness and the vanes behind it, the inner diffuser and the underfloor: estimated.
- Open angles of the front and rear flaps. Rear suspension arm heights (only the plan view is measured).
- Height of the second aerial: hidden in every calibrated view, so estimated.
- `scaled` values differ in accuracy: mostly within 5 mm where several photos agree, up to 25 mm for single-photo readings.
- Small helmet marks (Porto, Admin By Request, script on the back) are simplified; helmet turntable frames are only 168 px wide.
- Words without a published logo (driver names, LBX, BRAUN, store.audif1.com, FIA) use the closest installed font.

## Sources

Photos: https://www.audi.com/en/images/album/audi-revolut-f1-team-las-vegas-grand-prix-3312 ; https://www.audif1.com/en/news/2026/las-vegas-grand-prix-galleries ;
https://www.audif1.com/en/car/r26 ; https://www.audif1.com/en/car/configurator . Partner marks: https://www.audif1.com/en/partners (outlines traced from the logos there).

Technical: FIA submission https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf ;
https://www.planetf1.com/features/f1-tech-analysis-audi-baku-azerbaijan-upgrade ; https://www.the-race.com/formula-1/gary-anderson-audi-baku-f1-upgrade/ ;
Motorsport.com 10799648 and 10796474 ; https://www.f1technical.net/news/28227 ; https://racer.com/2026/11/20/technical-updates-2026-las-vegas-grand-prix ;
https://www.planetf1.com/features/audi-f1-red-bull-rb22-f1-2026-sidepod-design ; https://www.formuladaily.com/2026-austrian-grand-prix-car-upgrades/ ; Wikipedia "Audi R26".
Rules: `research/cars/regs/regs2026.md`.
