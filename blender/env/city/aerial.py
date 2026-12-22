"""Ground and roof picture: public-domain NAIP aerial, turned into night by the lamps registered while building."""
from parts import *
from PIL import ImageDraw
from scipy.ndimage import map_coordinates, zoom, gaussian_filter
W_, H_ = 3072, 4096
def grid(w, h): x = GX0 + (np.arange(w) + .5) / w * (GX1 - GX0); y = GY1 - (np.arange(h) + .5) / h * (GY1 - GY0); return np.meshgrid(x, y)
def mask(polys, w=W_, h=H_, values=None):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); q = lambda c: [((x - GX0) / (GX1 - GX0) * w, (GY1 - y) / (GY1 - GY0) * h) for x, y in c]
    for p in polys:
        for g in (p.geoms if hasattr(p, 'geoms') else [p]):
            if g.is_empty or g.geom_type != 'Polygon': continue
            d.polygon(q(np.array(g.exterior.coords)[:, :2]), fill=255); [d.polygon(q(np.array(r.coords)[:, :2]), fill=0) for r in g.interiors]
    return np.asarray(im).astype(np.float32) / 255
def bake(roofs, concrete=(), dark=()):
    Image.MAX_IMAGE_PIXELS = None; src = np.asarray(Image.open(f'{ROOT}/data/geo/imagery/naip.jpg').convert('RGB')); X, Y = grid(W_, H_); out = np.zeros((H_, W_, 3), np.float32)
    for s in range(0, H_, 256):
        c, r = img_px('naip', X[s:s + 256], Y[s:s + 256]); inside = (c > 2) & (r > 2) & (c < src.shape[1] - 3) & (r < src.shape[0] - 3); e = np.minimum.reduce([c, r, src.shape[1] - c, src.shape[0] - r]) * META['naip']['res'] * .8
        for k in range(3): out[s:s + 256, :, k] = map_coordinates(src[..., k], [r, c], order=1, mode='nearest', output=np.float32) * inside * np.clip(e / 60, 0, 1)
    A = (out / 255) ** 2.2 * .62; del out, src; g = A.mean(2, keepdims=True); A = g + (A - g) * .85
    m = mask(concrete)[..., None]; rng = np.random.default_rng(1); A = A * (1 - m) + m * (.16 + .03 * zoom(rng.normal(size=(H_ // 8, W_ // 8)), 8, order=1).astype(np.float32)[..., None]) * np.array([1.05, 1, .92], np.float32)
    w, h = W_ // 4, H_ // 4; gx, gy = grid(w, h); P = np.stack([gx.ravel(), gy.ravel()], 1); z = ground(P[:, 0], P[:, 1]) + .2; L = irradiance(np.concatenate([P, z[:, None]], 1), np.broadcast_to([0, 0, 1.], (len(P), 3))).reshape(h, w, 3)
    L = np.stack([zoom(L[..., k], 4, order=1) for k in range(3)], 2).astype(np.float32); r = mask(roofs)[..., None]; L = L * (1 - r) + r * (np.array([.040, .034, .036], np.float32) + .10 * np.minimum(L, .4))
    v = np.clip(A * L * 4, 0, 1) ** (1 / 2.2); im = Image.fromarray((v * 255 + rng.random(v.shape)).clip(0, 255).astype(np.uint8)); im.save(f'{TEX}/aerial.webp', quality=74, method=5); im.resize((W_ // 3, H_ // 3)).save(f'{TEX}/aerial_small.png'); print('aerial', os.path.getsize(f'{TEX}/aerial.webp') // 1000, 'kB', flush=True)
def footprints():
    ps = []
    for k, e in WAY.items():
        t = e.get('tags', {})
        if 'building' in t or 'building:part' in t:
            p = osm_poly(f'{k[0]}{k[1]}')
            if not p.is_empty and GX0 < p.centroid.x < GX1 and GY0 < p.centroid.y < GY1: ps.append(p)
    return ps
