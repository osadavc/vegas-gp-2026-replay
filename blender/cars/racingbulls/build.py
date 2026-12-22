"""Racing Bulls VCARB 03. tools/bl blender/cars/racingbulls/build.py [-- lods]   (build, bake, build again; see blender/lib/README.md)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'lib')]
from f1base import spec, build
import shape, parts

S = spec.merge(spec.DEFAULT, shape.SHAPE); car = build.Car(S, override=parts.OVERRIDE, extra=parts.EXTRA, post=parts.post, wheel=parts.wheel); O = build.OUT; car.save_atlas(f'{O}/atlas.npz')
maps = {'M_Livery': f'{O}/racingbulls_30_livery_1k.webp', 'M_Livery_orm': f'{O}/livery_orm.webp', 'M_Helmet': f'{O}/racingbulls_30_helmet.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, maps=maps)
car.manifest({'30': {'tcam': 'yellow', 'suit': '#dfe3ec', 'glove': '#e6e4df', 'helmet': 'racingbulls_30_helmet.webp'}, '41': {'tcam': 'black', 'suit': '#dfe3ec', 'glove': '#e6e4df', 'helmet': 'racingbulls_41_helmet.webp'}},
             sources=['research/cars/racingbulls/dossier.md', 'research/cars/racingbulls/spec.json', 'research/cars/regs/regs2026.md'],
             approximations=['Floor underside, brake ducts and rear suspension links are regulation-shaped estimates', 'Rear flap opening angle (132 deg) is solved from qualifying video, not from a drawing',
                            'Floor edge, footplate arch, padding ramp, mirror arms and nose camera pods are shaped by eye from photos; only their positions come from fitted cameras',
                            'Sponsor marks are redrawn; small text and the RB crest use similar typefaces, not the original artwork'])
print('size', car.size(), 'tol', car._tol, 'atlas', round(car.atlas_mm), 'mm')
