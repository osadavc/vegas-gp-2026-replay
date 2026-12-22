"""Paint public/models/env/crowd_faces.webp from the baked head views: uv run --with numpy --with pillow python blender/env/crowd/faces.py
8 faces across; rows: men, women, men (second set of masks), women (second set). Cells of 192 x 288.
First set: R shade (0.5 = unchanged), G hair (brows, beard, lashes), B white of the eye. Second set: R redness (lips, cheeks), G dark eye (iris), B shine.
"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '../../../public/models/env/crowd_faces.webp'); D = np.load(os.path.join(here, 'face_bake.npz')); W, H = 192, 288
Y, X = np.mgrid[0:H, 0:W].astype('f4')
blur = lambda a, r: np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(r)), 'f4') / 255
fblur = lambda a, r: np.asarray(Image.fromarray(a.astype('f4'), 'F').resize((W // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 2)).resize((W, H), Image.BICUBIC)) if False else (blur(a * .5 + .5, r) * 2 - 1)
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); g = lambda x, y, rx, ry: np.exp(-((X - x) / rx) ** 2 - ((Y - y) / ry) ** 2)
def noise(seed, cx, cy): return np.asarray(Image.fromarray(np.random.default_rng(seed).random((cy, cx)).astype('f4'), 'F').resize((W, H), Image.BICUBIC))
def strokes(seed, mask, n, length, angle, spread=.35, width=1):
    """Many short hairs inside a mask."""
    r = np.random.default_rng(seed); K = 3; im = Image.new('L', (W * K, H * K), 0); d = ImageDraw.Draw(im); ys, xs = np.nonzero(mask > .25)
    if len(xs) == 0: return mask * 0
    for k in r.integers(0, len(xs), n):
        x, y = xs[k] + r.random(), ys[k] + r.random(); a = angle(x, y) + r.normal() * spread; l = length * r.uniform(.6, 1.3) * (.4 + .6 * mask[ys[k], xs[k]]); d.line([(x * K, y * K), ((x + np.cos(a) * l) * K, (y + np.sin(a) * l) * K)], fill=int(255 * r.uniform(.6, 1)), width=width)
    return np.asarray(im.resize((W, H), Image.LANCZOS), 'f4') / 255
rows = [[], [], [], []]
for si, sex in enumerate(('male', 'female')):
    ao, N, eye = D[sex + '_ao'], D[sex + '_n'], D[sex + '_eye']; ys, xs = np.nonzero(eye); R = xs > W / 2; ex, ey = xs[R].mean() - W / 2, ys.mean(); mid = W / 2
    nz = N[..., 2]; ny = N[..., 1]; relief = nz - fblur(nz, 9); fine = nz - fblur(nz, 3); my = 212 if sex == 'male' else 213; e2 = blur(eye, .7)
    lidline = np.clip(blur(eye, 1.6) * (1 - eye) * 3.2, 0, 1) * (Y < ey + 1)
    for f in range(8):
        shade = np.clip(ao, 0, 1) ** 1.25 * (1 + .42 * np.clip(relief, -.6, .6) + .35 * np.clip(fine, -.5, .5)); shade *= 1 + .05 * (noise(f + 10 * si, 24, 36) - .5) + .04 * (noise(f + 77, 90, 130) - .5)
        shade *= 1 - .20 * (g(mid - ex, ey + 9, 11, 5) + g(mid + ex, ey + 9, 11, 5)) * (1.3 if f in (2, 7) else .6)   # under the eyes
        if f in (2, 7) and si == 0:   # lines of an older face
            for s in (-1, 1): shade *= 1 - .13 * np.exp(-((X - (mid + s * (20 + .42 * (Y - 176)))) / 3.0) ** 2) * sm(170, 186, Y) * (1 - sm(200, 222, Y))
            shade *= 1 - .05 * (.5 + .5 * np.sin((Y - 70) * .75)) * g(mid, 88, 44, 14)
        # Eyes look straight ahead; the upper lid cuts the iris.
        iris = sum(1 - sm(5.6, 6.8, np.hypot(X - (mid + s * ex), Y - (ey - .4))) for s in (-1, 1)) * e2; catch = sum(g(mid + s * ex + 1.6, ey - 2.2, 1.0, 1.0) for s in (-1, 1)) * e2
        white = np.clip(e2 * (1 - iris) * .40 * (1 - .45 * sm(ey - 1, ey - 5, Y)) + catch * .9, 0, 1)
        red = (.95 if si and f in (1, 4, 6) else .55) * sm(.25, .6, g(mid, my - 3.5, 30, 5.6) * (1 - .5 * g(mid, my - 9.5, 5, 3)) + g(mid, my + 5.5, 27, 6.5)); red = np.maximum(red, .22 * (g(mid - 42, 176, 22, 18) + g(mid + 42, 176, 22, 18)) + .20 * g(mid, 172, 13, 14)); red *= 1 - e2
        lash = lidline * (.95 if si else .55); th, dy = (3.4, 0) if si else ([4.6, 5.4, 6.2, 4.8, 5.8, 5.0, 5.6, 4.4][f], [0, 1, -1, 0, 1, 0, -1, 1][f]); top = 20 if si else 17
        brow = np.zeros((H, W), 'f4')
        for s in (-1, 1): u = (X - mid) * s; c = ey - top - dy - 4.5 * np.sin(np.clip((u - 13) / 46, 0, 1) * 2.5); brow = np.maximum(brow, (1 - sm(th * .5, th * 1.05, np.abs(Y - c) * (1 + .8 * sm(36, 58, u)))) * sm(11, 17, u) * (1 - sm(52, 60, u)))
        hair = np.maximum(strokes(f + 3 * si, brow, 420, 6.5, lambda x, y: (-.35 if x > mid else np.pi + .35)) * .95, blur(brow, 1) * (.42 if si else .5))
        if si == 0 and f in (1, 4, 5, 6):   # stubble, full beard, moustache, short beard
            jaw = sm(150, 200, Y + .55 * np.abs(X - mid)) * (1 - g(mid, my, 21, 5.5)) * (1 - sm(240, 262, Y)) * (1 - g(mid, 172, 24, 24)); chin = sm(40, 60, np.abs(X - mid) + 3.2 * np.clip(Y - 204, 0, 99)) ; tash = sm(.35, .6, g(mid, my - 11, 30, 6.5))
            m = dict([(1, jaw * .75), (4, np.maximum(jaw * chin, tash)), (5, np.maximum(tash, jaw * .35)), (6, np.maximum(jaw * chin * .9, tash * .9))])[f]; m = np.clip(m, 0, 1); full = f in (4, 6)
            b = strokes(50 + f, m, 9000 if full else 2600, 7 if f == 4 else 4 if full else 1.4, lambda x, y: np.pi / 2 + (mid - x) * .006, .4); hair = np.maximum(hair, np.clip(b * (.95 if full else .55) + blur(m, 2) * (.55 if f == 4 else .40 if full else .22), 0, 1)); red *= 1 - .6 * np.clip(hair, 0, 1)
        if f in (3, 7):   # glasses: thin frame, faint tint
            fr = np.zeros((H, W), 'f4')
            for s in (-1, 1):
                u, v = np.abs(X - (mid + s * (ex + 1))) / 26, np.abs(Y - (ey + 5)) / 18; q = (u ** 3.2 + v ** 3.2) ** (1 / 3.2); fr = np.maximum(fr, 1 - sm(.03, .075, np.abs(q - 1))); shade *= 1 - .10 * (q < 1)
            fr = np.maximum(fr, (1 - sm(1, 2, np.abs(Y - ey + 2))) * (np.abs(X - mid) < ex - 25)); fr = np.maximum(fr, (1 - sm(1, 2.2, np.abs(Y - ey + 4))) * (np.abs(X - mid) > ex + 27)); shade *= 1 - .93 * fr; white *= 1 - fr; hair *= 1 - fr; red *= 1 - fr
        shade *= 1 - .85 * lash; hair = np.clip(np.maximum(hair, lash * .5), 0, 1)
        shine = np.clip(.8 * e2 + .55 * sm(.3, .7, g(mid, my + 5, 20, 4)) + .30 * g(mid, 168, 9, 12) + .22 * g(mid, 88, 40, 20), 0, 1)
        rows[si].append(np.stack([np.clip(shade * .5, 0, 1), hair, white], -1)); rows[si + 2].append(np.stack([np.clip(red, 0, 1), np.clip(iris, 0, 1), shine], -1))
a = np.concatenate([np.concatenate(r, 1) for r in rows], 0); Image.fromarray((a * 255 + .5).clip(0, 255).astype('u1'), 'RGB').save(out, quality=90, method=6); print(a.shape, os.path.getsize(out))
p = a[:H * 2]; m = a[H * 2:]; skin = np.array([.62, .42, .33]); hc = np.array([.10, .06, .04]); c = skin * p[..., :1] * 2 * (1 - m[..., :1] * np.array([.10, .42, .38])); c = c * (1 - p[..., 1:2]) + hc * p[..., 1:2] * (.4 + p[..., :1]); c = c * (1 - m[..., 1:2]) + np.array([.07, .04, .025]) * m[..., 1:2]; c = c * (1 - p[..., 2:3]) + .8 * p[..., 2:3]
Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(os.environ.get('PREVIEW', '/dev/null'), 'PNG')
