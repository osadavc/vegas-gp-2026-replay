"""Quick look at the exported parts in Blender (EEVEE, plain light): tools/bl check.py out.png "s,d,h,s2,d2,h2,fov" ... looks from the first point to the second (track frame)."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for p in ('road', 'walls', 'rig', 'stands'):
    f = f'{HERE}/build/circuit_{p}.glb'
    if os.path.exists(f): bpy.ops.import_scene.gltf(filepath=f)
S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x, S.render.resolution_y = 1280, 720; S.eevee.taa_render_samples = 16; S.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.08, .085, .1, 1)
for e, r in (((.7, .3, 0), 2.6), ((.6, -.5, 2.2), 1.6)): l = bpy.data.lights.new('s', 'SUN'); l.energy = r; o = bpy.data.objects.new('s', l); o.rotation_euler = e; S.collection.objects.link(o)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; c.clip_end = 4000; c.sensor_fit = 'VERTICAL'
b = lambda v: Vector((v[0], -v[2], v[1]))
for i, q in enumerate(a[1:]):
    s, d, h, s2, d2, h2, fov = map(float, q.split(',')); p, t = b(P(s, d, h)), b(P(s2, d2, h2)); co.location = p; co.rotation_euler = (t-p).to_track_quat('-Z', 'Y').to_euler(); c.angle_y = math.radians(fov); S.render.filepath = a[0].replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True)
