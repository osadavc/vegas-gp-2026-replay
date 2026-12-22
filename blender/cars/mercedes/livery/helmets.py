"""Turns _helmet_<n>.svg (side wrap + crown seen from above) into helmet_<n>.png, the azimuth/elevation map that livery.py bakes.
uv run --with numpy --with pillow python blender/cars/mercedes/livery/helmets.py
Wrap panel: x = (az+180)*k, y = (90-el)*k. Crown panel: centre (1060,220), radius (90-el)*k, azimuth 0 (visor) at the bottom, driver's left at the right. k = 880/360."""
import json, os, subprocess, tempfile
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); K = 880/360; S = 4; W, H = 3600, 1500; SPLIT = 33.
for n in (63, 12):
    with tempfile.TemporaryDirectory() as t:
        png = os.path.join(t, 'h.png'); json.dump([dict(svg=f'{D}/_helmet_{n}.svg', png=png, width=1240*S, height=440*S)], open(t+'/j.json', 'w')); subprocess.run(['node', os.path.join(D, '..', '..', '..', 'lib', 'f1base', 'svg2png.mjs'), t+'/j.json'], check=True)
        a = np.asarray(Image.open(png).convert('RGBA')).astype('f4')
    az, el = np.meshgrid((np.arange(W)+.5)/W*360-180, 90-(np.arange(H)+.5)/H*150); r = (90-el)*K; t = np.radians(az)
    x = np.where(el > SPLIT, 1060 + r*np.sin(t), (az+180)*K)*S - .5; y = np.where(el > SPLIT, 220 + r*np.cos(t), r)*S - .5
    x = np.clip(x, 0, a.shape[1]-1.01); y = np.clip(y, 0, a.shape[0]-1.01); i, j = y.astype(int), x.astype(int); f, g = (y-i)[..., None], (x-j)[..., None]
    p = (a[i, j]*(1-g) + a[i, j+1]*g)*(1-f) + (a[i+1, j]*(1-g) + a[i+1, j+1]*g)*f; Image.fromarray((p+.5).astype('u1'), 'RGBA').save(f'{D}/helmet_{n}.png'); print('helmet', n)
