"""Red Bull RB22, Las Vegas 2026.   tools/bl blender/cars/redbull/build.py [-- lods]
Everything is rebuilt from research/cars/redbull/spec.json and blender/cars/redbull/livery/. Order: this file (writes out/atlas.npz), livery.py bake, this file again.
Output goes to blender/cars/redbull/out/ (library default). Publish with tools/publish_car.py redbull."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from f1base import spec, build, materials
from f1base.geom import *

NEON = (.62, .88, .025)
for sd in 'LR': materials.T['M_Nut_'+sd] = (NEON, .15, .42, .4, .1, {})      # neon hubs on both sides (qualifying video 5:04); the library ignores wheels.nut_color; here the thin ring


GLOSS = (.007, .007, .008)
materials.T.update({'M_RainLight': ((.5, .5, .52), 0, .3, .6, .05, {'emit': ((1., .02, .03), .6)}),      # clear LEDs, red only when lit
    'M_Livery': ((.8, .8, .8), 0, .30, 1., .035, {'spec': .08}),                      # reflections come from the clear coat only, as on the carbon
    'M_Rim': (GLOSS, .0, .30, .55, .08, {'spec': .15}), 'M_RimDark': ((.003, .003, .0035), 0, .7, 0, 0, {'spec': .1}), 'M_Blade': (GLOSS, .0, .26, .8, .10, {'spec': .1}),
    'M_NutDark': ((.075, .05, .03), .9, .36, 0, 0, {}), 'M_AxleTip': ((.50, .33, .15), .9, .32, 0, 0, {}), 'M_LipLine': ((.03, .02, .30), 0, .4, .4, .1, {})})


def wheel(sp, axle='front', side='L'):
    """RB22 wheel, read on side_left_vegas_thu (both wheels) and rear34_left_vegas_quali_hadjar: a deep gloss black dish of ten wide blades with thin slots,
    a flat neon ring 54-65 mm around a dark toothed nut with a bronze tip, and an indigo line on the rim lip. Depths are by eye."""
    from f1base import running as R
    w = sp['wheels'][axle]; hw = w['rim_w']/2; drop = ('spoke', 'cover_bolt', 'hub', 'nut', 'axle_end', 'rim_disc'); out = [p for p in R.wheel(sp, axle, side) if not p.name.startswith(drop)]
    rr, dd = [38, 58, 72, 100, 140, 170, 186], [98, 95, 90, 78, 62, 51, 44]; depth = lambda r: hw - np.interp(r, rr, dd)
    ring = lambda prof_, name, mat, n=73, chart='unit', **q: out.append(Patch(name, revolve(prof_, n), mat, 'wheel', chart, cu=True, **q))
    out = [p for p in out if p.name != 'cover']; ring([(hw-24, 228), (hw-17, 223), (hw-15, 204), (hw-16, 181), (hw-21, 178), (hw-48, 176)], 'cover', 'M_Livery', chart='livery', tol=.5, out=(0, -400, 0)); out[-1].part = 'cover'      # flat ring for the lettering
    ring([(depth(r)-7, r) for r in (188, 170, 140, 100, 72, 40)] + [(hw-112, 0)], 'dish', 'M_RimDark', tol=.6, out=(0, -400, 0)); N = 10
    Q = np.linspace(60, 184, 14); t = np.linspace(-1, 1, 9)
    for j in range(N):
        P = np.stack([np.column_stack([np.sin(h*t)*r, depth(r) + 3.5*(1-t**2) + 5*t*np.clip((r-60)/40, 0, 1), np.cos(h*t)*r]) for r in Q for h in [np.pi/N - 2.6/r]])
        out.append(Patch(f'blade{j}', P, 'M_Blade', 'wheel', 'unit', lod=0, tol=.8, out=(0, -400, 0)).xf(rot('y', 360*j/N)))
    ring(rounded([(hw-94, 53), (hw-81, 54), (hw-80, 64), (hw-94, 66)], [0, 2, 2.5, 0], 3), 'nut_ring', 'M_Nut_'+side, tol=.6, lod=1)
    P = revolve(rounded([(hw-96, 45), (hw-64, 42), (hw-58, 36), (hw-58, 27), (hw-68, 23)], [0, 4, 3, 2, 0], 3), 73); k = 1 - .06*(np.arange(73) % 4 < 2)[:, None]; P[..., 0] *= k; P[..., 2] *= k
    out.append(Patch('nut_dark', P, 'M_NutDark', 'wheel', 'unit', cu=True, tol=.6, lod=1)); ring([(hw-72, 25), (hw-50, 22), (hw-36, 14), (hw-29, 5), (hw-28, 0)], 'axle_tip', 'M_AxleTip', n=33, lod=1)
    ring([(hw+.4, 239), (hw+.8, 240), (hw+.8, 244), (hw+.4, 245)], 'lip_line', 'M_LipLine', lod=1); return out


def thin_plates(patches, sp):
    """At LOD2 the 11 mm plates lost their rim: the broad faces then took the normals of the edge and looked torn. A tighter tolerance keeps the rim."""
    patches = [p for p in patches if p.name not in ('rain_light', 'rear_cam', 'fw_footplate_L', 'fw_footplate_R')]      # replaced by light_frame() and footplate()
    front_end(patches)
    for p in patches:
        if 'endplate' in p.name: p.tol = min(p.tol, .22)
    h = next(p for p in patches if p.name == 'halo_ring'); N = h.normals(); q = lambda a, b: (np.r_[a:b+1] if a < b else np.r_[a:29, 1:b+1])                  # closed section of 29 points: 7 top, 14 inside, 21 bottom, 0 outside
    two = [Patch('halo_'+n, h.P[:, c], 'M_Livery', 'halo', N=N[:, c], part='halo_'+n, tol=h.tol) for n, c in (('in', q(7, 21)), ('out', q(21, 7)))]      # the inside carries its own marks
    return split_body([p for p in patches if p is not h and p.name[:12] != 'mirror_stalk'] + two, sp)


def split_body(patches, sp):
    """Cut the bodywork along the crest of the sidepod shoulder, so that ORACLE (outside) and Red Bull (on the wall behind the crest) get separate artwork.
    Normals come from the uncut surface, so no seam shows. The faces the library leaves out around the cockpit stay left out."""
    b = next(p for p in patches if p.name == 'body'); N = b.normals(); mid = b.P.shape[1]//2; crest = A(sp['body']['tracks']['pod_edge']); nu = len(b.P); k, k2 = 70, 30
    hole = np.where(b.skip.any(0))[0] if b.skip is not None else []; j = int(hole[0]) if len(hole) else mid - 40; rows = b.skip[:, j] if len(hole) else np.zeros(nu-1, bool)
    sides = [(b.P[:, :mid+1], N[:, :mid+1]), (b.P[:, mid:][:, ::-1], N[:, mid:][:, ::-1])]; X = np.linspace(crest[0, 0], crest[-1, 0], 600); C = np.column_stack([X, prof(crest[:, [0, 1]], X), prof(crest[:, [0, 2]], X)])
    out, inn = [], []
    for P, M in sides:                                                       # both halves run floor .. spine
        sg = np.sign(P[..., 1].mean()); S = np.concatenate([np.zeros((nu, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1)
        s0 = np.array([S[i, int(np.linalg.norm(P[i][:, None]*[1, sg, 1] - C[None], axis=-1).min(1).argmin())] for i in range(nu)]); s0 = np.minimum(smooth1(s0[:, None], 2.)[:, 0] + np.interp(b.P[:, 0, 0], [1950, 2150], [0, 26]), S[:, j] - 20)   # the rounded top of the crest belongs to the outside
        def cut(ts):
            Q = np.stack([np.stack([np.interp(t, S[i], P[i, :, c]) for c in range(3)], -1) for i, t in enumerate(ts)]); W = np.stack([np.stack([np.interp(t, S[i], M[i, :, c]) for c in range(3)], -1) for i, t in enumerate(ts)])
            return Q, W/np.maximum(np.linalg.norm(W, axis=-1, keepdims=True), 1e-9)
        out.append((sg, *cut([np.linspace(0, s0[i], k) for i in range(nu)]))); inn.append(cut([np.concatenate([np.linspace(s0[i], S[i, j], k), np.linspace(S[i, j], S[i, -1], k2)[1:]]) for i in range(nu)]))
    skip = np.zeros((nu-1, k+k2-2), bool); skip[rows, k-1:] = True
    new = [Patch('body_out_'+('L' if sg > 0 else 'R'), q, 'M_Livery', N=m, part='body_out', keep_v=(k-1,), tol=.8) for sg, q, m in out]
    # one patch per side, meeting at the centreline: the slope behind the crest faces inwards and must not pick up the artwork of the other side
    new += [Patch('body_in_'+('L' if sg > 0 else 'R'), q, 'M_Livery', N=m, part='body_in_'+('L' if sg > 0 else 'R'), skip=skip if rows.any() else None, keep_u=b.keep_u, keep_v=(0, k-1, k+k2-2), tol=.8) for (sg, _, _), (q, m) in zip(out, inn)]
    return [p for p in patches if p is not b] + new


def airbox_winglets(sp):
    """Two small black fins beside the top of the airbox (head-on photo, 1900, +-169, 1010)."""
    X = np.linspace(1868, 1932, 10); t = np.linspace(0, 1, 10); M = np.stack([np.column_stack([X + 14*k, np.full(10, 84 + 92*k), 988 + 26*k + 5*t - 7*k*k]) for k in np.linspace(0, 1, 7)], 1); p = Patch('airbox_winglet_L', plate(M, 4.5), 'M_CarbonMatte', lod=1); return [p, p.mirror()]


def mirror_stay(sp):
    """Flat black stay from the chassis to the mirror, about 100 mm deep, lettered ARMOR ALL (overhead photo and T-cam stills)."""
    k = np.linspace(0, 1, 14); y = 238 + 268*k; x = 1002 + 0*k; z = np.interp(y, [238, 370, 506], [688, 711, 729]); c = 100 - 14*k; p = Patch('mirror_stay_L', plate(np.stack([np.column_stack([x + (e-.5)*c, y, z - (e-.5)*12]) for e in np.linspace(0, 1, 8)], 1), 9), 'M_Livery', part='mirror_stay_L', lod=2, tol=.8); return [p, p.mirror()]


def cockpit_shelf(sp):
    """Flat shelf between the cockpit rim and the sidepod, x 985-1430: the Mobil 1 marks lying on it are readable in the T-cam stills and in the overhead photo. It sinks into the valley behind."""
    X = np.r_[1004, 990, 986, 994, 1014, np.linspace(1035, 1430, 26)]; drop = np.r_[90, 55, 24, 7, 1, np.zeros(26)]; k = np.linspace(0, 1, 16); g = lambda *q: np.interp(X, *zip(*q))
    yi, zi = g((986, 214), (1080, 226), (1200, 238), (1320, 262), (1430, 292)), g((986, 652), (1080, 653.5), (1200, 659), (1260, 665), (1320, 676), (1380, 712), (1430, 744)); yo, zo = g((986, 368), (1080, 392), (1200, 418), (1430, 428)), g((986, 640), (1020, 645), (1080, 651), (1200, 655), (1430, 653))
    sag = np.interp(X, [1150, 1250, 1320, 1380, 1430], [0, 10, 40, 95, 150]); P = np.stack([np.column_stack([X, yi + (yo-yi)*q, zi + (zo-zi)*(3*q*q-2*q**3) - drop - sag*np.sin(np.pi*q)**.8]) for q in k], 1)
    p = Patch('cockpit_shelf_L', P, 'M_Livery', part='chassis', out=(1200, 320, -400), tol=.8); return [p, p.mirror()]


def tcam_fairing(sp):
    """Wide black fairing around the camera post: about 130 mm long, 34 wide (rear three-quarter photo; library post is 80 x 26)."""
    t = sp['details']['tcam']; x = sp['xc'] + t['x_dx']; C = np.array([(x, 0, z) for z in (t['post'][0]-14., t['post'][0]+24., t['post'][1]-12., t['post'][1]+6.)]); return [Patch('tcam_fairing', sweep(C, superellipse(17, 66, 2.2, 20), up=(1, 0, 0), scale=[1.12, 1., .94, .9]), 'M_CarbonMatte', 'tcam_housing', chart=32.)]


def orbr(sp):
    """Plate with the ORBR MP mark on each side of the crash structure (rear three-quarter photo)."""
    X = sp['wheelbase'] + np.linspace(560, 716, 8); hw = np.interp(X - sp['wheelbase'], [452, 752], [64, 58]) + 2.2; p = Patch('orbr_L', np.stack([np.column_stack([X, hw, np.full(8, z)]) for z in np.linspace(312, 402, 4)]), 'M_Livery', part='orbr_L', out=(4000, 0, 350), lod=1); return [p, p.mirror()]


def light_frame(sp):
    """Rain light, read on rear34_left_vegas_quali_hadjar: a flat neon plate 130 x 164 with a round opening, black disc, a ring of small LEDs (r 35-50) and a dark middle."""
    x = sp['wheelbase'] + sp['tail']['box'][-1][0]; z = 356; a = np.linspace(0, 2*np.pi, 65); e = lambda v: np.sign(v)*abs(v)**.42
    ring = lambda dx, w, h: np.column_stack([np.full(65, x + dx), w*e(np.cos(a)), z + h*e(np.sin(a))]); hole = lambda dx, r: np.column_stack([np.full(65, x + dx), r*np.cos(a), z + r*np.sin(a)])
    disc = lambda dx, r0, r1, n=33: revolve([(0, r0), (0, r1)], n, axis='x') + [x + dx, 0, z]; O_ = (0, 0, z)
    out = [Patch('light_frame', np.stack([ring(-16, 65, 82), ring(2, 65, 82), ring(6, 62, 79), hole(6, 59), hole(3, 58), hole(-3, 58)]), 'M_Livery', part='light_frame', cu=False, tol=.12, lod=2),
           Patch('rain_ring', disc(.2, 35, 50), 'M_RainLight', out=O_, cu=True, lod=2), Patch('rain_mask', disc(2.4, 0, 57.9), 'M_Duct', out=O_, cu=True, lod=0), Patch('rain_cam', disc(3.4, 0, 13, 17), 'M_Lens', out=O_, lod=0)]
    for r, n, q in ((37.5, 22, 0), (42.7, 26, .5), (47.8, 30, 0)):
        for k in range(n): t = 2*np.pi*(k+q)/n; out.append(Patch(f'led{int(r)}_{k}', revolve([(0, 0), (0, 2.3)], 7, axis='x') + [x + 4.2, r*np.cos(t), z + r*np.sin(t)], 'M_RainLight', out=O_, lod=0))
    return out


def footplate(sp):
    """Outer footplate as one surface: its front edge follows the traced line (down from the wing, up into a rolled tunnel, down at the outer edge) and flattens towards the rear."""
    f = sp['front_wing']; T = np.array(f['edge_trace'], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(T, axis=0).T))]; k = np.linspace(0, 1, 34); C = crom(T, 34); plan = [(600, -1056), (740, -1012), (880, -943), (902, -895)]; x0 = np.interp(C[:, 0], *zip(*plan)); t = np.linspace(0, 1, 24)
    y1 = 604 + (911-604)*k; z1 = 122 + 16*np.sin(np.pi*k); w = np.clip((t-.12)/.75, 0, 1); w = w*w*(3-2*w)
    M = np.stack([np.column_stack([x0 + (-428-x0)*q, C[:, 0]*(1-v) + y1*v, C[:, 1]*(1-v) + (z1 - 18*(1-q))*v]) for q, v in zip(t, w)], 0); p = Patch('fw_rollplate_L', plate(M, 8), 'M_Livery', part='fw_footplate_L', tol=.22, out=(-700, 760, -400)); return [p, p.mirror()]


def front_end(patches):
    """The foot of each endplate flares outwards into the footplate (traced)."""
    for p in patches:
        if p.name in ('fw_endplate_L', 'fw_endplate_R'): p.P = p.P.copy(); p.P[..., 1] += (1 if p.name[-1] == 'L' else -1)*46*np.clip((212 - p.P[..., 2])/75, 0, 1)**1.7*np.clip((-700 - p.P[..., 0])/250, 0, 1); p._N = None


car = build.Car(spec.load(os.path.join(build.ROOT, 'research', 'cars', 'redbull', 'spec.json')), extra=[light_frame, footplate, airbox_winglets, orbr, tcam_fairing, mirror_stay, cockpit_shelf], post=thin_plates, wheel=wheel)
O = os.path.join(HERE, 'out'); os.makedirs(O, exist_ok=True); car.save_atlas(os.path.join(O, 'atlas.npz')); a = build.argv()
if a and a[0] == 'atlas': print('atlas only', car.size()); sys.exit(0)
maps = {'M_Livery': os.path.join(O, 'redbull_3_livery_1k.webp'), 'M_Livery_orm': os.path.join(O, 'livery_orm.webp'), 'M_Helmet': os.path.join(O, 'redbull_3_helmet.webp')}
maps = {k: v for k, v in maps.items() if os.path.exists(v)}
for l in map(int, a[0].split(',') if a else (0, 1, 2)): car.export(l, maps=maps)
car.manifest({'3': {'tcam': 'black', 'helmet': 'redbull_3_helmet.webp'}, '6': {'tcam': 'yellow', 'helmet': 'redbull_6_helmet.webp'}},
             sources=['research/cars/redbull/dossier.md', 'research/cars/redbull/spec.json'],
             approximations=['Scaled dimensions come from solved photo cameras, about +-10 to 30 mm; tags, photos and errors in spec.json', 'Rear flap opens 150 +-10 degrees, front flap 25 +-8 degrees',
                             *('Not measured: ' + s for s in car.spec['never_measured'])])
print(car.size(), 'tolerances mm', car._tol, 'atlas', round(car.atlas_mm), 'mm')
