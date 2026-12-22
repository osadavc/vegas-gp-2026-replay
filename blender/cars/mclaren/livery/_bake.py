"""Bakes the livery with f1base.livery and finishes the pictures before they are saved:
  python blender/cars/mclaren/livery/_bake.py bake <livery folder> <atlas.npz> [--size 4096] [--only 81]
1. visible carbon weave on the bare parts of the halo and the intake lip (T-camera frames, cockpit_top);
2. the other driver's floor board is made transparent; the model paints both boards with M_LiveryCut, which has an alpha test."""
import fnmatch, os, re, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'lib', 'f1base'))
import livery as L
K = np.array([11, 12, 15], 'f4')
#         part, tow width in mm, strength
ramp = lambda v, a, b: np.clip((v-a)/(b-a), 0, 1)
ARMS = lambda P: np.where(P[..., 1] > 0, ramp(P[..., 0], 1110, 1230), ramp(P[..., 0], 1290, 1430)*.9)                     # the middle and the right front of the tube are plain black
PLATE = lambda P: np.maximum(ramp(P[..., 1], -110, -40), .25)
WEAVE = [('halo', 5., 58., ARMS), ('halo_plate', 5., 50., PLATE), ('airbox_lip', 5., 32., None), ('mirror_blade_*', 2.6, 9., None), ('headrest', 2.6, 5., None)]
OWN = {'1': 'board1_*', '81': 'board81_*'}


def window(c, size):
    x0, y0, x1, y1 = c['rect']; return slice(max(0, int((1-y1)*size)), min(size, int(np.ceil((1-y0)*size)))), slice(max(0, int(x0*size)), min(size, int(np.ceil(x1*size))))


def finish(img, num, charts):
    a = np.asarray(img.convert('RGB')).astype('f4').copy(); size = a.shape[0]; alpha = np.full(a.shape[:2], 255, 'u1')
    for c in charts:
        for glob, w, amp, where in WEAVE:
            if not fnmatch.fnmatchcase(c['name'], glob) and not fnmatch.fnmatchcase(c['part'], glob): continue
            P = c['P']; su = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))]); sv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1).max(0))])
            ys, xs = window(c, size); x0, y0, x1, y1 = c['rect']; s = np.clip(((np.arange(xs.start, xs.stop)+.5)/size-x0)/(x1-x0), 0, 1); t = np.clip((1-(np.arange(ys.start, ys.stop)+.5)/size-y0)/(y1-y0), 0, 1); us, vs = (t, s) if c['rot90'] else (s, t)
            q = np.interp(us, c['u'], su); r = np.interp(vs, c['v'], sv); f = np.sin(np.pi*q/w)[:, None]*np.sin(np.pi*r/w)[None]; f = f if c['rot90'] else f.T
            z = a[ys, xs]; bare = np.clip(1-np.abs(z-K).max(-1)/10, 0, 1)[..., None]; fade = min(1, 1.2*w*size/L_MM[0]/1.9)
            if where: g = where(P)[np.ix_(np.interp(us, c['u'], np.arange(len(c['u']))).round().astype(int), np.interp(vs, c['v'], np.arange(len(c['v']))).round().astype(int))]; bare = bare*(g if c['rot90'] else g.T)[..., None]
            a[ys, xs] = z + bare*np.clip(f*.85+.16, 0, 1)[..., None]*amp*fade*np.array([1, .99, .95], 'f4'); break
        if c['part'].startswith('board') and not fnmatch.fnmatchcase(c['part'], OWN[num]):
            ys, xs = window(c, size); g = max(1, size//800); alpha[max(0, ys.start-g):ys.stop+g, max(0, xs.start-g):xs.stop+g] = 0
    return Image.merge('RGBA', (*Image.fromarray(np.clip(a+.5, 0, 255).astype('u1')).split(), Image.fromarray(alpha)))


L_MM = [1.]
if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda k, d: A[A.index('--'+k)+1] if '--'+k in A else d; charts, spec, mm = L.load_atlas(A[2]); L_MM[0] = mm; plain = Image.Image.save; done = {}
    def save(self, fp, *a, **k):
        m = re.search(r'_(\d+)_livery(_1k)?\.webp$', str(fp))
        if not m: return plain(self, fp, *a, **k)
        if not m[2]: done[m[1]] = self = finish(self, m[1], charts)
        else:
            f = done.pop(m[1]); al = f.getchannel('A').resize(self.size, Image.BOX).point(lambda v: 255 if v > 127 else 0); self = Image.merge('RGBA', (*f.convert('RGB').resize(self.size, Image.LANCZOS).split(), al))
        return plain(self, fp, *a, exact=True, **k)
    Image.Image.save = save; L.bake(A[1], A[2], L.place(A[1], None), int(opt('size', 4096)), opt('only', None))
