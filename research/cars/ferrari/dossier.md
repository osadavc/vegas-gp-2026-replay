# Ferrari SF-26 (project 678), Las Vegas Grand Prix, 19-21 November 2026

Numbers live in `spec.json` (written by `mkspec.py`; 5 measured, 57 scaled, 44 estimated; every scaled value names its photo and error). Photos and their links: `photos/photos.csv`. Artwork: `blender/cars/ferrari/livery/`, written by
`blender/cars/ferrari/make_livery.py`; logo shapes in `blender/cars/ferrari/marks/traced.json` were traced from the photos.

## What the car looked like in Las Vegas
- **No one-off livery.** The large white area is the normal 2026 cockpit surround and engine cover. Practice, qualifying and race pictures and video agree.
- **Drivers.** 16 Leclerc: black T-camera. 44 Hamilton: fluorescent yellow T-camera with black ends. Race: Hamilton 7th, Leclerc 10th, after contact with each other.
- **Upgrade.** Only one declared change: "Floor Board, circuit specific, drag range: front floor board elements optimisation, single vertical element" (FIA document below, page 8).
  Practice photos of 16 still show two plates with a slot; qualifying and race video show ONE plate (x 655-815). The model uses one.
- **Marks.** PENNZOIL replaces Shell V-Power on the rear wing endplates and is also on the halo. No cooling louvres. Suits are black with yellow-green.
- **Both cars** have the red stays with BingX, red mirrors with ZYN, and white cockpit sides with CEVA, ambipar and Ray-Ban.

## Shape
- Side outline, plan outline and paint lines were overlaid on three photos with fitted cameras: a Las Vegas left side (16), a Las Vegas overhead (16 and 44) and a Sao Paulo left side (44).
  They agree within about 10-15 mm on the body and 20-30 mm on the floor boards and the underside of the front wing.
- Fin: the top edge drops in five small steps (x 2493, 2589, 2682, 2776, 2866), then a straight red section to (3250, 870), then a raked rear edge to (3310, 660).
- Sidepod: widest 710 mm at x 1700; wide shallow inlet under an overhanging lip; the lower red edge falls from (1124, 600) to (1802, 244), then rises steeply behind x 2615.
- Push rod front and rear.

## Rear wing: the flap flips over
Confirmed on Las Vegas race photos. The flap turns about a fixed line at x 3975, z 911 (12 mm uncertainty) by **-200 degrees (6 uncertainty)**: leading edge up, over and rearward.
Open, it lies upside down with the blue IBM underside facing the sky, up to about 43 mm above the endplate top. Two independent fits (overhead race photo with both cars; a calibrated camera on
a published open-wing photo) give -196 and -205. The 225 degrees quoted in the press does not fit either view.
The front flaps go flatter; the exact angle cannot be read. -17 degrees is an estimate: the turn that brings the measured closed flaps (about 18 degrees at y 300) level.

## Livery
Colours are medians from daylight and floodlit photos, judged to neutral by eye: red `#C8130E` gloss, white `#F2F2EF` gloss, carbon `#141416` satin, HP blue `#1F4FCB`, flap blue `#2B6BE4`.
The white field ends in a red pinstripe (about 18 mm) and a white pinstripe (about 23 mm). The tricolour on the endplates reads green, white, red from left to right on both sides.
Nose marks read from the front; the PERONI panel, halo, mirror and stay marks read from the driver's side.

## Helmets (both Las Vegas specials)
- 16: gloss black, neon yellow-green lines, "Vegas" neon script and BELL oval at the back, crown stripe red (driver's left) and white. The card suits look gold in the reveal photos but
  **green on track** in all video, so the artwork is mostly green with some gold.
- 44: silver glitter with iridescent green, yellow and red panels, black Perplexity mark on the crown, red ends on the visor strip.

## Uncertain
- Front flap open angle; suspension pickup points inside the covers; depth of the undercut and inlet (seen, not measured); floor underside; colours (balanced by eye, no colour reference in any photo).
- Never measured: floor underside, wing section shapes, inner suspension points, cockpit rim height, hub ring and rim disc diameters. The side drawing is the only source for some of these.
- The rear flap's closed leading edge is hidden. Turned back from the open position it lands about 35 mm below the mainplane's trailing edge, which leaves no slot, so one of the two readings is off by about that much.
- Tag check of 22 Dec 2026: heights that had been read on a flat plane were moved to the true depth of the part. The front flap's trailing edge came down by 20-48 mm, the outer mainplane went up by 35 mm, the rain light up by 15 mm and the diffuser roof down by 16 mm.
- Small lettering on the halo top and on the lower chassis is placed from video at 720p to 1080p.
- Fonts are the closest installed match where a mark was too small to trace (ZYN, BingX, Bitdefender, Richard Mille, ambipar, Peroni).

## Corrections made while building (22 Dec 2026, evening)
- The two launch cameras (la_20 front, la_21 rear) had a wrong focal length. Fitted again together, with the body lift and the tyre widths left free: residuals mostly under 5 px of 3200, and the show car
  stands 36.5 mm too high at the rear axle. Tail heights read from la_21 came down by that lift: exhaust centre 496 (was 521), tail box and rain light 344. The front flap came down by 7-11 mm.
- Two Las Vegas photos got a fitted camera for checking (lv_02, lv_07; residuals up to 6 and 10 px of 1000; `blender/cars/ferrari/check/appcams.json`). They are weaker than lv_01 and lv_03.
- Front upper arms, from lv_07 and lv_01: front leg root about (-88, 150, 588), rear leg root about (95, 172, 592), outer end about x 42. The two photos differ by about 20 mm in x. The arms carry "Vantage" lettering.
- The red of the nose stops at about z 247; the chin under it is bare carbon (la_20, lv_02).
- `spec.json` still holds the first readings for these parts; `blender/cars/ferrari/build.py` holds the corrected ones.
- Still estimated: the closed rear flap's leading edge, the front flap's open angle.

## Close-up round (22 Dec 2026, night)
Numbers are design-frame mm, scaled from photos with fitted cameras unless marked otherwise.
- New cameras in `blender/cars/ferrari/check/appcams.json`: `lv_nose` and `lv_side` (Las Vegas, the two good ones), `qa_cock` (Qatar, mostly under 6 px of 1200, two points at 9 and 15), `lv_cock` (under 8 px, one point 16),
  `vid_tcam` (race still 0415, about 12 px of 1280, for viewing only).
- Sidepods and engine cover: shoulder fuller, cover starts 37 mm further forward (x 1790). Points picked in lv_side and lv_nose land within about 10 mm of each other on the new surface.
- Halo is now an own shape: tongue tip (1778, 305, 754), pillar foot (708, 0, 668), HP disc centre (1025, 4, 888). Roll hoop front x 1801 at the top, 1782 at z 770.
- T-camera housing is an own shape: x 1832-1990, y about +-125, z 1085-1112, three fins. Fitting still 0415 gave a lens height, pitch and field of view that agree with the shared lens, so the lens was left alone.
- Front wing endplates triangulated from both sides of one photo: top rear corner (-484, 635, 356), crest z about 380 near x -690, plate leans in to y about 594 at x -808. Residual 12-16 mm; the flange tip only 60 mm.
- Front flaps (x at distance y from the centre line, closed), edges triangulated between lv_side and lv_nose: element 1 leading edge -922 at y 112 to -866 at y 300; element 2 leading edge -826 at y 118, -765 at 250,
  -724 at 330, -683 at 420; trailing edge -723 at 118, -629 at 250, -573 at 338, -553 at 383, -535 at 427. The trailing edge agrees with the triangulated points within 5-8 mm.
- Front wing marks, centre and width: V-Power (-778, 352), 388 wide, from lv_nose and race still 0445; HP on the last flap (-632, 355), 114 wide, from lv_nose and lv_side.
- Marks, panel joints and 35 fasteners were read from the photos as 3D points on the model surface (`blender/cars/ferrari/marks/panel.json`), left side only and mirrored to the right.
- Nose camera pods, mast with two prongs (x -142, z 573-824), mirrors with stays and the upright vanes beside the cockpit are own shapes from the Mexico, Qatar and Las Vegas photos.
- Estimated: T-camera thickness and fin height, nose pod depth, depth of the upright vanes, rear suspension inner ends (moved inwards so that they meet the gearbox), nut and exhaust colour.

## Main sources
- FIA car presentation submissions, Las Vegas: https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf
- Photos: formula1.com, motorsport.com, the-race.com and Ferrari launch images; exact links in `photos/photos.csv`.
- Video stills (`docs/VIDEO.md`): qualifying 107 s, 213 s, 216 s; T10 files 381 s, 393 s, 417 s; race stills 712.3 s, 713.0 s, 716.6 s (`photos/vid_31` to `vid_39`).
