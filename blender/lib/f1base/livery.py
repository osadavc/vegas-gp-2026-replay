#!/usr/bin/env python3
"""Livery projector. Bakes orthographic artwork (design-frame mm) into the car's UV atlas, by surface position and normal.

  uv run --with numpy --with pillow python blender/lib/f1base/livery.py bake <livery dir> <atlas.npz> [--out blender/cars/<team>/out] [--size 4096] [--only 14]
  uv run --with numpy --with pillow python blender/lib/f1base/livery.py templates <livery dir> <atlas.npz>      tracing templates of the real geometry

Artwork files, SVG (1 unit = 1 mm) or PNG with the same extent as the default viewBox. Every view is drawn as you SEE the car, so text is never mirrored:
  side_L   svg x =  x (rearward to the right), svg y = -z      seen from the car's left
  side_R   svg x = -x (nose to the right),     svg y = -z      seen from the car's right
  top      svg x =  x,                         svg y =  y      seen from above, nose to the left
  front    svg x =  y,                         svg y = -z      seen from the front
  rear     svg x = -y,                         svg y = -z      seen from behind
  bottom   svg x =  x,                         svg y = -y      seen from below
A name may be limited to parts:  <view>.<part glob>.svg , e.g. top.fw*.svg, side_L.rw_endplate_L.svg, rear.rw*.svg. Aliases from the car brief:
  wing_front = top.fw*   wing_rear = rear.rw*   endplates = side_L.*endplate_L and, mirrored, side_R.*endplate_R   (endplates_L / endplates_R to differ)
  helmet_<n>.svg: svg x = azimuth in degrees (-180..180, 0 = visor centre, + = driver's left), svg y = -elevation (-90..60)
Transparent areas fall through to the next best view, then to the base colour. See README for livery.json and decals."""
import fnmatch, json, os, re, resource, subprocess, sys, tempfile, xml.etree.ElementTree as ET
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(_k, '2')
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
#        axis towards the viewer, (index, sign) of svg x and svg y
VIEWS = {'side_L': ((0, 1, 0), (0, 1), (2, -1)), 'side_R': ((0, -1, 0), (0, -1), (2, -1)), 'top': ((0, 0, 1), (0, 1), (1, 1)), 'front': ((-1, 0, 0), (1, 1), (2, -1)), 'rear': ((1, 0, 0), (1, -1), (2, -1)), 'bottom': ((0, 0, -1), (0, 1), (1, -1))}
BOX = {'side_L': (-1300, -1200, 5700, 1200), 'side_R': (-4400, -1200, 5700, 1200), 'top': (-1300, -1000, 5700, 2000), 'bottom': (-1300, -1000, 5700, 2000), 'front': (-1000, -1200, 2000, 1200), 'rear': (-1000, -1200, 2000, 1200), 'helmet': (-180, -90, 360, 150)}
ALIAS = {'wing_front': [('top', 'fw*', 0)], 'wing_rear': [('rear', 'rw[0-9]*', 0)], 'wing_rear_top': [('top', 'rw[0-9]*', 0)], 'endplates': [('side_L', '*endplate_L', 0), ('side_R', '*endplate_R', 1)], 'endplates_L': [('side_L', '*endplate_L', 0)], 'endplates_R': [('side_R', '*endplate_R', 0)],
         'endplates_in': [('side_R', '*endplate_L', 0), ('side_L', '*endplate_R', 1)]}
DEFAULT = {'base': '#c9ced6', 'gamma_blend': 14, 'scale': 1.0,
           # view preference per part: a view wins where normal x bias is largest. Sides win on the upper bodywork because liveries are drawn from the side.
           'bias': {'*': {'top': 1.}, 'body': {'side_L': 2.4, 'side_R': 2.4, 'front': .8, 'rear': .7}, 'airbox': {'side_L': 1.9, 'side_R': 1.9}, 'chassis': {'side_L': 1.05, 'side_R': 1.05, 'front': .75}, 'halo': {'top': 1.1, 'front': .9}, 'cover': {'side_L': 3, 'side_R': 3}},
           'parts': {}, 'finish': {}, 'decals': [], 'drivers': {}}


def hexrgb(h): h = h.lstrip('#'); h = ''.join(c*2 for c in h) if len(h) == 3 else h; return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], 'f4')/255


class Art:
    """One artwork layer: 8-bit RGBA raster plus its mm frame. Colours are premultiplied while sampling."""
    def __init__(s, img, box): img = img if img.mode == 'RGBA' else img.convert('RGBA'); s.a, s.box = np.asarray(img), box; img.close()
    def sample(s, X, Y):
        x0, y0, w, h = s.box; H, W = s.a.shape[:2]; out = np.zeros(X.shape + (4,), 'f4'); u = (X-x0)/w*W - .5; v = (Y-y0)/h*H - .5; ok = (u > -1) & (v > -1) & (u < W) & (v < H)
        if not ok.any(): return out
        u = np.clip(u[ok], 0, W-1.001); v = np.clip(v[ok], 0, H-1.001); i, j = v.astype('i4'), u.astype('i4'); f, g = (v-i).astype('f4')[:, None], (u-j).astype('f4')[:, None]; i1, j1 = np.minimum(i+1, H-1), np.minimum(j+1, W-1)
        def px(a, b): q = s.a[a, b].astype('f4')/255; q[:, :3] *= q[:, 3:]; return q
        out[ok] = (px(i, j)*(1-g) + px(i, j1)*g)*(1-f) + (px(i1, j)*(1-g) + px(i1, j1)*g)*f; return out


def prepare(path, kind, scale, ctx, tmp, jobs, driver):
    """Personalise an SVG for one driver and queue it for rasterising. Returns (key, box)."""
    if path.lower().endswith('.png'): return path, BOX[kind]
    ET.register_namespace('', 'http://www.w3.org/2000/svg'); ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink'); src = open(path, encoding='utf8').read()
    for k, v in ctx.items(): src = src.replace('{%s}' % k, str(v))
    root = ET.fromstring(src)
    for par in list(root.iter()):                                              # data-driver="14 18": only on those cars; data-driver="!14": on the others
        for ch in list(par):
            d = ch.get('data-driver')
            if d and ((d[0] == '!' and driver in d[1:].split()) or (d[0] != '!' and driver not in d.split())): par.remove(ch)
    vb = root.get('viewBox'); box = tuple(float(v) for v in re.split(r'[ ,]+', vb.strip())) if vb else BOX[kind]
    if not vb: root.set('viewBox', ' '.join(map(str, box)))
    W, H = max(8, round(box[2]*scale)), max(8, round(box[3]*scale)); root.set('width', str(W)); root.set('height', str(H)); root.set('preserveAspectRatio', 'none'); txt = ET.tostring(root, encoding='unicode'); key = os.path.join(tmp, f'{len(jobs)}_{re.sub("[^A-Za-z0-9]+", "_", os.path.basename(path))}')
    open(key + '.svg', 'w', encoding='utf8').write(txt); jobs.append(dict(svg=key + '.svg', png=key + '.png', width=W, height=H)); return key + '.png', box


def rasterise(jobs, tmp):
    if jobs: f = os.path.join(tmp, 'jobs.json'); json.dump(jobs, open(f, 'w')); subprocess.run(['node', os.path.join(HERE, 'svg2png.mjs'), f], check=True)


def frame(d):
    """Decal frame: centre, right, up, towards the viewer."""
    n = d.get('dir', 'left'); n = {'left': (0, 1, 0), 'right': (0, -1, 0), 'top': (0, 0, 1), 'front': (-1, 0, 0), 'rear': (1, 0, 0), 'bottom': (0, 0, -1)}.get(n, n) if isinstance(n, str) else n; n = np.array(n, 'f8'); n /= np.linalg.norm(n)
    up = np.array(d.get('up', (0, 0, 1) if abs(n[2]) < .8 else (0, -1, 0)), 'f8'); up -= (up@n)*n; up /= np.linalg.norm(up); rt = np.cross(n, up)          # the design frame is left-handed: right = n x up
    a = np.radians(d.get('rot', 0)); return np.array(d['at'], 'f8'), rt*np.cos(a) + up*np.sin(a), up*np.cos(a) - rt*np.sin(a), n


def load_atlas(path):
    z = np.load(path, allow_pickle=False); meta = json.loads(str(z['meta'])); return [dict(m, P=z[f'P{i}'].astype('f4'), N=z[f'N{i}'].astype('f4'), u=z[f'u{i}'], v=z[f'v{i}']) for i, m in enumerate(meta)], json.loads(str(z['spec'])), float(z['mm'])


def texels(c, size, pad=5, tile=512):
    """Yield (pixel window, positions, normals) tiles of a chart, gutter included. Small tiles keep the bake under 1 GB."""
    x0, y0, x1, y1 = c['rect']; a, b = max(0, int(np.floor(x0*size))-pad), min(size, int(np.ceil(x1*size))+pad); e, f = max(0, int(np.floor((1-y1)*size))-pad), min(size, int(np.ceil((1-y0)*size))+pad)
    for yy in range(e, f, tile):
        for xx in range(a, b, tile):
            y2, x2 = min(f, yy+tile), min(b, xx+tile); s = np.clip(((np.arange(xx, x2)+.5)/size - x0)/(x1-x0), 0, 1); t = np.clip((1-(np.arange(yy, y2)+.5)/size - y0)/(y1-y0), 0, 1); us, vs = (t, s) if c['rot90'] else (s, t)
            i = np.interp(us, c['u'], np.arange(len(c['u']))); j = np.interp(vs, c['v'], np.arange(len(c['v']))); i0 = np.minimum(i.astype(int), len(c['u'])-2); j0 = np.minimum(j.astype(int), len(c['v'])-2); fi = (i-i0).astype('f4')[:, None, None]; fj = (j-j0).astype('f4')[None, :, None]
            def g(A): return (A[np.ix_(i0, j0)]*(1-fj) + A[np.ix_(i0, j0+1)]*fj)*(1-fi) + (A[np.ix_(i0+1, j0)]*(1-fj) + A[np.ix_(i0+1, j0+1)]*fj)*fi
            P, N = g(c['P']), g(c['N']); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
            if not c['rot90']: P, N = P.transpose(1, 0, 2), N.transpose(1, 0, 2)
            yield (slice(yy, y2), slice(xx, x2)), P, N


def pick(table, part, default=None):
    r = dict(default or {})
    for k in sorted(table, key=lambda k: (k != '*', '*' in k, len(k)), reverse=False):
        if fnmatch.fnmatchcase(part, k): r.update(table[k]) if isinstance(table[k], dict) else r.update(base=table[k])
    return r


LIVE = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'public', 'models', 'cars'))


def place(folder, out):
    """Output folder: <car folder>/out next to the livery folder. Only the demo may write to the live folder; cars go there through tools/publish_car.py."""
    car = os.path.dirname(os.path.abspath(folder)); demo = os.path.basename(car) == 'demo'
    if out and os.path.abspath(out) == LIVE and not demo: sys.exit(f'livery.py: unfinished cars must not go to public/models/cars. Leave out --out (writes to {car}/out), then run: python3 tools/publish_car.py {os.path.basename(car)}')
    return out or (LIVE if demo else os.path.join(car, 'out'))


def targets(name, files):
    """Where one artwork file goes: [(view, part glob, mirrored)]. Empty when the name is unknown or other files already cover it."""
    base, _, glob = name.partition('.'); uses = ALIAS.get(base) or ([(base, glob or '*', 0)] if base in VIEWS else [])
    return [u for u in uses if 'endplates_' + u[1][-1] not in files] if base == 'endplates' else uses


def bake(folder, atlas, out, size=4096, only=None):
    charts, spec, mm = load_atlas(atlas); cfg = json.loads(json.dumps(DEFAULT)); f = os.path.join(folder, 'livery.json'); user = json.load(open(f)) if os.path.exists(f) else {}
    for k, v in user.items(): cfg[k] = {**cfg[k], **v} if isinstance(v, dict) and isinstance(cfg.get(k), dict) else v
    team = cfg.get('team', spec['team']); files = {}; orm = None
    for fn in sorted(os.listdir(folder)):
        n, e = os.path.splitext(fn)
        if e.lower() in ('.svg', '.png') and not n.startswith('_'): files.setdefault(n, os.path.join(folder, fn))
    if size < 3000: cfg['scale'] = max(.25, cfg['scale']*size/4096)
    for num, drv in (cfg['drivers'] or {'1': {}}).items():
        if only and num != only: continue
        ctx = {'number': num, 'team': team, **spec.get('colors', {}), **cfg.get('colors', {}), **{k: v for k, v in drv.items() if isinstance(v, str)}}
        with tempfile.TemporaryDirectory() as tmp:
            jobs, layers, decals, hel = [], [], [], None
            for n, p in files.items():
                if n == f'helmet_{num}': hel = prepare(p, 'helmet', 2048/360, ctx, tmp, jobs, num); continue
                if n.startswith('helmet_') or n.startswith('decal_'): continue
                base, _, glob = n.partition('.'); uses = targets(n, files)
                if not uses: print('  ignored', os.path.basename(p), '- endplates_L and endplates_R already cover both sides' if base == 'endplates' else '- no view of this name'); continue
                k, box = prepare(p, uses[0][0], cfg['scale']*(1.6 if base.startswith(('wing', 'endpl')) or glob else 1), ctx, tmp, jobs, num); layers += [dict(view=v, glob=g, flip=m, key=k, box=box) for v, g, m in uses]
            for d in cfg['decals']:
                q = str(d.get('driver', '')).split()
                if q and num not in q: continue
                name = d['file']; name = [name := name.replace('{%s}' % a, str(b)) for a, b in ctx.items()][-1]; p = os.path.join(folder, name); w = d['size'][0]; kind = (0, 0, d['size'][0], d['size'][1]); vb = None
                if not os.path.exists(p): raise SystemExit(f'decal file missing: {p}')
                if p.endswith('.svg'):
                    m = re.search(r'viewBox="([^"]+)"', open(p, encoding='utf8').read()); vb = [float(v) for v in re.split(r'[ ,]+', m[1].strip())] if m else None; sc = min(6., cfg['scale']*2.4)*w/(vb[2] if vb else w); BOX['decal'] = kind; key, _ = prepare(p, 'decal', sc, ctx, tmp, jobs, num)
                else: key = p
                decals.append((d, key))
            rasterise(jobs, tmp); cache = {}; load = lambda k, b: cache.setdefault(k, Art(Image.open(k), b))
            for l in layers: l['art'] = load(l['key'], l['box'])
            decals = [(d, frame(d), Art(Image.open(k), (-d['size'][0]/2, -d['size'][1]/2, *d['size']))) for d, k in decals]; img = np.empty((size, size, 3), 'u1'); img[:] = (hexrgb(cfg['base'])*255+.5).astype('u1'); fin = np.zeros((size, size, 3), 'u1') if cfg['finish'] else None; byte = lambda a: (np.clip(a, 0, 1)*255+.5).astype('u1')
            for c, win, P, N in ((c, *t) for c in charts for t in texels(c, size)):
                part = c['part']; pc = pick(cfg['parts'], part); col = np.broadcast_to(hexrgb(pc.get('base', cfg['base'])), P.shape).copy()
                if c['node'] == 'wheel':                                       # wheel covers: art in the wheel's own frame, centre at 0,0
                    ls = [l for l in layers if l['glob'] != '*' and fnmatch.fnmatchcase(part, l['glob'])]
                else: ls = [l for l in layers if fnmatch.fnmatchcase(part, l['glob'])]
                if any(l['glob'] != '*' for l in ls): ls = [l for l in ls if l['glob'] != '*' or pc.get('general')]   # a part with its own artwork ignores the general views
                by = {}
                for l in ls:                                                   # a layer aimed at this part replaces the general one for that view
                    if l['view'] not in by or (l['glob'] != '*' and by[l['view']]['glob'] == '*'): by[l['view']] = l
                allow = pc.get('views'); bias = pick(cfg['bias'], part); acc = np.zeros(P.shape[:2] + (4,), 'f4'); W = np.zeros(P.shape[:2] + (1,), 'f4'); S = []
                for v, l in by.items():
                    if allow is not None and v not in allow: continue
                    ax, (ix, sx), (iy, sy) = VIEWS[v]; w = (N @ np.array(ax, 'f4')) * bias.get(v, 1.); w = np.where(w > .06, w, 0)
                    if not w.any(): continue
                    X = P[..., ix]*sx*(-1 if l['flip'] else 1); S.append((w, l['art'].sample(X, P[..., iy]*sy)))
                if S:                                                          # sharp soft-max over views, weighted by what each view really covers
                    M = np.maximum.reduce([w*(a[..., 3] > .02) for w, a in S]); M = np.where(M > 0, M, 1)
                    for w, a in S: k = ((w/M)**cfg['gamma_blend'])[..., None]*(a[..., 3:] > .02); acc += a*k; W += k
                    acc = np.where(W > 0, acc/np.maximum(W, 1e-9), 0); col = col*(1-acc[..., 3:]) + acc[..., :3]
                for d, (o, rt, up, n), art in decals:
                    if not any(fnmatch.fnmatchcase(part, g) for g in d.get('parts', ['*'])): continue
                    q = P - o.astype('f4'); lo = q.reshape(-1, 3); r = max(d['size'])*.75 + d.get('depth', 120)
                    if (np.abs(lo).min(0) > r).any(): continue
                    dz = q @ n; m = (np.abs(dz) < d.get('depth', 120)) & (N @ n > d.get('min_facing', .15))
                    if not m.any(): continue
                    a = art.sample(q @ rt, -(q @ up)); a[~m] = 0; k = d.get('opacity', 1.); col = col*(1-a[..., 3:]*k) + a[..., :3]*k
                img[win] = byte(col)
                if fin is not None:
                    rgh, met = pc.get('finish', cfg.get('default_finish', [.3, 0.])); R, Mt = np.full(P.shape[:2], rgh, 'f4'), np.full(P.shape[:2], met, 'f4')
                    for h, (r, m) in cfg['finish'].items(): near = np.abs(col - hexrgb(h)).max(-1) < .035; R[near] = r; Mt[near] = m
                    fin[win] = byte(np.stack([np.ones_like(R), R, Mt], -1))
            layers = decals = cache = by = S = art = ls = None; l = a = None     # release the artwork before encoding
            I = Image.fromarray(img); os.makedirs(out, exist_ok=True); b = os.path.join(out, f'{team}_{num}_livery'); I.save(b + '.webp', quality=cfg.get('quality', 90), method=4); I.resize((1024, 1024), Image.LANCZOS).save(b + '_1k.webp', quality=88, method=5); print(f'[livery] {b}.webp {os.path.getsize(b+".webp")/1e6:.2f} MB', flush=True)
            if fin is not None and orm is None: orm = True; Image.fromarray(fin).resize((1024, 1024), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(atlas)), 'livery_orm.webp'), quality=90)
            if hel: h = Image.open(hel[0]).convert('RGBA'); bg = Image.new('RGBA', h.size, tuple(int(v*255) for v in hexrgb(drv.get('helmet_base', '#e8eaee'))) + (255,)); bg.alpha_composite(h); bg.convert('RGB').resize((2048, 1024), Image.LANCZOS).save(os.path.join(out, f'{team}_{num}_helmet.webp'), quality=90); print('[livery] helmet', num)
    cov = sum((c['rect'][2]-c['rect'][0])*(c['rect'][3]-c['rect'][1]) for c in charts); print(f'[livery] atlas {mm:.0f} mm wide, {mm/size:.2f} mm per texel, {cov*100:.0f}% used, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6/(1 if sys.platform == "darwin" else 1/1e3):.0f} MB')


def templates(folder, atlas):
    """_template_<view>.svg: outlines and grid lines of the finished geometry. Trace over them; files starting with _ are ignored by bake."""
    charts, spec, _ = load_atlas(atlas)
    for v, (ax, (ix, sx), (iy, sy)) in VIEWS.items():
        x0, y0, w, h = BOX[v]; L = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#fff"/>']; ax = np.array(ax); wb = spec['wheelbase']; order = []
        for c in charts:
            if c['node'] == 'wheel': continue
            P, N = c['P'], c['N']; f = N @ ax; nu, nv = P.shape[:2]; X, Y = P[..., ix]*sx, P[..., iy]*sy; seg = []
            for k, (a, st) in enumerate(((0, max(1, nu//14)), (1, max(1, nv//14)))):
                for i in [*range(0, (nu, nv)[k], st), (nu, nv)[k]-1]:
                    x, y, g = (X[i], Y[i], f[i]) if k == 0 else (X[:, i], Y[:, i], f[:, i]); on = g > .08; run = []
                    for q in range(len(x)+1):
                        if q < len(x) and on[q]: run.append(f'{x[q]:.0f},{y[q]:.0f}')
                        else:
                            if len(run) > 1: seg.append('M' + ' '.join(run))
                            run = []
            if seg: order.append((float((P @ ax).max()), f'<path id="{c["name"]}" d="{"".join(seg)}" fill="none" stroke="#{"c33" if "chassis" in c["part"] else "36c" if c["part"] == "body" else "777"}" stroke-width="1.2"/>'))
        for i, r in ((0, spec['wheels']['front']['r']), (wb, spec['wheels']['rear']['r'])):
            if v.startswith('side'): L.append(f'<circle cx="{i*sx}" cy="{-r}" r="{r}" fill="none" stroke="#bbb" stroke-width="3"/>')
        L += [s for _, s in sorted(order)] + ['</svg>']; p = os.path.join(folder, f'_template_{v}.svg'); open(p, 'w').write('\n'.join(L)); print(p)


if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: a[a.index('--'+k)+1] if '--'+k in a else d
    if len(a) < 3: raise SystemExit(__doc__)
    if a[0] == 'bake' and not os.environ.get('VEGAS_SLOT'):                    # wait for one of the machine-wide heavy slots
        os.environ['VEGAS_SLOT'] = '1'; os.execvp('python3', ['python3', '-I', os.path.join(HERE, '..', '..', '..', 'tools', 'slot.py'), 'heavy', '3', sys.executable, os.path.abspath(__file__), *a])
    if a[0] == 'templates': templates(a[1], a[2])
    else: bake(a[1], a[2], place(a[1], opt('out', None)), int(opt('size', 4096)), opt('only', None))
