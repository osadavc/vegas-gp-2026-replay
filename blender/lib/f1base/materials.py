"""Shared PBR materials. Names are the contract; every one exports to plain glTF (clearcoat, emissive strength, tiling textures)."""
import os
import bpy

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
ROOT = os.path.abspath(os.path.join(TEX, '..', '..', '..', '..'))
FINISH = {'gloss': (.30, .0, 1., .035), 'metallic': (.34, .55, 1., .035), 'satin': (.42, .15, .55, .22), 'matte': (.62, .0, .0, .5), 'chrome': (.08, 1., 1., .03)}

# name: base colour (linear 0..1), metallic, roughness, coat, coat roughness, extras
T = {
 'M_Livery':      ((.8, .8, .8), 0, .30, 1., .035, {}),
 'M_Carbon':      ((1, 1, 1), .0, .50, .85, .08, {'tex': 'carbon', 'spec': .05}),        # lacquered: reflections come from the clear coat only, the weave under it stays black
 'M_CarbonMatte': ((.75, .75, .75), .0, .62, 0, 0, {'tex': 'carbon', 'spec': .14}),
 'M_Plank':       ((.055, .045, .035), 0, .8, 0, 0, {}),
 'M_Duct':        ((.004, .004, .0045), 0, .9, 0, 0, {}),
 'M_Radiator':    ((.012, .012, .013), .6, .55, 0, 0, {}),
 'M_Metal':       ((.60, .59, .57), 1, .28, 0, 0, {}),
 'M_Exhaust':     ((.34, .27, .22), 1, .36, 0, 0, {}),
 'M_Rim':         ((.022, .022, .024), .75, .38, .3, .2, {}),
 'M_RimDark':     ((.008, .008, .009), .3, .6, 0, 0, {}),
 'M_Caliper':     ((.05, .05, .055), .8, .42, 0, 0, {}),
 'M_BrakeDisc':   ((.045, .042, .04), .2, .55, 0, 0, {'emit': ((1., .16, .02), 0.)}),
 'M_Nut_L':       ((.62, .02, .015), .9, .28, .5, .1, {}),
 'M_Nut_R':       ((.02, .40, .05), .9, .28, .5, .1, {}),
 'M_TyreTread':   ((1, 1, 1), 0, .92, 0, 0, {'tex': 'tread'}),
 'M_TyreWall':    ((1, 1, 1), 0, .72, 0, 0, {'map': 'public/textures/tyres/medium.webp'}),
 'M_Mirror':      ((.9, .9, .92), 1, .03, 0, 0, {}),
 'M_Lens':        ((.004, .004, .006), 0, .05, 1, .02, {}),
 'M_TCam':        ((.012, .012, .013), 0, .4, .4, .15, {'spec': .1}),
 'M_RainLight':   ((.25, .005, .008), 0, .3, .6, .05, {'emit': ((1., .02, .03), .6)}),
 'M_SideLight':   ((.35, .35, .33), 0, .25, .6, .05, {'emit': ((1., .55, .12), 0.)}),
 'M_ErsLight':    ((.02, .3, .05), 0, .3, .6, .05, {'emit': ((.08, 1., .2), 2.)}),
 'M_Helmet':      ((.8, .8, .8), 0, .26, 1., .03, {}),
 'M_Visor':       ((.01, .012, .016), .4, .06, 1, .02, {}),
 'M_Suit':        ((.03, .03, .035), 0, .88, 0, 0, {'tex': 'fabric'}),
 'M_Glove':       ((.03, .03, .032), 0, .85, 0, 0, {'tex': 'fabric'}),
 'M_GloveLabel':  ((1, 1, 1), 0, .8, 0, 0, {'map': 'blender/lib/f1base/tex/gloves.webp'}),
 'M_Belt':        ((.02, .02, .022), 0, .75, 0, 0, {}),
 'M_Headrest':    ((.02, .02, .021), 0, .78, 0, 0, {'tex': 'fabric'}),
 'M_Grip':        ((.022, .022, .023), 0, .82, 0, 0, {'tex': 'fabric'}),
 'M_WheelFace':   ((1, 1, 1), 0, .45, .35, .15, {'map': 'blender/lib/f1base/tex/wheel_face.webp'}),
 'M_Button':      ((1, 1, 1), 0, .38, .3, .1, {'map': 'blender/lib/f1base/tex/buttons.webp'}),
 'M_Display':     ((.01, .012, .014), 0, .2, .5, .05, {'emap': ('blender/lib/f1base/tex/display.webp', 1.2)}),
 'M_ShiftLight':  ((.02, .02, .02), 0, .3, .5, .05, {'emap': ('blender/lib/f1base/tex/shift.webp', 1.5)}),
 'M_AccentRed':   ((.5, .02, .02), .2, .4, 0, 0, {}),
 'M_Glass':       ((.9, .95, 1.), 0, .04, 0, 0, {'alpha': .16}),
}


def _img(path, noncolor=False):
    p = path if os.path.isabs(path) else (os.path.join(TEX, path) if not os.path.dirname(path) else os.path.join(ROOT, path))
    if not os.path.exists(p): return None
    im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'; return im


def small(path, px):
    """Reduced copy of a texture for the far LODs (the engine swaps in the shared maps anyway)."""
    im = _img(path)
    if im is None or max(im.size) <= px: return path
    out = os.path.join(bpy.app.tempdir or '/tmp', f'{os.path.splitext(os.path.basename(path))[0]}_{px}.png'); c = im.copy(); k = px/max(im.size); c.scale(max(1, round(im.size[0]*k)), max(1, round(im.size[1]*k))); c.filepath_raw = out; c.file_format = 'PNG'; c.save(); bpy.data.images.remove(c); return out


def make(name, spec=None, maps=None, lod=0):
    """Create (or fetch) a material. maps: {'M_Livery': path of a base colour image, 'M_Livery_orm': path, ...}."""
    m = bpy.data.materials.get(name)
    if m: return m
    over = (spec or {}).get('materials', {}).get(name, {}); base, me, ro, co, cr, ex = T.get(name, T['M_CarbonMatte']); fin = (spec or {}).get('finish', {}).get(name)
    if fin: ro, me, co, cr = FINISH[fin] if isinstance(fin, str) else fin
    base = hexlin(over['color']) if 'color' in over else base; me, ro, co, cr = [over.get(k, v) for k, v in (('metallic', me), ('roughness', ro), ('coat', co), ('coat_roughness', cr))]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*base, 1); I['Metallic'].default_value = me; I['Roughness'].default_value = ro; I['Coat Weight'].default_value = co; I['Coat Roughness'].default_value = cr; I['Specular IOR Level'].default_value = over.get('specular', ex.get('spec', .5))
    m.use_backface_culling = False
    def tex(path, nc=False, uv=None):
        im = _img(path, nc)
        if im is None: return None
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; return n
    def col(node):                                                              # texture x factor x vertex AO
        s = node.outputs['Color']
        if tuple(base) != (1, 1, 1):
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(s, x.inputs[6]); x.inputs[7].default_value = (*base, 1); s = x.outputs[2]
        nt.links.new(s, I['Base Color'])
    t = ex.get('tex')
    if t and lod >= 2: I['Base Color'].default_value = (*{'carbon': (.018, .018, .019), 'tread': (.012, .012, .012)}.get(t, base), 1)   # far away: flat colours, no textures
    elif t:
        c = tex(f'{t}_col.webp')
        if c: col(c)
        n = tex(f'{t}_nrm.webp', True) if lod == 0 else None
        if n:
            k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = over.get('normal', .6); nt.links.new(n.outputs[0], k.inputs['Color']); nt.links.new(k.outputs[0], I['Normal'])
        r = tex(f'{t}_orm.webp', True)
        if r: s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0], s.inputs[0]); nt.links.new(s.outputs['Green'], I['Roughness'])
    mp = (maps or {}).get(name) or ex.get('map')
    if lod and mp: mp = small(mp, 512 if lod == 1 else 256)
    if mp:
        c = tex(mp)
        if c: col(c)
    orm = (maps or {}).get(name + '_orm') if lod == 0 else None
    if orm:
        r = tex(orm, True); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0], s.inputs[0]); nt.links.new(s.outputs['Green'], I['Roughness']); nt.links.new(s.outputs['Blue'], I['Metallic'])
        _occlusion(nt, s.outputs['Red'])
    if 'emit' in ex: I['Emission Color'].default_value = (*ex['emit'][0], 1); I['Emission Strength'].default_value = over.get('emission', ex['emit'][1])
    if 'emap' in ex:
        e = tex(ex['emap'][0])
        if e: nt.links.new(e.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = ex['emap'][1]
    if 'alpha' in ex: I['Alpha'].default_value = ex['alpha']; m.surface_render_method = 'BLENDED'
    return m


def _occlusion(nt, sock):
    """glTF occlusion goes through the exporter's special node group."""
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    n = nt.nodes.new('ShaderNodeGroup'); n.node_tree = g; nt.links.new(sock, n.inputs['Occlusion'])


def hexlin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
