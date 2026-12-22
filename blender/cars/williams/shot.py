"""Free camera render. tools/bl blender/cars/williams/shot.py -- <glb> <out dir> <mode> <livery or -> <helmet or -> name:camx,camy,camz:tx,ty,tz:lens ...   (metres, car frame: x left, y rearward, z up)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from f1base import render as R
a = sys.argv[sys.argv.index('--')+1:]; names = []
for v in a[5:]:
    if ':' not in v: names.append(v); continue
    n, c, t, l = v.split(':'); f = lambda s: tuple(map(float, s.split(','))); R.VIEWS[n] = (f(c), f(t), ('ortho', float(l[1:])) if l[0] == 'o' else float(l)); names.append(n)
R.render(a[0], a[1], names, a[2], 1500, 24, livery=None if a[3] == '-' else a[3], helmet=None if a[4] == '-' else a[4])
