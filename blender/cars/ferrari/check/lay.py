"""Photo beside render, and the render's outlines on the photo. uv run --with numpy --with pillow python lay.py <render.jpg with .json beside it> <out.jpg> [--row]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')); r = Image.open(sys.argv[1]).convert('RGB'); j = json.load(open(sys.argv[1][:-4] + '.json')); p = Image.open(os.path.join(ROOT, j['photo'])).convert('RGB'); W, H = p.size; a, b, c, d = j['crop']
p = p.crop((round(a*W), round(b*H), round(c*W), round(d*H))).resize(r.size, Image.LANCZOS); g = np.asarray(r.convert('L').filter(ImageFilter.GaussianBlur(1)), float); e = np.hypot(*np.gradient(g)); m = np.clip((e-7)/12, 0, 1)[..., None]
o = Image.fromarray((np.asarray(p)*(1-m) + np.array([0, 255, 255])*m).astype('u1')); q = [p, r, o]; row = '--row' in sys.argv; w = r.width*(3 if row else 1); S = Image.new('RGB', (w, r.height*(1 if row else 3)))
for i, x in enumerate(q): S.paste(x, (i*r.width, 0) if row else (0, i*r.height))
S.save(sys.argv[2], quality=90); print(S.size)
