#!/usr/bin/env python3
"""Put a render over a photo or drawing, lined up by two or more matching points.
  uv run --with numpy --with pillow python blender/lib/f1base/overlay.py out.jpg <photo> <render> --pts "px,py>rx,ry px,py>rx,ry ..." [--affine] [--alpha .5] [--mode blend|edges|split|flicker]
px,py: a point in the photo, rx,ry: the same point in the render (pixels). Two points give scale, rotation and shift; three or more with --affine also fit shear.
Good points: wheel centres (side), tyre contact patches, halo pin, wing tips. Prints how far each point misses after the fit."""
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageChops


def fit(src, dst, affine):
    src, dst = np.array(src, float), np.array(dst, float)
    if affine and len(src) >= 3: A = np.column_stack([src, np.ones(len(src))]); M = np.linalg.lstsq(A, dst, rcond=None)[0].T
    else:
        z, w = src[:, 0]+1j*src[:, 1], dst[:, 0]+1j*dst[:, 1]; zm, wm = z.mean(), w.mean(); a = ((w-wm)*np.conj(z-zm)).sum()/(abs(z-zm)**2).sum(); b = wm-a*zm; M = np.array([[a.real, -a.imag, b.real], [a.imag, a.real, b.imag]])
    e = np.linalg.norm(src @ M[:, :2].T + M[:, 2] - dst, axis=1); return M, e


def main():
    a = sys.argv[1:]; opt = lambda k, d: a[a.index('--'+k)+1] if '--'+k in a else d; out, photo, render = a[:3]; pairs = [p.split('>') for p in opt('pts', '').split()]; P = [tuple(map(float, p.split(','))) for p, _ in pairs]; R = [tuple(map(float, r.split(','))) for _, r in pairs]
    ph, re = Image.open(photo).convert('RGB'), Image.open(render).convert('RGB'); M, e = fit(P, R, '--affine' in a); print('render px per photo px', np.round(np.sqrt(abs(np.linalg.det(M[:, :2]))), 4), ' miss at points (render px):', np.round(e, 1)); re2 = re.transform(ph.size, Image.AFFINE, tuple(M.ravel()), Image.BICUBIC); al = float(opt('alpha', .5)); mode = opt('mode', 'blend')
    if mode == 'edges': g = re2.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v: min(255, v*4)); o = ph.copy(); o.paste(Image.new('RGB', ph.size, (255, 30, 60)), (0, 0), g)
    elif mode == 'split': o = ph.copy(); n = 10; w = ph.width//n; [o.paste(re2.crop((i*w, 0, (i+1)*w, ph.height)), (i*w, 0)) for i in range(1, n, 2)]
    else: o = Image.blend(ph, re2, al)
    o.save(out, quality=92)


if __name__ == '__main__': main()
