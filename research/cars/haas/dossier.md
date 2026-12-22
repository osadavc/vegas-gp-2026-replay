# Haas VF-26, Las Vegas Grand Prix, 19-21 November 2026

Photos are in `photos/`, numbered; `photos.csv` has every source link. Measurements are in `spec.json`.

## Who drove

| Car | Driver | T-cam | Result |
|---|---|---|---|
| 87 | Oliver Bearman | yellow | started 22nd (power unit penalty), finished 13th |
| 51 | Rafael Camara | black | started 17th, finished 16th (spun after contact with Perez, lap 18) |

- Camara replaced Esteban Ocon. Ocon was dropped after practice in Mexico; Ryo Hirakawa drove there with number 50. Camara made his debut in Sao Paulo and stayed for the rest of the season with number 51.
- Hirakawa drove car 87 in Las Vegas FP1 (photo 16). He is not in qualifying or the race.
- Confirmed by OpenF1 (`data/raw/drivers.json`, `session_result.json`), team recaps, photos and the FORMULA 1 qualifying video.

## Livery in Las Vegas

- No one-off Las Vegas livery. The Race's list of 17 November 2026 does not name Haas; photos and video agree. Only the kerbs carry the card suits.
- White base, black and red graphics, bare carbon below and at the rear. Chassis name VF-26, team name TGR Haas F1 Team.
- Black slanted HAAS on each sidepod, GR on the engine cover. Both read left to right on both sides, so the right side is not a mirror image.
- Red airbox with a black trailing edge and "RUCKUS A BELDEN BRAND". Red stripe with a black line above it from x 1800 to the tail.
- Nose from the tip up: H roundel, PLAY'nGO, HAAS, CommScope, Pirelli, Mphasis, Orion180, UChicago Medicine, Zoomex, HIC, bradesco box, Haas box, US flag, GR Toyota Gazoo Racing, number, red chevron round the black panel ahead of the cockpit.
- Floor boards: ZOOMEX and MGM REWARDS. Front wing endplate: "zone" with a black nicotine warning. Rear wing endplate: PLAY'nGO over SINGHA.

## Helmets

- 51, Camara (Bell): white crown with red airbrushed shading and gold lines, red sides and rear, green, yellow and blue Brazilian bands, red bradesco box on top, HAAS on the rear (photos 12-14, video 11).
- 87, Bearman: silver sixpence night-race helmet with embossed line work, black Haas box on the brow and a white visor strip. The qualifying onboard also shows a blue and white poker-chip graphic on the crown (video 10).

## Shape

- Upgrade history from the FIA car presentation documents. The Monza package changed the sidepods, coke line, front floor, diffuser and engine cover, and narrowed the roll hoop. So launch and Zandvoort pictures are wrong for Las Vegas in those areas. No bodywork changes were declared from Baku to Mexico.
- Las Vegas declaration: a revised rear wing arrangement for the Straight Mode mechanism. It was an evaluation in practice. The race photos and video show the earlier wing: one black "exein" pod on a narrow stalk, flap leading edge lifting, hinge near the trailing edge.
- Push-rod front and rear. For the rear, photos show the rod running from high inboard to low outboard. AMuS wrote pull-rod; Autosport and GPBlog wrote push-rod.
- Front wing: three elements, mainplane drooped in the middle, footplate curled into an arch. The diveplane sat at about z 280 in qualifying and the race, but higher (about z 370) in the wet practice photo of 19 November. Race position used.

## How it was measured

- Cameras were solved by least squares from the 496 mm rims, symmetric points and regulation dimensions: photo 01 (4-8 mm residual), 04 (about 8 mm), 18 (about 5 mm), 30 (about 4 mm), 02 (about 16 mm), 20 (about 13 mm). Photo 04 reads about 21 mm off sideways at the rear wing.
- Of the 113 tagged values in `spec.json`, 39 are scaled from photos, 73 are estimated and 1 is a published figure.
- Points on the left side come from intersecting photo 01 with the mirrored video frame 02. Heights carry about 15 mm of uncertainty, and read 1-2 percent high at the top of the car, which is corrected.

## Recognisability, in order

1. Big black slanted HAAS on a white sidepod.
2. Red airbox with a black slash, RUCKUS lettering.
3. Black and red GR on the engine cover.
4. White nose with a red edge line and the stack of sponsor marks.
5. Red stripe with a black line running down to the carbon tail.
6. Red rear wing with white HAAS, black pod.
7. White halo with HAAS, PLAY'nGO and HIC.
8. Red inner faces of the front wing endplates, white flaps with GR.
9. Yellow T-cam and silver helmet (87), black T-cam and red and white helmet (51).

## Compared with photos after the build

Pictures: 01, 04, 18, 20 through the solved cameras; 05, 26 and the onboards 10, 11 by eye. Sheet: `shots/compare/car_haas.jpg`.

Corrected: airbox paint, halo black band and names, halo leg fairings, wheel faces and nuts, HAAS lettering, black inlet lip, red HAAS on the back of the rear wing.

Still different, largest first:

1. Rear view: the white and red face of the rear wing is shallower than in photo 26 (Miami, a higher wing), the endplate insides are plainer, and the rain light is a ring without the LED housing.
2. Bearman's helmet: ornament simplified, no chrome effect.
3. Dive plane: follows photos 04 and 20; photo 01 shows it higher and further forward.
4. Some sponsor names use system fonts.
5. Underfloor, diffuser, wing sections and suspension pickup points were never measured.

## Uncertain

- Rear view of the Las Vegas specification: no close photo. Built from Miami (26) and video (07).
- Diffuser and underfloor detail.
- Depth of the undercut behind the floor boards.
- Bearman's poker-chip graphic: only seen in video, about 40 pixels wide.
- Whether the "lower rear wing" option in the Belgian FIA document was ever raced. Not modelled.

## Sources

- FIA car presentation submissions 2026: https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf and the same address with `canadian`, `british`, `belgian`, `hungarian`, `italian`, `azerbaijan`, `singapore`, `united_states`, `mexico_city`.
- Haas team news and photos: https://www.haasf1team.com/news
- Launch gallery: https://www.formula1.com, images on media.formula1.com
- FORMULA 1 qualifying highlights: https://www.youtube.com/watch?v=jiBlTDJ-mFw, Radio Rewind: https://www.youtube.com/watch?v=eRZpErDPLa4, TSN extended highlights: https://www.youtube.com/watch?v=PAvR4CCvbPg
- Autosport Las Vegas galleries, The Race (special liveries; rear wing comparison), PlanetF1, GPBlog, the f1technical.net VF-26 thread.
- One Substack article was opened before its robots.txt was checked. The site refuses automated readers, so the copy was deleted and nothing here relies on it.
- Refused requests: racer.com answered 429 and was asked twice more; Wikimedia Commons answered with its rate limit and was asked once more, five minutes later. Neither gave anything used here.
- The robots.txt addresses of cdn-1.motorsport.com and cdn.haasf1team.com answer 403, although the pictures themselves were served. The Haas pictures were fetched before that was known. One more batch of Autosport gallery pictures was fetched from cdn-1.motorsport.com after it was known.

## 23 December: quality round stopped before publishing

The live car is still the one published on 22 December at 19:29. `blender/cars/haas/out/` holds a newer build (22 December 23:53). It passes the validator but is NOT ready: do not run `publish_car.py haas` before the first four points are fixed and the car is built again.

To fix first:
1. T-camera: the lens at [72, 115, 1075] sees the airbox in the lower right corner of the picture. The video (race2026_top10_onboards 0240.50) does not show it.
2. A black line runs through ORION180 on the cockpit rim: the side view paints the edge of the chassis black. Keep it white above z 600.
3. The E mark behind the driver is broken where the pedestal, the shoulder and the hull meet.
4. White faces that must be black: the ring round the front of the cockpit opening, the hull under the airbox inlet, the inner slope of the halo fairing. Part of "emburse" shows on the inside of the right fairing. HIC on the hoop is cut by the black inner face.

Smaller: helmet about 70 mm too far back in photo 01 (estimate); bradesco box on helmet 51 too small; TENEX.AI too thin; red edge of the airbox about 30 px too low at the front in photo 01; rear faces of the rear wing not reworked; wheels and materials (olive front disc, lime nut) not changed.

Changed in this build: halo hoop, pylon and black inner face, leg fairing, cockpit rim, headrest, roll-hoop base, T-camera housing, mirrors, engine cover top line, endplate lower edge, crash structure (rear end at x 4190), top slat of the boards; right side GR traced again from the qualifying side frame; most cockpit lettering moved to points read from photo 01. Read from calibrated pictures with errors of about 10 to 20 mm; everything else is estimated. Not checked: the app itself, speed, z-fighting.

Preview tools are in `blender/cars/haas/preview/` (they still contain paths of a temporary folder).
