"""Neutral demo car. tools/bl blender/lib/demo/build.py [-- lods]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from f1base import spec, build

O = os.path.join(build.ROOT, 'blender', 'lib', 'demo', 'out'); car = build.Car(spec.merge(spec.DEFAULT, {'cockpit': {'glove_label': 'VEGAS 26'}})); a = build.argv(); build.OUT = build.LIVE; T = os.path.join(build.OUT, 'demo_1_livery_1k.webp'); maps = {'M_Livery': T, 'M_Livery_orm': os.path.join(O, 'livery_orm.webp'), 'M_Helmet': os.path.join(build.OUT, 'demo_1_helmet.webp')}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
for l in map(int, a[0].split(',') if a else (0, 1, 2)): car.export(l, maps=maps)
car.save_atlas(os.path.join(build.ROOT, 'blender', 'lib', 'demo', 'out', 'atlas.npz'))
car.manifest({'1': {'tcam': 'black', 'helmet': 'demo_1_helmet.webp'}, '2': {'tcam': 'yellow', 'helmet': 'demo_2_helmet.webp'}}, sources=['blender/lib/f1base neutral 2026 car built to research/cars/regs/regs2026.json'], approximations=['Neutral shape and livery: not a real team'])
print(car.size(), 'tolerances mm', car._tol, 'atlas', round(car.atlas_mm), 'mm')
