"""Paints helmet_14.png and helmet_18.png (azimuth/elevation maps) for the Las Vegas weekend. Run: uv run --with numpy --with pillow --with fonttools python helmets.py
Marks are laid on the sphere in their own tangent plane, so they do not stretch towards the crown. Drawn after team photos of the weekend (photos/helmet_*.jpg)."""
import json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from gen_livery import mark, word
W, H = 3600, 1500; az, el = np.meshgrid((np.arange(W)+.5)/W*360-180, 90-(np.arange(H)+.5)/H*150)
unit = lambda a, e: np.stack([np.cos(np.radians(e))*np.cos(np.radians(a)), np.cos(np.radians(e))*np.sin(np.radians(a)), np.sin(np.radians(e))*np.ones_like(np.radians(a))], -1)
P = unit(az, el); hexc = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], 'f4')
ss = lambda d, w=.12: np.clip(.5 + d/w, 0, 1)                                  # soft step, degrees


def local(a, e, rot=0):
    n = unit(np.array(a, float), np.array(e, float)); E = np.array([-np.sin(np.radians(a)), np.cos(np.radians(a)), 0]); N = np.cross(n, E); c = np.clip(P @ n, -1, 1); x, y = P @ E, P @ N; r = np.degrees(np.arccos(c))/np.maximum(1e-6, np.hypot(x, y)); x, y = x*r, -y*r; t = np.radians(rot)
    return x*np.cos(t) + y*np.sin(t), -x*np.sin(t) + y*np.cos(t)


class Map:
    def __init__(s, base): s.a = np.tile(hexc(base), (H, W, 1)); s.jobs = []
    def fill(s, m, c): m = m[..., None]; s.a = s.a*(1-m) + hexc(c)*m
    def art(s, name, a, e, h, rot=0, c='#ffffff', g=None, w=None, svg=None, clear=None):
        """Mark with height h degrees centred at azimuth a, elevation e."""
        if svg: aw, body = svg
        else: aw, body = mark(name, c, g)
        if clear: x, y = local(a, e, rot); s.fill(ss(.8 - np.hypot(np.maximum(np.abs(x) - (w or aw*h)/2 - .8, 0), np.maximum(np.abs(y) - h/2 - .8, 0)), .3)*ss(90-np.hypot(x, y)), clear)
        s.jobs.append((aw, body, a, e, h, rot, w or aw*h))
    def finish(s, out):
        with tempfile.TemporaryDirectory() as t:
            J = []
            for i, (aw, body, *_) in enumerate(s.jobs):
                p = f'{t}/{i}.svg'; open(p, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-.3 -.4 {aw+.6} 1.8">{body}</svg>'); J.append(dict(svg=p, png=p[:-3]+'png', width=int((aw+.6)*130), height=234))
            json.dump(J, open(t+'/j.json', 'w')); subprocess.run(['node', os.path.join(D, '..', '..', '..', 'lib', 'f1base', 'svg2png.mjs'), t+'/j.json'], check=True)
            for j, (aw, body, a, e, h, rot, w) in zip(J, s.jobs):
                I = np.asarray(Image.open(j['png']).convert('RGBA')).astype('f4'); ih, iw = I.shape[:2]; x, y = local(a, e, rot); u = (x/(w/aw) + aw/2 + .3)*iw/(aw+.6); v = (y/h + .5 + .4)*ih/1.8; ok = (u > 1) & (v > 1) & (u < iw-2) & (v < ih-2) & (P @ unit(np.array(a, float), np.array(e, float)) > .2)
                u, v = u[ok], v[ok]; j0, i0 = u.astype(int), v.astype(int); f, q = (v-i0)[:, None], (u-j0)[:, None]; px = (I[i0, j0]*(1-q) + I[i0, j0+1]*q)*(1-f) + (I[i0+1, j0]*(1-q) + I[i0+1, j0+1]*q)*f; k = px[:, 3:]/255; s.a[ok] = s.a[ok]*(1-k) + px[:, :3]*k
        Image.fromarray(np.clip(s.a+.5, 0, 255).astype('u1')).convert('RGBA').save(out); print(os.path.basename(out))


def visor(m):
    """Eye port (behind the dark visor) and the team's sun strip."""
    m.fill(ss(74 - np.abs(az))*ss(14-el)*ss(el+21), '#0b0c10'); k = ss(75-np.abs(az))*ss(27-el)*ss(el-14); m.fill(k, '#101214'); m.fill(k*ss(33-np.abs(az)), '#0c4f3f')
    m.art('', 0, 20.5, 6.4, svg=(9.6, word('ASTON MARTIN', 0, 1, 1, 9.6, '#fff', 500)))
    for s in (1, -1):
        m.fill(k*ss(9.5-np.abs(az-s*58)), '#e9ecec'); m.art('glenfiddich', s*41, 20.5, 2.0, w=13); m.art('elemis', s*58, 20.5, 2.5, c='#14202a', w=13); m.art('', s*71, 20.5, 4, svg=(1.4, '<ellipse cx=".7" cy=".5" rx=".6" ry=".42" fill="none" stroke="#fff" stroke-width=".2"/>'))


def curve(pts):
    """Distance in degrees from a smooth line through (azimuth, elevation) points, and the position along it (0..1)."""
    p = unit(*np.array(pts, float).T); t = np.linspace(0, len(p)-1, 36*len(p)); q = np.stack([np.interp(t, np.arange(len(p)), p[:, i]) for i in range(3)], 1)
    for _ in range(60): q[1:-1] = (q[:-2] + 2*q[1:-1] + q[2:])/4
    q /= np.linalg.norm(q, axis=1)[:, None]; best = np.full((H, W), -2.); arg = np.zeros((H, W))
    for i, v in enumerate(q): c = P @ v; k = c > best; best[k] = c[k]; arg[k] = i
    return np.degrees(np.arccos(np.clip(best, -1, 1))), arg/len(q)


def helmet18():
    m = Map('#eceeef'); lines = [[(22, 27), (30, 40), (46, 50), (66, 54)], [(44, 27), (54, 42), (78, 54), (120, 56)], [(66, 26), (84, 38), (112, 44), (146, 40)], [(72, 14), (92, 25), (120, 28), (160, 22)], [(74, 6), (96, 10), (125, 12), (165, 4)], [(72, -6), (92, -8), (118, -10), (160, -18)], [(66, -20), (86, -24), (112, -30), (150, -38)], [(44, -27), (62, -33), (84, -38), (108, -50)], [(34, -30), (50, -40), (70, -47), (92, -58)], [(118, 42), (142, 32), (172, 28)], [(95, 25), (118, 4), (150, -12)]]
    dots = .5 + .25*(np.cos(np.radians(az*4*90/1.0*1.0)) + np.cos(np.radians(el*4*90)))                        # dot raster, one degree pitch
    for L in lines:
        for s in (1, -1):
            d, t = curve([(s*a, e) for a, e in L]); w = 2.6*np.sin(np.pi*np.clip(t*.86+.1, 0, 1))**.8 + .25; v = np.clip(1.25 - d/w, 0, 1); m.fill(np.where(d < w*.45, 1., ss(v - dots, .25)*(d < w*1.25)), '#15171b')
    visor(m); K = '#121417'; m.art('aramco', 0, 34.5, 8.5, c=K, w=33, clear='#eceeef'); m.art('acura_logo', 0, 58, 7.5, c=K); m.art('', 0, 70, 4.1, svg=(6.4, word('KIRKOSWALD', 0, 1, 1, 6.5, K, 800)))                   # crown marks where the T-camera shows them
    m.art('', 0, 75.6, 1.9, svg=(13.5, f'<path d="M0,0H14V1H0Z" fill="{K}"/>')); m.art('', 0, 87, 18.5, svg=(1.65, f'<path d="M1.56,.19 L.825,0 L1.435,1Z M1.145,.905 L.6,.015 L.195,.33 L0,.937Z M.36,.055 L.195,.15 L.27,.01Z" fill="{K}"/>'))
    for x in (-6, 5.5): d = np.hypot(local(0, 89.5)[0] - x, local(0, 89.5)[1] + 6.6); m.fill(ss(1.7-d, .3), '#5a5e61'); m.fill(ss(1.0-d, .3), '#9a9ea0')      # screws of the crown
    m.art('cw', 180, 70, 18, c='#15171b', g='#1f2fd0')
    for s in (1, -1):
        m.art('valvoline', s*47, 38, 6, rot=-s*10, c=K, w=26, clear='#eceeef'); m.art('jcb', s*72, 36, 6.6, rot=-s*14, clear='#eceeef'); m.art('cw', s*103, 15, 13, rot=-s*4, c='#15171b', g='#1f2fd0', clear='#eceeef'); m.art('coreweave', s*103, 1, 4.6, rot=-s*4, c=K, w=25, clear='#eceeef')
        m.fill(ss(4.2-np.hypot(*local(s*82, 6))), '#33383d'); m.fill(ss(2.6-np.hypot(*local(s*82, 6))), '#8d9498'); m.fill(ss(3.6-np.abs(az-s*24))*ss(1.1-np.abs(el+30-(np.abs(az)-24)*.18)), '#1b1e21')
    m.art('cognizant', 57, -46, 5, rot=8, c=K, w=26, clear='#eceeef'); m.art('air', -50, -44, 6.5, rot=-6, c=K, clear='#eceeef'); m.art('maaden_logo', 0, -34, 4.6, c=K); m.art('maaden', 0, -40, 3.6, c=K, w=20); m.art('krown', 0, -54, 5, c=K); m.finish(f'{D}/helmet_18.png')


def helmet14():
    R, LB, Y, RD = '#1b4fa6', '#4fb1e0', '#efd712', '#d42a2c'; m = Map(R); A = np.abs(az)
    edge = lambda e: np.interp(e, [14, 27, 42, 56, 65, 72, 76, 90], [46, 44, 60, 79, 110, 187, 205, 205])                                  # crown panel against the side panels
    side = ss(A-edge(el), .3)*ss(el-4); m.fill(side, LB); m.fill(side*ss(A-100+(el-20)*.4, .3), RD); m.fill(side*ss(A-128+(el-20)*.4, .3), Y); m.fill(side*ss(A-152+(el-20)*.4, .3), R)
    gx, gy = local(0, 90); q = 5.2; cx, cy = np.floor(gx/q), np.floor(gy/q); fx, fy = np.abs(gx/q-cx-.5), np.abs(gy/q-cy-.5); rr = np.hypot(cx+.5, cy+.5)*q; rnd = np.modf(np.abs(np.sin(cx*12.99+cy*78.23)*43758.5))[0]; sz = np.clip(.47 - rr/110, 0, .47)
    chk = (np.maximum(fx, fy) < sz) & (A < edge(el)-3) & (el > 41) & (el < 66) & (A > 14) & ((np.abs(local(0, 64)[0]) > 30) | (np.abs(local(0, 64)[1]) > 8)); m.fill((chk & (rnd > .62)).astype('f4'), '#f3f6f8'); m.fill((chk & (rnd <= .62)).astype('f4'), '#5fb6e4')
    m.fill(ss(1.25-np.abs(A-edge(el))*np.cos(np.radians(np.minimum(el, 80))), .3)*ss(el-13), Y); m.fill(ss(1.0-np.abs(el-29.2), .3)*ss(edge(el)-A), Y)
    m.fill(ss(4-el)*ss(A-70), R); d, _ = curve([(76, 14), (95, 10), (125, 2), (178, -4)]); m.fill(ss(1.1-d, .3), Y); d, _ = curve([(-76, 14), (-95, 10), (-125, 2), (-178, -4)]); m.fill(ss(1.1-d, .3), Y)
    chin = np.interp(el, [-60, -46, -30, -20, 0], [22, 36, 62, 74, 74]); m.fill(ss(chin-A, .3)*ss(-20-el, .3), Y); m.fill(ss(A-chin, .3)*ss(chin+34-A, .3)*ss(-14-el, .3), '#3d93cf')
    visor(m); K = '#15181c'; m.art('aramco', 0, 36, 9.5, w=36); m.art('aramco', 0, 64, 11, w=54)
    for s in (1, -1):
        m.art('valvoline', s*76, 43, 5.2, rot=-s*12, w=24); m.art('', s*66, 31.5, 4, svg=(6.2, word('finetwork', 0, 1, 1, 6.2, '#fff', 800)), rot=-s*3)
        m.fill(ss(4.2-np.hypot(*local(s*82, 6))), '#123a80'); m.fill(ss(2.6-np.hypot(*local(s*82, 6))), '#5e6a78'); m.fill(ss(5-np.abs(az-s*22))*ss(1.5-np.abs(el+28-(np.abs(az)-22)*.12)), '#8d8420')
        m.art('', s*45, -28.5, 3.4, svg=(4.2, word('Cetilar', 0, 1, 1, 4.2, K, 800, 1)))
        m.art('', s*66, -36, 6, svg=(4.9, word('Flexicar', 0, 1, 1, 4.9, '#e8f2f8', 600)), rot=s*6)
        m.art('cognizant' if s > 0 else 'coreweave', s*62, -48, 4, rot=s*8, w=22); m.art('coreweave' if s > 0 else 'cognizant', s*112, -14, 5, w=26)
    m.art('', 0, -29.5, 5, svg=(2.0, word('B', 0, 1, .8, .7, K, 500) + word('&', .75, .55, .5, .45, K, 500) + word('O', 1.2, 1, .8, .85, K, 500))); m.art('maaden_logo', 0, -38, 4.2, c=K); m.art('maaden', 0, -43.5, 3.8, c=K, w=22); m.finish(f'{D}/helmet_14.png')


if __name__ == '__main__': helmet18(); helmet14()
