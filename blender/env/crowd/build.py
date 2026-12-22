"""Build public/models/env/crowd_people.bin: tools/bl blender/env/crowd/build.py
Layout: 'CRWD', u32 JSON length, JSON, padding to 4 bytes, then the binary sections named in JSON.sections ({offset, count, type}).
three.js frame: metres, Y up, a person faces +Z, left = +X, origin on the floor.
"""
import bpy, sys, os, json, struct
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); root = os.path.abspath(os.path.join(here, '../../..'))
import people_mesh as pm, people_anim as pa, pit_anim, staff_anim

bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(os.path.join(here, 'base_bodies.blend')) as (f, t): t.objects = f.objects
for o in t.objects: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()

T = lambda v: (v[0], v[2], -v[1])
blobs, sections, off = [], {}, 0
def put(name, arr):
    global off
    b = arr.tobytes(); b += b'\0' * (-len(b) % 4); sections[name] = dict(offset=off, count=int(arr.size), type=arr.dtype.name); blobs.append(b); off += len(b)

head = dict(bones=pm.BONES, parts=pm.PARTS, regions=pm.REGIONS, rest={}, clips=None, rows={}, meshes=[])
anim = []; rig_of = {}
for sex in ('male', 'female'):
    r, lods = pm.stream(sex, ['near', 'mid', 'close']); rg = pa.Rig(r)
    rest = {}
    for b in pm.BONES:
        k = {'pelvis': 'pelvis', 'spine': 'spine', 'chest': 'chest', 'neck': 'neck', 'head': 'head'}.get(b)
        if k: rest[b] = rg.j[k]
        elif b == 'prop': rest[b] = np.zeros(3)
        else: rest[b] = rg.side({'clav': 'clav', 'uarm': 'shoulder', 'farm': 'elbow', 'hand': 'wrist', 'thigh': 'hip', 'shin': 'knee', 'foot': 'ankle'}[b[:-1]], 1 if b[-1] == 'L' else -1)
    head['rest'][sex] = [[round(float(c), 5) for c in T(rest[b])] for b in pm.BONES]
    rows, table = pa.bake(rg, pm.BONES); head['clips'] = table; head['rows'][sex] = len(anim); anim += rows; rig_of[sex] = rg
    hc = (0, -.045 * r['scale'] if sex == 'male' else -.05 * r['scale'], 1.585 * r['scale'] if sex == 'male' else 1.548 * r['scale']); head.setdefault('headCentre', {})[sex] = [round(float(c), 5) for c in T(hc)]
    for lod, (V, F) in zip(('near', 'mid', 'close'), lods):
        n = f'{sex}_{lod}'; q = lambda a: np.clip(np.round(np.array(a) * 127), -127, 127).astype(np.int8)
        put(n + '_pos', np.array([T(v[0]) for v in V], np.float32)); put(n + '_heavy', np.array([T(v[1]) for v in V], np.float32))
        put(n + '_nrm', np.array([(*q(T(v[2])), int(round(v[8] * 127))) for v in V], np.int8))
        put(n + '_uv', np.array([v[3] for v in V], np.float32))
        put(n + '_id', np.array([(v[6], v[7], v[4], 0) for v in V], np.uint8))
        put(n + '_skin', np.array([(v[5][0][0], v[5][1][0], round(v[5][0][1] * 255), round(v[5][1][1] * 255)) for v in V], np.uint8))
        put(n + '_tri', np.array(F, np.uint16))
        head['meshes'].append(dict(name=n, sex=sex, lod=lod, vertices=len(V), triangles=len(F)))
# Pit stop and staff poses: male skeleton only (helmets and overalls hide the difference), absolute row numbers.
rows, table = pa.bake(rig_of['male'], pm.BONES, lambda r: pit_anim.clips(r) + staff_anim.clips(r)); head['pitClips'] = [dict(c, start=c['start'] + len(anim)) for c in table]; anim += rows
a = np.array([[c for qk, p in row for c in (*T(qk[:3]), qk[3], *T(p), 0.0)] for row in anim], np.float32); put('anim', a.astype(np.float16))
head['animRows'] = a.shape[0]; head['animWidth'] = a.shape[1] // 4; head['sections'] = sections
js = json.dumps(head, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out = os.environ.get('CROWD_OUT') or os.path.join(root, 'public/models/env/crowd_people.bin')
with open(out, 'wb') as fh: fh.write(b'CRWD' + struct.pack('<I', len(js)) + js + b''.join(blobs))
print('WROTE', out, os.path.getsize(out), 'rows', a.shape)
