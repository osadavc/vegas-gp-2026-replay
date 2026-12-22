# Alpine A526, Las Vegas Grand Prix, 19-21 November 2026

Photos are in `photos/`; `photos.csv` has the source link of each one. Dimensions with tags and errors are in `spec.json` (80 scaled, 28 estimated, 2 measured). Solved cameras are in `measure/cams.json`; those for the T-camera, the TV shots, the close three-quarter photo and the overhead photo are in `measure/cameras_close.json`. `measure/spec_close_views.py` holds the numbers of the close-view round.

## Who drove

| Car | Driver | T-cam | Result (`public/data/race.json`) |
|---|---|---|---|
| 10 | Pierre Gasly | black | started 8th, finished 5th |
| 43 | Franco Colapinto | yellow | started 9th, finished 6th |

T-camera colours are read from Las Vegas photos and from the two qualifying stills.

## The car

- Chassis A526, Mercedes power unit. Pull-rod front and push-rod rear suspension.
- No new parts in Las Vegas: the FIA car presentation document (page 18) says "No updates submitted for this event." <https://www.fia.com/system/files/decision-document/2026_las_vegas_grand_prix_-_car_presentation_submissions.pdf>. Its drawing is a generic car and was not used for the shape.
- Both cars have the same bodywork. Only number, helmet and T-camera differ.
- Wheelbase 3400 mm is assumed (the regulation maximum). The ratio to the tyre height in three side photos supports it, but Alpine publishes no figure.

## Shape, and where it comes from

- Side profile, engine cover, fin, halo, wings: scaled from photos with solved cameras. Camera error is 2 to 6 mm rms; the overhead photo is only good to about 25 mm, and up to 30 mm across the car.
- Nose: wide and boxy. Half width 116 mm at the tip, 176 mm at the front axle, underside at z 196 (front telephoto and close three-quarter photo).
- Sidepod: triangulated from two photos of the left side, checked on the right side to about 5 pixels. Slim pink side, bare carbon ramp behind a blue shoulder, wide low inlet with a black mouth and about 40 mm of bare carbon on its lip. Strong undercut between x 1500 and 1950. The tail is wide in bare carbon behind the pink band.
- Cockpit sides: low rim (z 674 in front, 662 beside the driver), then an outer blue panel that rises to about z 818 at x 1590, takes in the halo's rear feet and runs down to the engine cover. Front end and width are fitted to the T-camera stills of both cars.
- Halo: a raised pink strip lies over the hoop with a black front lip 11 to 20 mm high; the bare inner face has a crease with the sponsors on the band below it.
- Engine cover: saw-tooth fin with the number; airbox is a wide rounded rectangle, black lip, two inner vanes, small horn winglets. The T-camera bar has three short masts.
- Front wing: three elements. An open slot with five small brackets lies between the two flaps. Two thin J-shaped hangers. The endplate curls outwards towards the top and carries a nearly rectangular blade, about 180 mm deep, on its outside. The two flaps move; the angle is estimated.
- Rear wing: three elements on two pylons 15 mm thick, deep narrow actuator pod, dark corner fillets with ring stickers. In straight mode the trailing edge of the rear flaps drops (one photo of car 43); the angle is estimated.
- Rear end: crash box from z 258 to 440 with SEALSQ on both sides; the light is an upright oval ring of 84 x 110 mm on a plate.
- Mirrors: rounded boxes in bare carbon, y 488 to 680, z 668 to 743, on flat stays with THE VENETIAN RESORT on top and RS TURBO 3E in front.
- Boards: a tall front blade, a panel with MAVIS.COM and three overlapping shingles below it.
- Wheels: closed dark front covers with two printed rings, open rear wheels with one, yellow-green nuts on both sides.

## Livery in Las Vegas

- A one-off scheme, also used in Qatar and Abu Dhabi: more pink, with metallic blue on top.
- Side: BWT, MSC, ADA, Change the World, Delphi, Mission, Trak Racer, JAAQ, businessolver, eni with the dog, mercado libre, avature, MODO, INDRA, Eurodatacar, SEALSQ.
- Nose from the tip up: bare carbon, a rounded blue cap with the white Alpine arrow, then the pink field with eni, MSC, Pirelli, Arctic Wolf, Cato Networks, BWT, number, a wide ALPINE wordmark and two BWT panels in front of the cockpit. A bare carbon strip of about 28 mm separates pink and blue along the edge.
- Wishbones: white ALPINE on the front upper arms.
- Colours in the model are set so that the picture in the app lies near the TV picture: pink #ee76bd, blue #0562b4 with a metallic finish.
- Halo: pink outside with eni (car's left) and MSC (car's right), read from behind; carbon inside with Adobe, businessolver, RSTURBO 3E, BWT, MOSER.WATCH, INDRA.
- Only in Las Vegas: MAVIS.COM on the board (Valvoline in Qatar) and wheel rings with MODO (plain pink rings in Qatar).

## Helmets

- Gasly: turquoise with fine darker waves and thin white panel lines, white block 10 with a pink edge, navy eni and BWT on the crown, crest, French flag and MOSER.WATCH on the forehead, black visor strip with MSC.
- Colapinto: white with a yellow side field, sky blue and navy rays and a few flecks, yellow 43 on dark blue, yellow eni and navy BWT on the crown (his helmet for the races in the Americas). Seen in a Las Vegas cockpit photo and in the qualifying still.
- Only the right side of each helmet is seen in full; the left side is mirrored.

## What makes it recognisable

Pink sidepods with a huge navy BWT, pink halo and nose field, blue nose cap with the white arrow, metallic blue cover with white eni, black saw-tooth fin with the number, black ramp between pink and blue, yellow MAVIS.COM, violet-blue wheel rings.

## Not certain

- The coloured mirrors in the T-camera stills are read as the sidepod's reflection; the housings are bare carbon in the front photos.
- Never measured: underfloor, inner ducts, rear suspension pick-up points, board width across the car, flap angles in straight mode, position of the front wing flaps along the car better than 25 mm.
- The framed mark in the middle of the halo could not be read; it is drawn as a LAS VEGAS plate.
- The wide wordmark between the number and the halo is thin and unclear in the overhead photo. Its length fits ALPINE, and it is drawn as that on both cars.
- A small mark at the foot of the halo in the close three-quarter photo could not be read and is left out.
- Gasly's visor looks blue and mirrored in one photo; ours is black.
- Gloves: pink on Colapinto in the still; Gasly's look pale pink, so both are pink without lettering.
- Colours are read from photos under stadium lights, so they are close and not paint codes.
- INDRA on the car's right halo leg is clear in single T-camera frames of both cars but does not show in the model's T-camera view. Still to be fixed.
