"""Haas VF-26, Las Vegas 2026. tools/bl blender/cars/haas/build.py [-- lods]. Writes only to blender/cars/haas/out; tools/publish_car.py puts it on the site."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'lib')]
from f1base import build
import haas_parts as H

OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
S = H.load(os.path.join(build.ROOT, 'research', 'cars', 'haas', 'spec.json'))
car = build.Car(S, override=H.OVERRIDE, extra=H.EXTRA, post=H.post, wheel=H.wheel)
car.save_atlas(os.path.join(OUT, 'atlas.npz'))
maps = {'M_Livery': 'haas_51_livery_1k.webp', 'M_Livery_orm': 'livery_orm.webp', 'M_Helmet': 'haas_51_helmet.webp'}
maps = {k: os.path.join(OUT, v) for k, v in maps.items() if os.path.exists(os.path.join(OUT, v))}
for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, path=os.path.join(OUT, f'haas_lod{lod}.glb'), maps=maps)
car.manifest({'87': {'tcam': 'yellow', 'helmet': 'haas_87_helmet.webp'}, '51': {'tcam': 'black', 'helmet': 'haas_51_helmet.webp'}},
             sources=['research/cars/haas/spec.json', 'research/cars/haas/dossier.md', 'research/cars/haas/photos/photos.csv', 'research/cars/regs/regs2026.md'],
             approximations=['Underfloor, diffuser and the undercut behind the floor boards were never measured', 'Wing sections were never measured, only their edges', 'Suspension pickup points along the car are assumed; heights come from one front photo',
                             'Opening angles of the wing flaps are assumed', 'Stripe ledge on the engine cover: two photo solutions differ by up to 30 mm', 'Rear view built from Miami photos and Las Vegas video; the red HAAS on the back of the flaps is scaled down to the lower Las Vegas wing',
                             'Dive plane on the front endplate: position from photos 04 and 20 (car 87); a practice photo of car 51 shows it higher and further forward', 'The fairing over the halo legs is shaped by eye from photos 01 and 20',
                             'Bearman\'s helmet: the fine black ornament and the lower half are simplified; the rear of both helmets was only seen from the T-camera'],
             path=os.path.join(OUT, 'haas.json'))
print(car.size(), 'atlas', round(car.atlas_mm), 'mm')
