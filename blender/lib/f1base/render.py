"""Consistent studio and night renders of an exported car.
tools/bl blender/lib/f1base/render.py -- <car.glb> <outdir> [--views side,front,...] [--mode studio|night|clay] [--size 1500] [--samples 32] [--open] [--livery atlas.webp] [--compound soft]"""
import math, os, sys
import bpy
from mathutils import Vector, Matrix

# name: (camera position, target, lens mm or ('ortho', width m)) in the car frame: x left, y rearward (Blender), z up, wheelbase centre at the origin
VIEWS = {
 'side':    ((8, .15, .5), (0, .15, .5), ('ortho', 5.7)), 'side_r': ((-8, .15, .5), (0, .15, .5), ('ortho', 5.7)),
 'front':   ((0, -9, .5), (0, 0, .5), ('ortho', 2.2)), 'rear': ((0, 9, .55), (0, 0, .55), ('ortho', 2.2)), 'top': ((0, .15, 9), (0, .15, 0), ('ortho', 5.7)),
 'f34':     ((2.9, -5.2, 1.25), (.05, -.35, .42), 50), 'f34_low': ((2.2, -4.6, .42), (.1, -.6, .42), 40), 'r34': ((2.9, 5.0, 1.35), (0, .55, .45), 50), 'f34_high': ((2.3, -4.2, 2.9), (0, -.2, .35), 48),
 'nose':    ((1.0, -3.6, 1.0), (.05, -1.4, .35), 50), 'pod': ((2.6, -.9, 1.15), (.3, .25, .45), 50), 'pod_f': ((1.5, -2.6, .95), (.35, .1, .45), 60), 'tail': ((1.5, 3.7, 1.2), (.0, 1.7, .5), 48),
 'cockpit_out': ((.75, -1.15, 1.55), (0, .22, .72), 42), 'halo': ((1.5, -1.6, 1.15), (0, .1, .75), 55), 'wheel': ((2.4, -2.3, .5), (.6, -1.7, .34), 60), 'wheel_r': ((2.4, 1.3, .6), (.6, 1.7, .36), 60),
 'rw': ((1.6, 3.2, 1.25), (0, 2.2, .8), 50), 'fw': ((1.7, -3.6, .9), (.35, -2.55, .2), 50), 'eyes': None, 'tcam': None, 'nosecam': None, 'visor': None, 'mirror': None}


def world(mode):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    if mode == 'night': bg.inputs[0].default_value = (.010, .013, .024, 1); bg.inputs[1].default_value = 1.; return
    bg.inputs[0].default_value = (.50, .54, .60, 1) if mode == 'studio' else (.75, .75, .75, 1); bg.inputs[1].default_value = .55


def light(name, loc, target, size, power, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = color; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def stage(mode):
    sc = bpy.context.scene; world(mode); me = bpy.data.meshes.new('ground'); g = 60; me.from_pydata([(-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, g, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('ground', me); sc.collection.objects.link(o)
    m = bpy.data.materials.new('ground'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; me.materials.append(m)
    if mode == 'night':
        b.inputs['Base Color'].default_value = (.028, .028, .031, 1); b.inputs['Roughness'].default_value = .62
        for i, y in enumerate((-9, -3, 3, 9)):
            for x in (-7, 7): light(f'flood{i}{x}', (x, y, 8), (0, y*.7, 0), (1.6, .5), 620, (1, .95, .86))
        light('neon1', (9, 1, 1.6), (0, 0, .5), (9, .5), 260, (1, .12, .55)); light('neon2', (-9, -2, 1.8), (0, 0, .5), (9, .5), 220, (.12, .5, 1)); light('sphere', (2, 13, 4), (0, 0, .5), (5, 5), 420, (1, .62, .2))
    else:
        b.inputs['Base Color'].default_value = (.42, .43, .45, 1) if mode == 'studio' else (.6, .6, .6, 1); b.inputs['Roughness'].default_value = .55
        light('key', (3.6, -3.5, 5.2), (0, 0, .3), (5, 2.2), 420); light('strip', (-4.6, .5, 3.4), (0, 0, .5), (6.5, .9), 260); light('fill', (5.5, 2.5, 1.6), (0, .3, .5), (5.5, 1.1), 130); light('top', (0, .4, 5.2), (0, .4, 0), (1.2, 6.2), 300); light('back', (0, 6.8, 2.6), (0, 0, .6), (4.5, 1.2), 170); light('frontl', (0, -7.5, 2.), (0, 0, .4), (4, 1.), 90)


def camera(view, obs, W, H):
    sc = bpy.context.scene; c = bpy.data.cameras.new(view); o = bpy.data.objects.new(view, c); sc.collection.objects.link(o); sc.camera = o; c.clip_start = .02; c.clip_end = 100
    e = {'eyes': 'cam_cockpit', 'tcam': 'cam_tcam', 'nosecam': 'cam_nose', 'visor': 'cam_visor', 'mirror': 'cam_cockpit'}.get(view)
    if e:
        p = obs[e].matrix_world.translation; aim = Vector((0, -1, -.13 if view in ('eyes', 'visor') else math.tan(math.radians(-17)) if view == 'tcam' else -.02))
        if view == 'mirror': aim = obs['mirror_L'].matrix_world.translation - p
        o.location = p; o.rotation_euler = aim.to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle_y = math.radians({'eyes': 62, 'visor': 56, 'tcam': 49.5, 'nosecam': 60, 'mirror': 14}[view]); return H
    loc, tgt, lens = VIEWS[view]; o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if view == 'top': o.rotation_euler = (0, 0, -math.pi/2)                       # nose to the left, car's left side down like the side view
    if isinstance(lens, tuple): c.type = 'ORTHO'; c.ortho_scale = lens[1]; return int(W * (.30 if view.startswith('side') else .42 if view == 'top' else .62))
    c.lens = lens; return H


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path); return {o.name: o for o in bpy.data.objects}


def swap_image(mat, path):
    m = bpy.data.materials.get(mat)
    if not m or not path: return
    im = bpy.data.images.load(os.path.abspath(path), check_existing=True); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im
    ao = next((n for n in nt.nodes if n.type in ('VERTEX_COLOR', 'ATTRIBUTE')), None)
    if ao: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(ao.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    else: nt.links.new(t.outputs[0], b.inputs['Base Color'])


def clay():
    m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .5, .52, 1); b.inputs['Roughness'].default_value = .38
    d = bpy.data.materials.new('clay_dark'); d.use_nodes = True; d.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.09, .09, .1, 1)
    for me in bpy.data.meshes:
        for i, x in enumerate(me.materials):
            if x: me.materials[i] = m if x.name.split('.')[0] in ('M_Livery', 'M_Helmet', 'M_TCam') else d


def open_flaps(obs):
    for n in ('fw_flap_L', 'fw_flap_R', 'rw_flap'):
        if n in obs: o = obs[n]; o.matrix_world = o.matrix_world @ Matrix.Rotation(math.radians(o['openDeg']), 4, 'X')


def render(glb, out, views, mode='studio', size=1500, samples=32, opened=False, livery=None, compound=None, engine=None, helmet=None):
    obs = load(glb); sc = bpy.context.scene; stage('studio' if mode == 'clay' else mode); swap_image('M_Livery', livery); swap_image('M_Helmet', helmet)
    if compound: swap_image('M_TyreWall', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'textures', 'tyres', compound + '.webp'))
    if mode == 'clay': clay()
    if opened: open_flaps(obs)
    sc.render.engine = engine or 'BLENDER_EEVEE'
    if sc.render.engine == 'CYCLES': sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    else:
        e = sc.eevee; e.taa_render_samples = samples
        for k, v in (('use_raytracing', True), ('use_shadows', True)):
            if hasattr(e, k): setattr(e, k, v)
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast' if mode != 'night' else 'AgX - Base Contrast'; sc.view_settings.exposure = .1 if mode != 'night' else 1.6
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; os.makedirs(out, exist_ok=True)
    hide = {'eyes': ['driver_helmet'], 'visor': ['driver_helmet'], 'mirror': ['driver_helmet'], 'tcam': ['tcam_housing']}
    for v in views:
        for n in ('driver_helmet', 'tcam_housing'):
            if n in obs: obs[n].hide_render = n in hide.get(v, ())
        H = camera(v, obs, size, int(size*.5625)); sc.render.resolution_x = size; sc.render.resolution_y = H; sc.render.filepath = os.path.join(os.path.abspath(out), f'{v}_{mode}{"_open" if opened else ""}.jpg'); bpy.ops.render.render(write_still=True); print('[render]', sc.render.filepath, flush=True)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; opt = lambda k, d=None: a[a.index('--'+k)+1] if '--'+k in a else d; pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or not a[i-1].startswith('--') or a[i-1] in ('--open',))]
    vs = opt('views', 'side,front,rear,top,f34,r34,nose,pod,tail,cockpit_out,eyes').split(','); render(pos[0], pos[1], vs, opt('mode', 'studio'), int(opt('size', 1500)), int(opt('samples', 32)), '--open' in a, opt('livery'), opt('compound'), opt('engine'), opt('helmet'))
