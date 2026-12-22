"""Car assembly: components -> patches -> atlas -> LOD meshes -> glTF. Runs inside Blender (tools/bl)."""
import json, math, os, sys, time
import numpy as np
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from . import geom as G, spec as S, materials as M, bodywork as B, running as R

try: from . import cockpit as C
except ImportError: C = None
ROOT = M.ROOT
LIVE = os.path.join(ROOT, 'public', 'models', 'cars')                            # the owner's open site reads this folder: only tools/publish_car.py writes real cars there


def team_out(team):
    return LIVE if team == 'demo' else os.path.join(ROOT, 'blender', 'cars', team, 'out')


# Where everything goes by default: blender/cars/<team>/out, from the path of the running build script (the demo's scripts live in blender/lib/demo)
_t = next((q[q.index('cars')+1] for q in (os.path.abspath(a).split(os.sep) for a in sys.argv if a.endswith('.py')) if 'cars' in q[:-2]), None)
OUT = team_out(_t) if _t else None


def _place(spec, name, path=None):
    t = spec['team']; p = os.path.abspath(path or os.path.join(OUT or team_out(t), name))
    if t != 'demo' and os.path.dirname(p) == LIVE: raise SystemExit(f'{name}: unfinished cars must not go to public/models/cars. Write to {team_out(t)}, then run: python3 tools/publish_car.py {t}')
    os.makedirs(os.path.dirname(p), exist_ok=True); return p
COMPONENTS = {'chassis': B.chassis, 'body': B.body, 'airbox': B.airbox, 'fin': B.fin, 'floor': B.floor, 'boards': B.boards, 'tail': B.tail, 'suspension': R.suspension,
              'front_wing': R.front_wing, 'rear_wing': R.rear_wing, 'halo': R.halo, 'mirrors': R.mirrors, 'details': R.details}
if C: COMPONENTS.update(cockpit=C.cockpit, steering_wheel=C.steering_wheel, driver=C.driver)
WHEEL = {'wheel': R.wheel, 'corner': R.corner}
# LOD: (tolerance mm, max grid step mm, triangle budget)
LODS = [(.32, 110, 220_000), (2.6, 320, 40_000), (11., 900, 6_000)]


class Car:
    """spec: dict from spec.merge/load. override: {'airbox': my_fn} replaces a component (return [] or use None to drop it).
    extra: [fn(spec) -> [Patch]] adds parts. post: fn(list_of_patches, spec) -> list, last chance to edit anything."""
    def __init__(s, spec, override=None, extra=(), post=None, wheel=None, corner=None):
        spec = s.spec = S.rebase(spec); S.check_lines(spec); comps = dict(COMPONENTS); comps.update(override or {}); s.patches = []; s.wheel_fn = wheel or R.wheel; s.corner_fn = corner or R.corner
        for k, f in comps.items():
            if f: s.patches += f(spec)
        for f in extra: s.patches += f(spec)
        if post: s.patches = post(s.patches, spec)
        for p in s.patches:                                                    # sidepods and engine cover: a line in the wrong place folds the skin over itself
            if p.part == 'body' and p.name.startswith('body') and p.P.shape[1] > 40 and not spec.get('allow_folds'):
                x = G.folds(p.P, p.skip)
                if x:
                    q = x[len(x)//2]; T = B.body_tracks(spec); at = lambda t: np.array([np.interp(q[0], t[:, 0], t[:, 1]), np.interp(q[0], t[:, 0], t[:, 2])]); near = sorted(T, key=lambda k: np.linalg.norm(at(T[k]) - q[1:]))[:2]
                    raise SystemExit(f"{p.name}: the surface folds over itself from x {min(v[0] for v in x):.0f} to {max(v[0] for v in x):.0f}, for example at x {q[0]:.0f}, y {q[1]:.0f}, z {q[2]:.0f}, near the lines {near[0]!r} and {near[1]!r}. Check their order and position (spec 'allow_folds': True skips this check)")
        s.wheels = {a: s.wheel_fn(spec, a) for a in ('front', 'rear')}; s.corners = {a: s.corner_fn(spec, a) for a in ('front', 'rear')}
        s.pack()

    # -------------------------------------------------------------- atlas
    def charts(s):
        seen, out = {}, []
        for p in s.patches + s.wheels['front'] + s.wheels['rear']:
            if not (isinstance(p.chart, str) and p.chart == 'livery'): continue
            key = p.part if p.node == 'wheel' else p.name
            if key in seen: p.rect_of = seen[key]; continue
            seen[key] = p; p.rect_of = p; out.append(p)
        return out

    def pack(s, pad=.0016):
        """Shelf packing of all livery charts into one square. Texel density follows real size, times spec['chart_scale'][part]."""
        cs = s.charts(); k = s.spec.get('chart_scale', {}); dims = []
        for p in cs:
            du = np.linalg.norm(np.diff(p.P, axis=0), axis=-1); dv = np.linalg.norm(np.diff(p.P, axis=1), axis=-1)
            if p.skip is not None: dv = np.where(np.vstack([p.skip, p.skip[-1:]]), 0, dv)
            p._u = np.concatenate([[0], np.cumsum(np.maximum(du.mean(1), 1e-3))]); p._v = np.concatenate([[0], np.cumsum(np.maximum(dv.max(0)*.35 + dv.mean(0)*.65, 1e-3))]); f = k.get(p.part, 1.)
            w, h = p._u[-1]*f, p._v[-1]*f; p.rot90 = h > w; dims.append((h, w) if p.rot90 else (w, h)); p._u /= p._u[-1]; p._v /= p._v[-1]
        order = sorted(range(len(cs)), key=lambda i: -dims[i][1])
        def attempt(W):
            x = y = sh = 0; pos = {}; g = pad*W
            for i in order:
                w, h = dims[i]
                if w + g > W: return None, 1e9
                if x + w + g > W: x = 0; y += sh + g; sh = 0
                pos[i] = (x, y); x += w + g; sh = max(sh, h)
            return pos, y + sh
        lo, hi = max(d[0] for d in dims)*1.01, 60000.
        for _ in range(40):
            mid = (lo+hi)/2; pos, H = attempt(mid)
            if H <= mid: hi = mid
            else: lo = mid
        W = hi; pos, H = attempt(W); s.atlas_mm = W
        for i, p in enumerate(cs): x, y = pos[i]; w, h = dims[i]; p.rect = ((x+pad*W/2)/W, (y+pad*W/2)/W, (x+w-pad*W/2)/W, (y+h-pad*W/2)/W)

    def uv(s, p):
        nu, nv = p.P.shape[:2]
        if isinstance(p.chart, np.ndarray): return p.chart
        if isinstance(p.chart, str) and p.chart == 'livery':
            q = p.rect_of; u, v = np.meshgrid(q._u, q._v, indexing='ij'); a, b, c, d = q.rect
            if q.rot90: u, v = v, u
            return np.stack([a + (c-a)*u, b + (d-b)*v], -1)
        su = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p.P, axis=0), axis=-1).max(1))]); sv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p.P, axis=1), axis=-1).max(0))])
        if isinstance(p.chart, (int, float)): su, sv = su/p.chart, sv/p.chart
        else: su, sv = su/max(su[-1], 1e-9), sv/max(sv[-1], 1e-9)
        return np.stack(np.meshgrid(su, sv, indexing='ij'), -1)

    def save_atlas(s, path):
        """Positions, normals and chart rectangles for livery.py (which runs outside Blender)."""
        d = {}; meta = []
        for i, p in enumerate(s.charts()):
            N = p.normals(); d[f'P{i}'] = p.P.astype('f4'); d[f'N{i}'] = N.astype('f4'); d[f'u{i}'] = p._u; d[f'v{i}'] = p._v
            meta.append(dict(name=p.name, part=p.part, node=p.node, rect=p.rect, rot90=bool(p.rot90)))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez_compressed(path, meta=json.dumps(meta), spec=json.dumps(s.spec), mm=s.atlas_mm, **d); return path

    # -------------------------------------------------------------- meshing
    def tris(s, p, tol, step):
        """Decimated patch -> (verts mm, normals, uv, triangles)."""
        t = tol * p.tol; ms = min(step, p.maxstep * step/110); N = p.normals(); uv = s.uv(p)
        r = G.pick_rows(p.P, t, p.keep_u, ms); c = G.pick_rows(np.swapaxes(p.P[r], 0, 1), t, p.keep_v, ms)
        if p.cu and len(r) < 9: r = np.unique(np.linspace(0, len(p.P)-1, 9).astype(int))
        P = p.P[np.ix_(r, c)]; N = N[np.ix_(r, c)]; U = uv[np.ix_(r, c)]; nu, nv = P.shape[:2]; idx = np.arange(nu*nv).reshape(nu, nv)
        a, b, d, e = idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]; ok = np.ones(a.shape, bool)
        if p.skip is not None: ok &= ~np.array([[p.skip[r[i], c[j]:c[j+1]].all() for j in range(nv-1)] for i in range(nu-1)])
        V = P.reshape(-1, 3); a, b, d, e = a[ok], b[ok], d[ok], e[ok]; short = np.linalg.norm(V[a]-V[d], axis=1) <= np.linalg.norm(V[b]-V[e], axis=1)
        F = np.vstack([np.where(short[:, None], np.stack([a, b, d], 1), np.stack([a, b, e], 1)), np.where(short[:, None], np.stack([a, d, e], 1), np.stack([b, d, e], 1))])
        ar = np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1); F = F[ar > 1e-3]
        fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); Nv = N.reshape(-1, 3); flip = (fn*(Nv[F].sum(1))).sum(1) > 0   # the design frame is left-handed
        F[flip] = F[flip][:, ::-1]; use = np.zeros(len(V), bool); use[F] = True; m = np.cumsum(use)-1
        return V[use], Nv[use], U.reshape(-1, 2)[use], m[F]

    def to_blender(s, V, local):
        off = 0 if local else s.spec['wheelbase']/2; return np.column_stack([V[:, 1], V[:, 0]-off, V[:, 2]])/1000

    def pivots(s):
        """Node pivots in the design frame: name -> (origin mm, 3x3 axes as rows [x: left, y: up, z: forward] or None, extras)."""
        sp = s.spec; xc = sp['xc']; o = {}; fw, rw = sp['front_wing'], sp['rear_wing']; wb = sp['wheelbase']
        a, b = G.A(fw['hinge'][0]), G.A(fw['hinge'][1])
        for sd, k in (('L', 1), ('R', -1)):
            p, q = G.A([a[1], a[0]*k, a[2]]), G.A([b[1], b[0]*k, b[2]]); ax = (q-p)*k; ax /= np.linalg.norm(ax); up = G.A([0, 0, 1.]); up -= (up@ax)*ax; up /= np.linalg.norm(up)
            o['fw_flap_'+sd] = (p, ax, up, {'closedDeg': 0, 'openDeg': fw['open_deg']})
        o['rw_flap'] = (G.A([wb+rw['hinge'][0], 0, rw['hinge'][1]]), None, None, {'closedDeg': 0, 'openDeg': rw['open_deg']})
        c = sp['cockpit']; w = G.A(c['wheel_dx']) + [xc, 0, 0]; t = math.radians(c['wheel_tilt'])
        o['steering_wheel'] = (w, G.A([0, 1, 0.]), G.A([-math.sin(t), 0, math.cos(t)]), {'maxDeg': 200})
        o['driver_helmet'] = (G.A(c['helmet_dx']) + [xc, 0, 0], None, None, {})
        if C:                                                                  # arm bones: local +Z runs along the bone, same frame as three.js lookAt with up = +Y
            a, b, c3 = C.bones(sp); sw = lambda v: np.asarray(v)[[1, 0, 2]]
            for sd, k in (('L', 1), ('R', -1)):
                for n, p, q in (('upperarm_', a, b), ('forearm_', b, c3)):
                    p, q = p*[1, k, 1], q*[1, k, 1]; d = sw(q-p); ln = float(np.linalg.norm(d)); d = d/ln; x = np.cross([0, 0, 1], d); x /= np.linalg.norm(x); o[n+sd] = (p, sw(x), sw(np.cross(d, x)), {'length': round(ln/1000, 4)})
        return o

    def meshes(s, lod, ao=True):
        """Create Blender objects for one LOD. Returns {node: object}."""
        s.lod = lod; tol, step, budget = LODS[lod]; tol = getattr(s, '_tol', {}).get(lod, tol); piv = s.pivots(); groups = {}
        for p in s.patches:
            if p.lod >= lod: groups.setdefault(p.node, []).append(p)
        objs = {}; col = bpy.data.collections.new(f'LOD{lod}'); bpy.context.scene.collection.children.link(col); s.col = col; wb = s.spec['wheelbase']
        def empty(n, loc=(0, 0, 0), parent=None, rot=None, **ex):
            e = bpy.data.objects.new(n, None); col.objects.link(e); e.parent = parent; m = Matrix(rot).to_4x4() if rot is not None else Matrix(); m.translation = Vector(loc); e.matrix_local = m
            for k, v in ex.items(): e[k] = v
            objs[n] = e; return e
        bl = lambda q: Vector((q[1]/1000, (q[0]-wb/2)/1000, q[2]/1000)); dirv = lambda q: Vector((q[1], q[0], q[2]))
        solid = None; s.count = {}
        order = ['body', 'halo', *[g for g in groups if g not in ('body', 'halo')]]
        for g in order:
            if g not in groups: continue
            parent = objs.get('steering_wheel') if g in ('wheel_display', 'shift_lights') else None; mw = Matrix()
            if g in piv:
                o, ax, up, ex = piv[g]
                if ax is not None: x, z = dirv(ax), dirv(up); y = z.cross(x); mw = Matrix((x, y, z)).transposed().to_4x4()
                mw.translation = bl(o)
            elif g in ('wheel_display', 'shift_lights') and 'steering_wheel' in objs: mw = objs['steering_wheel'].matrix_world.copy()
            elif g.startswith('mirror_'): mw.translation = bl(np.concatenate([p.P.reshape(-1, 3) for p in groups[g]]).mean(0))
            ob = s.join(g, groups[g], tol, step, mw, False, ao); col.objects.link(ob); ob.matrix_world = mw
            if parent: ob.parent = parent; ob.matrix_parent_inverse = Matrix(); ob.matrix_basis = Matrix()
            if g in piv:
                for k, v in piv[g][3].items(): ob[k] = v
            objs[g] = ob
        W = s.spec['wheels']; cam = W.get('camber', [0, 0])
        for ax, xx, cb in (('front', 0, cam[0]), ('rear', wb, cam[1])):
            w = W[ax]; y = w['face_y'] + w['rim_w']/2; rows = [p for p in s.wheels[ax] if p.lod >= lod]; nut = [p for p in rows if p.mat.startswith('M_Nut_')]; mesh = None
            for sd, k in (('L', 1), ('R', -1)):
                n = ax[0].upper() + sd; loc = bl((xx, y*k, w['r'])); rotm = Matrix.Rotation(math.radians(-cb*k), 3, 'Y'); hub = empty('hub_'+n, loc, rot=rotm); parent = hub
                cor = [p.copy() for p in s.corners[ax] if p.lod >= lod]
                for p in cor:
                    if k < 0: p.P[..., 1] *= -1; p._N = None; p.out = p.out if isinstance(p.out, (str, type(None))) else G.A(p.out)*[1, -1, 1]
                if ax == 'front':
                    parent = s.join('steer_'+n, cor, tol, step, Matrix(), True, ao); col.objects.link(parent); parent.parent = hub; objs['steer_'+n] = parent
                elif cor: c = s.join('drum_'+n, cor, tol, step, Matrix(), True, ao); col.objects.link(c); c.parent = hub; objs['drum_'+n] = c
                wh = empty('wheel_'+n, parent=parent)
                if mesh is None: mesh = s.join(f'wheel_{ax}', [p for p in rows if p not in nut], tol, step, Matrix(), True, ao); ob = mesh; ob.name = f'wheel_{n}_mesh'
                else: ob = bpy.data.objects.new(f'wheel_{n}_mesh', mesh.data)
                col.objects.link(ob); ob.parent = wh; objs[ob.name] = ob; s.count[ob.name] = len(mesh.data.polygons)
                if k < 0: ob.rotation_euler = (0, 0, math.pi)
                if nut:
                    q = nut[0].copy(mat='M_Nut_'+sd); o2 = s.join('nut_'+n, [q], tol, step, Matrix(), True, ao); col.objects.link(o2); o2.parent = wh; objs[o2.name] = o2
                    if k < 0: o2.rotation_euler = (0, 0, math.pi)
        cx = s.spec['xc']; ck = s.spec['cockpit']; d = s.spec['details']; tc = d.get('tcam') or {'x_dx': 20, 'z': 1060, 'size': [128, 230, 30]}; eye = G.A(ck['eye_dx']) + [cx, 0, 0]
        for n, q in s.spec.get('cameras', {}).items(): pass
        cams = {'cam_cockpit': eye, 'cam_visor': eye + [-8, 0, 6], 'cam_tcam': tuple(G.A(tc.get('lens', [200, 120, tc['z']+2])) + [cx, 0, 0]), 'cam_nose': (d.get('cam360', [560, 0])[0], 0, G.prof(s.spec['chassis']['top'], [d.get('cam360', [560, 0])[0]])[0] + 34),
                'cam_rear': (wb + s.spec['tail']['box'][-1][0] + 14, 0, 356)}; cams.update({k: G.A(v) for k, v in s.spec.get('cameras', {}).items()})
        for n, q in cams.items(): empty(n, bl(q), **({'yawDeg': 180} if n == 'cam_rear' else {'pitchDeg': tc.get('pitch', -17), 'fovDeg': tc.get('fov', 49.5)} if n == 'cam_tcam' else {}))
        if C and 'steering_wheel' in objs:                                     # wrists: children of the wheel, targets for the forearms
            o_, W_ = C.wheel_frame(s.spec); inv = objs['steering_wheel'].matrix_world.inverted()
            for sd, k in (('L', 1), ('R', -1)): empty('grip_'+sd, inv @ bl(o_ + W_ @ (G.A(C.WRIST)*[k, 1, 1])), objs['steering_wheel'])
        s.count['total'] = sum(v for k, v in s.count.items() if k not in ('wheel_front', 'wheel_rear')); s.objs = objs; return objs

    def join(s, name, patches, tol, step, mw, local, ao):
        V, N, U, F, mi, mats, n = [], [], [], [], [], [], 0; inv = np.array(mw.inverted()); names = []
        for p in patches:
            v, nn, u, f = s.tris(p, tol, step); 
            if not len(f): continue
            if p.mat not in names: names.append(p.mat)
            V.append(s.to_blender(v, local)); N.append(nn[:, [1, 0, 2]]); U.append(u); F.append(f + n); mi.append(np.full(len(f), names.index(p.mat))); n += len(v)
        V, N, U, F, mi = np.vstack(V), np.vstack(N), np.vstack(U), np.vstack(F), np.concatenate(mi)
        col = s.ao(V, N, local) if ao else None
        V = V @ inv[:3, :3].T + inv[:3, 3]; N = N @ inv[:3, :3].T
        me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
        for k in names: me.materials.append(M.make(k, s.spec, getattr(s, 'maps', None), s.lod))
        me.polygons.foreach_set('material_index', mi.astype('i4')); lay = me.uv_layers.new(name='UVMap'); li = F.ravel(); lay.data.foreach_set('uv', U[li].astype('f4').ravel())
        me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); me.normals_split_custom_set_from_vertices(N.tolist())
        if col is not None:
            a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.column_stack([col, col, col, np.ones(len(col))]).astype('f4').ravel()); me.color_attributes.active_color = a
        ob = bpy.data.objects.new(name, me); s.count[name] = len(F); return ob

    # -------------------------------------------------------------- ambient occlusion (vertex colours, all materials and LODs)
    def bvh(s):
        if getattr(s, '_bvh', None): return s._bvh
        V, F, n = [], [], 0
        for p in s.patches:
            if p.node in ('driver', 'driver_helmet', 'steering_wheel', 'wheel_display', 'shift_lights', 'upperarm_L', 'upperarm_R', 'forearm_L', 'forearm_R') or p.mat in ('M_Glass',): continue
            v, _, _, f = s.tris(p, 2.5, 300); V.append(s.to_blender(v, False)); F.append(f+n); n += len(v)
        g = 40.; V.append(np.array([[-g, -g, 0], [g, -g, 0], [g, g, 0], [-g, g, 0]])); F.append(np.array([[0, 1, 2], [0, 2, 3]])+n)
        s._bvh = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist()); return s._bvh

    def ao(s, V, N, local, rays=20, reach=.55):
        if local: return s.wheel_ao(V)
        t = s.bvh(); i = np.arange(rays)+.5; ph = np.pi*(1+5**.5)*i; z = np.sqrt(1-i/rays); r = np.sqrt(1-z*z); D = np.column_stack([np.cos(ph)*r, np.sin(ph)*r, z]); out = np.empty(len(V))
        up = np.where(abs(N[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); X = np.cross(up, N); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9); Y = np.cross(N, X); cast = t.ray_cast
        for k in range(len(V)):
            o = V[k] + N[k]*.004; dirs = D[:, :1]*X[k] + D[:, 1:2]*Y[k] + D[:, 2:]*N[k]; a = 0.
            for q in dirs:
                h = cast(o, q, reach)[3]; a += 1. if h is None else min(1., h/reach)**.6 * .75
            out[k] = a/rays
        return np.clip(.12 + .95*out, 0, 1)

    def wheel_ao(s, V):
        r = np.hypot(V[:, 1], V[:, 2]); a = abs(V[:, 0]); return np.clip(np.where(r > .245, 1., .35 + .65*np.clip((a-.05)/.10, 0, 1)), 0, 1)

    def total(s, lod, tol):
        step = LODS[lod][1]; n = lambda ps, k=1: k*sum(len(s.tris(p, tol, step)[3]) for p in ps if p.lod >= lod)
        return n(s.patches) + sum(n(s.wheels[a], 2) + n(s.corners[a], 2) for a in ('front', 'rear'))

    def fit(s, lod):
        """Find the finest tolerance whose triangle count stays inside the budget (spec['lod_tol'] = {'0': .3} pins it)."""
        s.__dict__.setdefault('_tol', {}); pin = s.spec.get('lod_tol', {}).get(str(lod))
        if pin or lod in s._tol: s._tol.setdefault(lod, pin); return s._tol[lod]
        base, _, budget = LODS[lod]; lo, hi = math.log(base*.3), math.log(base*8)
        if s.total(lod, math.exp(hi)) > budget: raise SystemExit(f'LOD{lod}: more than {budget} triangles even at {math.exp(hi):.1f} mm; give small parts a lower lod=')
        for _ in range(9):
            m = (lo+hi)/2; lo, hi = (lo, m) if s.total(lod, math.exp(m)) <= budget*.985 else (m, hi)
        s._tol[lod] = math.exp(hi); return s._tol[lod]

    def size(s):
        P = np.vstack([p.P.reshape(-1, 3) for p in s.patches]); W = s.spec['wheels']; hw = max(W[a]['face_y'] + W[a]['rim_w']/2 + W[a]['section']/2 for a in ('front', 'rear')); top = P[:, 2].max()
        return dict(length=round(float(np.ptp(P[:, 0]))/1000, 3), width=round(max(2*hw, float(np.ptp(P[:, 1])))/1000, 3), height=round(float(top)/1000, 3))

    def manifest(s, drivers, sources=(), approximations=(), path=None):
        """drivers: {'14': {'tcam': 'black', 'helmet': '..webp', 'numberColor': '#fff'}, ...}. Texture names follow the contract."""
        t = s.spec['team']; W = s.spec['wheels']; d = {}
        for n, x in drivers.items(): d[str(n)] = {'livery': f'{t}_{n}_livery.webp', 'liverySmall': f'{t}_{n}_livery_1k.webp', 'tcam': 'black', **x}
        m = dict(team=t, name=s.spec['name'], lods=[dict(file=f'{t}_lod{i}.glb', maxDistance=k) for i, k in enumerate(s.spec.get('lod_distance', [28, 130, 100000]))], wheelbase=s.spec['wheelbase']/1000, **s.size(),
                 tyreRadiusFront=W['front']['r']/1000, tyreRadiusRear=W['rear']['r']/1000, drivers=d, colors=s.spec['colors'], sources=list(sources), approximations=list(approximations))
        json.dump(m, open(_place(s.spec, f'{t}.json', path), 'w'), indent=1); return m

    # -------------------------------------------------------------- export
    def export(s, lod, path=None, maps=None, ao=True):
        path = _place(s.spec, f"{s.spec['team']}_lod{lod}.glb", path); s.maps = maps or getattr(s, 'maps', None); t = time.time(); reset(); s.fit(lod); s.meshes(lod, ao)
        bpy.ops.object.select_all(action='DESELECT')
        for o in s.col.objects: o.select_set(True)
        bpy.context.view_layer.update()
        kw = dict(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_extras=True, export_animations=False, export_normals=True, export_texcoords=True, export_vertex_color='ACTIVE' if ao else 'NONE',
                  export_all_vertex_colors=False, export_cameras=False, export_lights=False, export_image_format='WEBP', export_image_quality=88, export_shared_accessors=True, export_meshopt_compression_enable=True, export_skins=False, export_morph=False)
        ok = bpy.ops.export_scene.gltf.get_rna_type().properties.keys(); bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in ok})
        n, b = s.count['total'], LODS[lod][2]; print(f"[export] {os.path.basename(path)} {n} tris (budget {b}) {os.path.getsize(path)/1e6:.2f} MB {time.time()-t:.1f}s", flush=True); return n


def reset():
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.images):
        for x in list(c): c.remove(x)


def argv():
    return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
