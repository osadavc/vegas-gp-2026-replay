"""compare.py <renderdir> <key> <mode> <out.jpg> [gamma] [crop u0,v0,u1,v1 as shares]: photo, render, and photo with the render's outline"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); d, k, m, out = sys.argv[1:5]; g = float(sys.argv[5]) if len(sys.argv) > 5 else .8; cr = [float(v) for v in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
q = json.load(open(f'{H}/cams.json'))[k]; b = json.load(open(f'{d}/{k}_box.json')); r = Image.open(f'{d}/{k}_{m}.png').convert('RGBA'); s = r.width/(b[2]-b[0]); im = Image.open(os.path.join(H, q['img'])).convert('RGB')
ph = im.transform(r.size, Image.AFFINE, (1/s, 0, b[0], 0, 1/s, b[1]), Image.BICUBIC).point(lambda v: int(255*(v/255)**g)); bg = Image.new('RGBA', r.size, (92, 98, 106, 255)); R = Image.alpha_composite(bg, r).convert('RGB')
al = np.asarray(r)[..., 3] > 127; e = al ^ np.asarray(Image.fromarray(al).filter(ImageFilter.MinFilter(3))); inner = np.asarray(R.convert('L').filter(ImageFilter.FIND_EDGES)).astype(float) > 46; O = np.asarray(ph).copy(); O[inner & al] = O[inner & al]*.35+np.array([0, 210, 255])*.65; O[e] = (255, 0, 200); O = Image.fromarray(O)
T = [ph, R, O]
if cr: w, h = r.size; T = [t.crop((int(cr[0]*w), int(cr[1]*h), int(cr[2]*w), int(cr[3]*h))) for t in T]
w, h = T[0].size; land = w > h*1.7; S = Image.new('RGB', (w, h*3+16) if land else (w*3+16, h)); [S.paste(t, (0, i*(h+8)) if land else (i*(w+8), 0)) for i, t in enumerate(T)]
if max(S.size) > 2000: S.thumbnail((2000, 2000), Image.LANCZOS)
S.save(out, quality=91); print(out, S.size)
