# Aston Martin AMR26, Las Vegas Grand Prix, 19 to 21 November 2026

Cars 14 (Fernando Alonso, yellow T-camera) and 18 (Lance Stroll, black T-camera). All numbers are millimetres in the design frame: x rearward from the front axle, y to the car's left, z up. Values and their tags are in `spec.json`; photo sources are in `photos/photos.csv`.

## The car that raced

- Car as raced: the B-spec that came in Hungary, with the later updates of Zandvoort, Monza, Baku and Austin. The FIA list for Las Vegas says "No updates submitted for this event."
- Livery: one-off with CoreWeave for this race: green, white and black with diamond halftone fades. Acura replaces Honda on this car and on the drivers.
- Cooling in Las Vegas: no louvres on the cover, one tall black slot on each side.
- Rear wing: the front edge of the flap lifts; a carbon arch on the centreline carries the central pivot, with a fairing (arm mark) over the actuator.

What makes it recognisable: 1 green, white and black with halftone fades; 2 black flank with a large white aramco; 3 white fin with CoreWeave; 4 black triangular airbox with upright CW plates; 5 blue aramco flap; 6 one tall black cooling slot per side; 7 black nose with a blue tip; 8 carbon arch on the rear wing.

## How the dimensions were found

- Seven photos were solved together as cameras (marked "solved camera" in `photos/photos.csv`), then edges of the car were read from them. Anchors: tyre sizes and the rule limits.
- Wheelbase: 3400 is the rule maximum. The solve without rule anchors gives its lowest error there (145 at 3400; 169 at 3380; 173 at 3420). That is moderate support, not a measurement, so the tag stays `estimated`.
- Heights: the solve can trade body height against camera tilt. The first result put the rear flap at 949 and the airbox at 1002, against rule heights of about 935 and at least 1011. A correction (`levelling_mm`: body 0 to 13 up, rear wing 7 to 15 down) brings the rear flap to 935, the endplate to 936, the airbox to 1015 and the halo band to 888. The node box of the rear flap reaches higher because of the pivot bracket on top of it.
- Tags in `spec.json`: `scaled` = read from a solved photo, with its error; `measured` = rule or published value; the rest is `estimated`.

## T-camera

- Lens solved from the median of 32 broadcast frames of car 18: x 1845, y 96, z 1091, pitch -17.7, roll -1.3 degrees, small barrel distortion. The app's camera has no roll and no distortion, so it uses the closest fit: x 1853, y 87, z 1091, pitch -17.4, field of view 50.8 (median error 8 pixels at 1080 rows).
- The cockpit edge, mirrors, mirror stays, sidepod front and hoop were reshaped with this camera.

## Livery

- Mark positions were read from photos unwrapped onto the model's surface. Where two race photos show the same mark they agree to about 10 to 20 mm.
- Green: read in 32 T-camera frames of each car. Cockpit sides: hue 162 to 167; hoop: 164 to 169. Paint value `#2b7b64`. Photos show a bluer green (hue 163 to 189) that changes with the light and the grading, so photos and app still differ in hue.
- Hoop lines: lime, hue 84 in the same frames, greener than the lettering.
- Blacks: the paint is `#0d0f11` with roughness 0.24. The broadcast hoop is still darker than the app; the rest comes from the light of the scene.
- Sidepod top: the green lattice and the outlined BOX BOX letters are traced from the pit photo of car 18, unwrapped onto the model. The T-camera pictures of both cars show the letters, the screws and the white front edge within about 5 to 10 mm of that.
- EIGHT SLEEP stands on both front wing pylons, placed from the pit photo.
- Blue of nose, number and CW mark: deep royal blue in the race photos; one graded pit photo shows it lighter.
- Wheels: black rings with CELSIUS twice and LIVE.FIT.GO.; six yellow-green dashes at the front hub, a segmented ring at the rear hub.
- Hoop, cowl, mirror stay and cockpit side marks: each was registered in a median picture of 32 T-camera frames of car 18 and carried onto the model along the camera's line of sight. The marks of car 14 are the same.
- Helmets come from two photos each, the crowns from the T-camera frames. The back below the crown was not seen; it is filled in from the visible design.

## Not known

- Never measured: underfloor, diffuser tunnels, hidden suspension points, wing sections, steering geometry, mass.
- Open flap angles (front 14, rear 30 degrees): no photo of the open wing was found. The front value is where the frontal height is smallest among those tried.
- Mirrors: placed from the T-camera picture; the photos disagree with each other by up to 40 mm in height.
- Helmet height: one position for both drivers. In the frames Alonso sits about 15 mm lower than Stroll.
- Marks on the drivers' gloves and sleeves (seen in the T-camera frames) are left out.
- Small marks set in a close font instead of the original: servicenow, ELEMIS, public.com, TikTok, Cognition, BREITLING, NetApp, zscaler, PIRELLI, FIA, ONDAS, VALHALLA, Ai.R, JCB, CELSIUS, KIRKOSWALD, finetwork, Flexicar, Cetilar.
- Left out: the outer mirror stickers, scrutineering labels.

## Sources

- Team: [CoreWeave livery](https://www.astonmartinf1.com/en-GB/news/announcement/aston-martin-aramco-and-coreweave-pioneer-the-possible-with-las-vegas-grand-prix-livery-takeover), [race page](https://www.astonmartinf1.com/en-GB/races/2026-las-vegas-gp)
- FIA: [car presentation submissions, Las Vegas](https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf)
- Formula 1: [livery gallery](https://www.formula1.com/en/latest/article/gallery-aston-martin-showcase-bespoke-livery-for-las-vegas-grand-prix.7f71lWPYrxvriroCo30iaY), [upgrades](https://www.formula1.com/en/latest/article/a-closer-look-at-aston-martins-major-upgrades-and-the-overall-theme-they-are-chasing.6Ob4CsAvJA3H4ZoB7YYRlk), [Thursday quotes](https://www.formula1.com/en/latest/article/what-the-teams-said-thursday-in-las-vegas-2026.4jnMZFzCSpX9y63f0rmnQW)
- RaceFans: [race pictures](https://www.racefans.net/2026/11/22/2026-las-vegas-grand-prix-in-pictures/), [livery](https://www.racefans.net/2026/11/16/spotlight-aston-martin-reveals-one-off-livery-for-las-vegas-grand-prix/)
- [Acura branding](https://www.grandprix.com/news/acura-replaces-honda-branding-on-aston-martin-for-las-vegas.html), [Speedcafe gallery](https://speedcafe.com/f1-news-2026-las-vegas-grand-prix-williams-aston-martin-livery-new-gallery-pictures-updated/), [The Race, special liveries](https://www.the-race.com/formula-1/f1-all-special-liveries-las-vegas-grand-prix/)
- B-spec: [PlanetF1](https://www.planetf1.com/news/aston-martin-amr26-hungarian-grand-prix-2026-upgrades), [Motorsport Week](https://www.motorsportweek.com/2026/07/24/aston-martin-f1-upgrades/), [F1i](https://f1i.com/news/569660-tech-f1i-aston-martin-details-extensive-amr26-upgrade-package.html/amp), [GPblog](https://www.gpblog.com/en/tech/inside-aston-martins-b-spec-amr26-that-finally-unlocked-alonsos-pace)
- Design background: [PlanetF1, details](https://www.planetf1.com/news/adrian-newey-aston-martin-amr26-f1-2026-design-details), [PlanetF1, analysis](https://www.planetf1.com/aston-martin/aston-martin-amr26-adrian-newey-analysis), [Wikipedia](https://en.wikipedia.org/wiki/Aston_Martin_AMR26), [F1Technical thread](https://www.f1technical.net/forum/viewtopic.php?t=32460)
- Video in the project: `research/video/quali2026_highlights` (70 to 89 s, Alonso on board), `research/video/race2026_radio_rewind` (161 to 176 s, Stroll on board)
