"""McLaren MCL40. tools/bl blender/cars/mclaren/build.py [-- 0,1,2]"""
import json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'lib')]
from f1base import spec, build, materials
import shape, wheel_layout

S = spec.merge(spec.DEFAULT, shape.plain(shape.SPEC)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True); A = OUT
k = list(shape.SPEC['body']['tracks']); S['body']['tracks'] = {**{i: S['body']['tracks'][i] for i in k}}                      # surface order is the order in shape.py
S['cockpit']['layout'] = wheel_layout.LAYOUT
materials.T['M_Livery'] = ((.94, .94, .94), *materials.T['M_Livery'][1:])                 # papaya and white as bright as in the floodlit frames
materials.T['M_LiverySatin'] = ((.94, .94, .94), 0, .40, .65, .12, {'spec': .25})
materials.T['M_LiveryCut'] = materials.T['M_Livery']                     # painted parts that only one driver has: the other driver's livery is transparent there
materials.T['M_CockpitDark'] = ((.35, .35, .35), 0, .7, 0, 0, {'tex': 'carbon', 'spec': .10})
materials.T['M_Led'] = ((.8, .8, .85), 0, .3, 0, 0, {'emit': ((1., .97, 1.), 3.)})
try: import parts; KW = parts.kwargs(S)
except ImportError: KW = {}
car = build.Car(S, **KW); car.save_atlas(os.path.join(OUT, 'atlas.npz'))
maps = {'M_Livery': f'{A}/mclaren_1_livery_1k.webp', 'M_Livery_orm': f'{OUT}/livery_orm.webp', 'M_Helmet': f'{A}/mclaren_1_helmet.webp'}; maps |= {'M_LiverySatin': maps['M_Livery'], 'M_LiverySatin_orm': maps['M_Livery_orm'], 'M_LiveryCut': maps['M_Livery'], 'M_LiveryCut_orm': maps['M_Livery_orm'], 'M_WheelFace': f'{HERE}/tex/wheel_face.webp', 'M_Button': f'{HERE}/tex/buttons.webp', 'M_GloveLabel': f'{HERE}/tex/gloves.webp'}; maps = {k: v for k, v in maps.items() if os.path.exists(v)}
def patch_glb(path, fix):
    """Change the JSON part of a GLB: things the shared exporter has no switch for."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); fix(j); q = json.dumps(j, separators=(',', ':')).encode(); q += b' '*(-len(q) % 4); r = b[20+n:]
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20+len(q)+len(r)) + struct.pack('<I4s', len(q), b'JSON') + q + r)


def fix(j, lod):
    for m in j['materials']:
        if m.get('name') == 'M_LiveryCut' and lod < 2: m['alphaMode'] = 'MASK'; m['alphaCutoff'] = .5
    if lod == 2:                                                            # far away the paint becomes one mesh with one of these materials: make them equal
        main = next(m for m in j['materials'] if m['name'] == 'M_Livery')
        for m in j['materials']:
            if m['name'] in ('M_LiverySatin', 'M_LiveryCut'): n = m['name']; m.clear(); m.update(json.loads(json.dumps(main)), name=n)
    for n in j['nodes']:
        if n.get('name') == 'cam_tcam': n['extras']['yawDeg'] = S['details']['tcam']['yaw']


for lod in map(int, (build.argv() or ['0,1,2'])[0].split(',')): car.export(lod, maps=maps); patch_glb(os.path.join(OUT, f'mclaren_lod{lod}.glb'), lambda j: fix(j, lod))
car.manifest({'1': {'tcam': 'yellow', 'suit': '#ff7c12', 'glove': '#121316', 'helmet': 'mclaren_1_helmet.webp'}, '81': {'tcam': 'black', 'suit': '#ff7c12', 'glove': '#121316', 'helmet': 'mclaren_81_helmet.webp'}},
             sources=['research/cars/mclaren/dossier.md', 'research/cars/mclaren/spec.json', 'research/cars/mclaren/photos/photos.csv', 'research/cars/regs/regs2026.md'],
             approximations=['Silhouette, wheel positions and wing outlines were read from 8 photographs with solved cameras (6.6 mm rms), assuming a 3250 mm wheelbase',
                             'Each car has its own floor board (Norris the newer one, Piastri the older one with a separate front strip), outlines read from side photographs; far away both show the newer one',
                             'The steering wheel is laid out from the T-camera picture; the controls hidden by the helmet and the hands are by eye',
                             'Not measured: body cross-sections between the silhouettes, wing section thickness and camber, lower floor-board slats, halo plan shape, suspension pickups inside the body, underfloor and diffuser',
                             'The flap angles and hinge lines are estimated from pictures', 'Paint colours are matched by eye to night photographs; small print and the backs of both helmets are approximate'])
print(car.size(), 'tolerances mm', car._tol)
