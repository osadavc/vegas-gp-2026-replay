"""Haas VF-26: shapes that differ from the shared library. Pure numpy, so the same patches can be projected onto photos without Blender."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import numpy as np
from f1base import bodywork as B, running as R, cockpit as CK
from f1base.geom import *

def load(path):
    """My spec.json with every {value, tag} entry unwrapped, also under keys the library does not know."""
    import json; from f1base import spec as SP
    def un(o):
        if isinstance(o, dict): return un(o['value']) if 'value' in o and 'tag' in o else {k: un(v) for k, v in o.items()}
        return o
    d = un(json.load(open(path))); return SP.merge(SP.DEFAULT, {k: v for k, v in d.items() if k not in ('_about', 'measurements', 'overall')})


CARBON = dict(mat='M_Carbon', chart=32.)


def both(*ps):
    out = []
    for p in ps: out += [p, p.mirror()]
    return out


def body(spec):
    """Library hull, plus the closed floor of the inlet between its lower lip and the survival cell."""
    out = B.body(spec); a = [(948, 440, 462), (1080, 520, 470), (1330, 520, 470)]; b = [(948, 262, 462), (1080, 270, 470), (1330, 290, 470)]
    out += both(*fairing(spec))
    return out + both(Patch('inlet_floor_L', plate(ruled(crom(a, 12), crom(b, 12), 6), 6), 'M_Duct', out='auto', lod=1, tol=2.))


FAIR = [  # x, then (y, z) from under the headrest over the leg down to the pod: inner foot, inner edge, crest (inner, outer), wall, crease, flare, pod
    [1376, (232, 628), (247, 640), (262, 645), (290, 648), (322, 649), (352, 649), (384, 646), (420, 636)],
    [1410, (232, 640), (247, 664), (264, 671), (290, 670), (324, 665), (356, 659), (390, 650), (428, 634)],
    [1450, (232, 665), (248, 700), (268, 712), (292, 711), (328, 697), (362, 680), (396, 660), (436, 632)],
    [1490, (232, 690), (250, 738), (270, 754), (296, 753), (332, 732), (366, 704), (400, 672), (440, 630)],
    [1530, (232, 706), (252, 772), (272, 790), (300, 788), (332, 764), (366, 724), (402, 682), (440, 628)],
    [1580, (232, 716), (254, 795), (276, 815), (302, 814), (326, 790), (352, 742), (386, 690), (428, 622)],
    [1650, (232, 720), (255, 794), (280, 812), (306, 819), (315, 794), (334, 742), (366, 686), (408, 612)],
    [1720, (232, 720), (255, 791), (284, 811), (308, 822), (312, 770), (326, 722), (352, 672), (384, 600)],
    [1778, (228, 718), (255, 788), (284, 811), (308, 824), (310, 754), (321, 712), (342, 664), (368, 592)]]


BEHIND = [  # the same for the white shoulder between the fairing's blunt end and the engine cover
    [1764, (246, 736), (288, 741), (312, 738), (329, 702), (347, 664), (370, 604)],
    [1820, (244, 735), (282, 729), (310, 711), (335, 682), (357, 645), (372, 598)],
    [1870, (232, 732), (274, 718), (307, 693), (333, 663), (353, 632), (367, 590)],
    [1920, (208, 738), (262, 722), (299, 694), (327, 661), (347, 628), (360, 590)],
    [1970, (184, 744), (238, 727), (281, 697), (318, 660), (344, 618), (352, 588)]]


def fairing(spec):
    """White bodywork that rises from the cockpit rim, swallows the halo leg and ends in a blunt upright edge beside the roll hoop (photos 01, 18, 20, video side view)."""
    X = A([r[0] for r in FAIR]); G = A([r[1:] for r in FAIR]); U = np.unique(np.concatenate([np.linspace(X[0], X[-1], 44), X])); Q = pchip(X, G.reshape(len(X), -1), U).reshape(len(U), -1, 2)
    S = np.stack([np.column_stack([np.full(68, x), np.vstack([crom(q[:2], 9)[:-1], crom(np.vstack([q[1], q[2:]]), 60)])]) for x, q in zip(U, Q)])
    X2 = A([r[0] for r in BEHIND]); G2 = A([r[1:] for r in BEHIND]); U2 = np.linspace(X2[0], X2[-1], 26); Q2 = pchip(X2, G2.reshape(len(X2), -1), U2).reshape(len(U2), -1, 2); S2 = np.stack([np.column_stack([np.full(34, x), crom(q, 34)]) for x, q in zip(U2, Q2)])
    m = S[-1, :, 1] < 316; E = np.stack([S[-1][m], S[-1][m] + [2, 0, 0] - (S[-1][m] - S[-1][m].mean(0))*[0, .03, .03], np.column_stack([S[-1][m][:, 0]+2, S[-1][m][:, 1], np.full(m.sum(), 712.)])])
    return [Patch('halo_fairing_in_L', S[:, :9], 'M_Livery', part='headrest', out=(1600, 0, 800), tol=.6), Patch('halo_fairing_L', S[:, 8:], 'M_Livery', part='body', out=(1600, 330, 300), tol=.6), Patch('deck_shoulder_L', S2, 'M_Livery', part='body', out=(1870, 330, 300), tol=.6), Patch('halo_fairing_end_L', E, 'M_Livery', part='body', out=(0, 280, 760), tol=.6, lod=1)]


def pylon(h, n=44):
    """Leading edge, trailing edge and half width of the front pylon at n heights."""
    L, T, t = A(h['pylon_lead']), A(h['pylon_trail']), A(h['pylon_half']); k = np.linspace(0, 1, len(L)); u = np.linspace(0, 1, n); return pchip(k, L, u), pchip(k, T, u), pchip(k, t[:, None], u)[:, 0]


def pylon_dist(h, Q):
    """Signed distance (roughly) from the points Q to the pylon."""
    L, T, t = pylon(h, 90); M = (L+T)/2; D = (L-T)/2; c = np.linalg.norm(D, axis=1); D = D/c[:, None]; S = Q.reshape(-1, 3); a = (S[:, None, 0]-M[None, :, 0])*D[None, :, 0] + (S[:, None, 2]-M[None, :, 1])*D[None, :, 1]; o = abs(-(S[:, None, 0]-M[None, :, 0])*D[None, :, 1] + (S[:, None, 2]-M[None, :, 1])*D[None, :, 0])
    i = o.argmin(1); r = np.arange(len(S)); a, o = a[r, i], o[r, i]; F = (abs(a/c[i])**2.1 + abs(S[:, 1]/t[i])**2.1)**(1/2.1); return (np.hypot(a, S[:, 1])*(1 - 1/np.maximum(F, 1e-3)) + np.maximum(o-6, 0)).reshape(Q.shape[:-1])


def halo(spec):
    """Hoop fitted to its outlines in photos 01, 04, 20 and the video side view. The front pylon is lofted between its two edges; the hoop swells into it with a smooth fillet."""
    h = spec['halo']; R = A(h['ring_x']); full = np.vstack([R[::-1]*[1, -1, 1], R[1:]]); C = crom(full, 1201)
    s = arclen(C); m = s[-1]/2; k = np.concatenate([np.arange(0, 76, 3), np.arange(76, 210, 7), np.linspace(212, m, 52)]); k = np.unique(np.concatenate([m-k, m+k])); C = np.stack([np.interp(k, s, C[:, i]) for i in range(3)], 1); q = h['ring']; X = C[:, 0]; b = X > 1330
    w = np.column_stack([prof([[a, b] for a, b, _ in q], abs(C[:, 1])), prof([[a, c] for a, _, c in q], abs(C[:, 1]))]); w[b] = np.column_stack([np.interp(X[b], [1330, 1500, 1640], [q[-1][1], 23, 20]), np.interp(X[b], [1330, 1500, 1640], [q[-1][2], 27, 20])])
    P = sweep(C, superellipse(1, 1, 2.5, 60), scale=w); n = P.shape[1]-1; c = P[:, :n].mean(1, keepdims=True); d = P[:, :n] - c; T = np.gradient(c[:, 0], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); I = np.cross(T, [0, 0, 1.]); I *= np.sign((I*(c[:, 0].mean(0)-c[:, 0])).sum(1, keepdims=True)); I /= np.linalg.norm(I, axis=1, keepdims=True)
    f = np.degrees(np.arctan2(d[..., 2], (d*I[:, None]).sum(-1)))  # angle round the tube: 0 towards the driver, 90 up
    near = abs(C[:, 1]) < 230; Q = P[near]; dr = Q - Q[:, :n].mean(1, keepdims=True); dr /= np.linalg.norm(dr, axis=-1, keepdims=True); g = np.linspace(0, 150, 121); best = np.zeros(Q.shape[:2]); open_ = np.ones(Q.shape[:2], bool); r = h['fillet']
    for t in g:                                                                # walk outwards until outside the smooth union of hoop and pylon
        dp = pylon_dist(h, Q + dr*t) + (.8 if t > 40 else 0); e = np.maximum(r - abs(t - dp), 0)/r; F = np.minimum(t, dp) - e*e*r/4; open_ &= F <= 0; best = np.where(open_, t, best)
    u = np.clip((dr@A([-.92, 0, -.4]) + .1)/.7, 0, 1); best = best*u*u*(3-2*u)*np.clip((228-abs(C[near, 1:2]))/60, 0, 1); best[:, n] = best[:, 0]; best = smooth1(smooth1(best, 1.6, axis=0), 1.2, axis=1); best[:, n] = best[:, 0]; N = Q + dr*best[..., None]; N[..., 2] = np.minimum(N[..., 2], np.maximum(Q[..., 2], (C[near, 2] + w[near, 1])[:, None])); P[near] = N        # never above the hoop's own top
    top = np.interp(abs(C[:, 1]), [0, 60, 200, 260], [16, 20, 46, 52]); Pi, Po = [], []                # black inner face up to this angle (photo 01), white above and outside
    for q, a, t in zip(P, f, top):
        o = np.argsort(a); a2 = np.concatenate([a[o]-360, a[o], a[o]+360]); q2 = np.vstack([q[:n][o]]*3); at = lambda v: np.stack([np.interp(v, a2, q2[:, i]) for i in range(3)], 1); Pi.append(at(np.linspace(-100, t, 22))); Po.append(at(np.linspace(t, 260, 45)))
    out = [Patch(nm, np.stack(q), 'M_Livery', 'halo', part=nm, tol=.4, out='in' if nm == 'halo_in' else 'auto') for nm, q in (('halo_in', Pi), ('halo_out', Po))]
    L, T, t = pylon(h); a = np.linspace(0, 2*np.pi, 57); co, si = np.cos(a), np.sin(a); rows = []
    for l, r_, bb, v in zip(L, T, t, np.linspace(0, 1, 44)):
        e = 2/2.1; m_ = (l + r_)/2; dd = (l - r_)/2; p = np.sign(co)*abs(co)**e; rows.append(np.column_stack([m_[0] + dd[0]*p, bb*np.sign(si)*abs(si)**e, m_[1] + dd[1]*p]))
    out.append(Patch('halo_strut', np.stack(rows), 'M_Livery', 'halo', part='halo', tol=.45)); return out


def headrest(spec):
    """Glossy black surround of the driver: level top beside the helmet, 45 degree ramp with the HIC lettering in front, raised pad behind the head."""
    h = spec['cockpit']['pad']; x0, x1 = h['x']; yo = h['y_out']; z = h['z']; m = 38
    # plan: inner edge from the front left end round the back of the helmet to the front right end; the outer edge is the bodywork
    a = crom(A([(x0, 176), (x0+60, 160), (x0+150, 150), (x0+215, 143), (x0+262, 116), (x0+284, 62), (x0+290, 0)]), 64); F = np.vstack([a, a[:-1][::-1]*[1, -1]]); n = len(F); rows = []
    for j, (x, y) in enumerate(F):
        g = 1 if y >= 0 else -1; k = np.clip(1 - abs(y)/118, 0, 1)**.5; Y = g*yo; X = x + (x1 - x)*k; o = A([X, Y*(1-k) + y*1.02*k]); q = np.linspace(0, 1, m-10)[:, None]; pl = A([x, y])*(1-q) + o*q
        ss = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); rise = lambda xx, yy: np.interp(xx, [x0-4, x0+8, x0+100, x0+118, x1], [z[0]-4, z[0], z[1]-6, z[1], z[1]+2]) + (z[2]-z[1])*ss((h['back_half']-abs(yy))/46)*ss((xx-x0-250)/60)
        top = np.column_stack([pl, [rise(p[0], p[1]) for p in pl]]); top[0, 2] -= 7; top[1, 2] -= 1.5; d = top[0]; nrm = A([(x - (x0+150))*.25, y]); nrm = nrm/max(np.linalg.norm(nrm), 1); dn = np.array([[d[0] - 3*nrm[0]*0, d[1], d[2] - v] for v in np.linspace(150, 6, 10)]); rows.append(np.vstack([dn, top]))
    G = np.stack(rows); e0, e1 = G[:1].copy(), G[-1:].copy(); e0[..., 2] = np.minimum(e0[..., 2], 560); e1[..., 2] = np.minimum(e1[..., 2], 560); G = np.concatenate([e0, G, e1]); return [Patch('headrest', G, 'M_Livery', part='headrest', lod=1, tol=.6, out=(x0+140, 0, 300))]


def cockpit(spec):
    return [p for p in CK.cockpit(spec) if p.name not in ('headrest', 'windscreen')] + headrest(spec)


def pedestal(spec):
    """Carbon base of the roll hoop: flares from under the airbox out to the deck, with the oval cooling recess (photos 01, 18; video side view)."""
    P = [[1766, (86, 838), (100, 800), (122, 768), (160, 750), (252, 742)], [1815, (90, 838), (104, 800), (126, 768), (164, 750), (246, 739)], [1864, (92, 838), (106, 800), (128, 768), (166, 750), (238, 736)], [1912, (92, 838), (105, 802), (124, 774), (152, 756), (202, 744)], [1958, (90, 838), (101, 808), (114, 784), (134, 768), (166, 753)], [2000, (86, 842), (95, 822), (104, 806), (116, 794), (140, 780)], [2040, (80, 850), (88, 838), (96, 828), (106, 818), (124, 806)]]
    X = A([r[0] for r in P]); G = A([r[1:] for r in P]); U = np.linspace(X[0], X[-1], 56); Q = pchip(X, G.reshape(len(X), -1), U).reshape(len(U), -1, 2); rows = []
    for x, q in zip(U, Q):
        c = crom(np.vstack([q, q[-1] + [5, -26]]), 48); r = ((x-1888)/62)**2 + ((c[:, 1]-806)/20)**2; d = 34*np.clip(1.25 - r, 0, 1)**.55; rows.append(np.column_stack([np.full(48, x), c[:, 0] - d, c[:, 1]]))
    return both(Patch('pedestal_L', np.stack(rows), 'M_Livery', part='pedestal_L', out=(1900, 0, 600), tol=.6))


def tcam_box(spec):
    """T-camera housing as on the Haas: 165 mm deep box wing with dark camera ends, two fins in front, one behind, and a bolted foot."""
    t = spec['details']['tcam']; x, z = spec['xc'] + t['x_dx'], t['z']; lx, ly, lz = t['size']; out = []; nd = 'tcam_housing'; ym = t['colour_half']
    def slab(y0, y1, mat, name, cap=()):
        Y = np.unique(np.concatenate([np.linspace(y0, y1, 13)])); rows = []
        for y in Y:
            u = abs(y)/(ly/2); cut = 34*np.clip((u-.72)/.28, 0, 1); e = np.sqrt(np.clip(1-np.clip((u-.95)/.05, 0, 1)**2, .12, 1)); r = rounded([(-lx/2, -lz*.30*e), (-lx/2 + 6, lz*.42*e), (lx*.1, lz*.5*e), (lx/2 - cut, lz*.40*e), (lx/2 - cut, -lz*.42*e), (0, -lz*.5*e)], [9, 12, 200, 6, 6, 200], 6, closed=True); r = np.vstack([r, r[:1]]); rows.append(np.column_stack([x + r[:, 0], np.full(len(r), y), z + r[:, 1]]))
        S = np.stack(rows)
        for k in cap: q = S[k:k+1] if k >= 0 else S[-1:]; mm = np.repeat(q.mean(1, keepdims=True), S.shape[1], 1); S = np.concatenate([mm, S]) if k == 0 else np.concatenate([S, mm])
        return Patch(name, S, mat, nd, chart='unit' if mat == 'M_TCam' else 32., tol=.6)
    out += [slab(-ym, ym, 'M_TCam', 'tcam'), slab(ym, ly/2-7, 'M_CarbonMatte', 'tcam_end_L'), slab(-ly/2+7, -ym, 'M_CarbonMatte', 'tcam_end_R'), slab(ly/2-7, ly/2, 'M_TCam', 'tcam_cap_L', (-1,)), slab(-ly/2, -ly/2+7, 'M_TCam', 'tcam_cap_R', (0,))]
    for j, (dx, y, hh) in enumerate(((-44, 43, 38), (-44, -43, 38), (52, 0, 32))):
        b, c = z + lz*.44, z + lz*.5 + hh; a = [(x+dx-13, 7), (x+dx+15, 7)]; M = [[(x+dx-14, y+s*w0, b), (x+dx+16, y+s*w0, b)] for s, w0 in ((1, 9), (-1, 9))]
        R4 = lambda q, hw, zz, x0, x1: A([(x0, y-hw, zz), (x1, y-hw, zz), (x1, y+hw, zz), (x0, y+hw, zz), (x0, y-hw, zz)]); out.append(Patch(f'tcam_fin{j}', np.stack([R4(0, 9, b, x+dx-16, x+dx+18), R4(0, 6.5, (b+c)/2, x+dx-8, x+dx+16), R4(0, 3.5, c, x+dx+1, x+dx+13), R4(0, .2, c+.5, x+dx+6, x+dx+8)]), 'M_CarbonMatte', nd, chart=32., lod=0, tol=.5, cu=True, cv=True))
    p0, p1 = t['post']; bx = x - 16; s = superellipse(54, 24, 2.6, 28)
    out.append(Patch('tcam_post', np.stack([np.column_stack([bx + s[:, 0], s[:, 1], np.full(len(s), v)]) for v in np.linspace(p0, p1, 6)]), 'M_CarbonMatte', nd, chart=32., tol=.7, lod=1))
    s = superellipse(66, 34, 5, 40); fz = p0 + 13; out.append(Patch('tcam_foot', np.stack([np.column_stack([bx + s[:, 0]*k, s[:, 1]*k, np.full(len(s), v)]) for v, k in ((p0 - 14, 1), (fz - 2, 1), (fz, .97), (fz, .6))]), 'M_CarbonMatte', nd, chart=32., tol=.5, lod=1, cu=True))
    out += [Patch(f'tcam_bolt{j}{k}', revolve([(-1.5, 0), (-1.5, 2.6), (.5, 3.2)], 11, axis='x') + [bx - 66*(1 if k else .985), y, p0 + 6], 'M_Steel', nd, lod=0, double=True) for j, y in enumerate((-29, -19, 19, 29)) for k in (1,)]
    out += [Patch('tcam_lens_'+n, revolve([(-2, 0), (-2, 7), (1, 9)], 17, axis='x') + [x-lx/2+1.5, y, z+2], 'M_Lens', nd, lod=0, double=True) for n, y in (('L', 106), ('R', -106), ('C', 0))]
    out += [Patch(f'ers_light{j}', rbox((4, 5, 4), 1.5) + [bx - 67, y, p0 + 7], 'M_ErsLight', nd, lod=0) for j, y in enumerate((-8, 0, 8))]; return out


def details(spec):
    d = dict(spec['details'], tcam=None); return R.details(dict(spec, details=d)) + tcam_box(spec)


def airbox(spec):
    """Round-arched roll hoop intake: a rounded shell that flows into the engine cover, black lip, inverted-V struts inside, flared carbon base."""
    a = spec['airbox']; S = A(a['shell']); X = np.concatenate([np.linspace(S[0, 0], S[0, 0]+60, 8), np.linspace(S[0, 0]+60, S[-1, 0], 36)[1:]]); q = pchip(S[:, 0], S[:, 1:], X); th = np.linspace(0, 2*np.pi, 73) - np.pi/2; rows = []
    for x, (zc, w, up, dn) in zip(X, q):
        c, s = np.cos(th), np.sin(th); e = 2/2.25; y = w*np.sign(c)*abs(c)**e; z = np.where(s > 0, up, dn)*np.sign(s)*abs(s)**e; rows.append(np.column_stack([x + (a['rake']*s)*np.clip(1-(x-X[0])/200, 0, 1), y, zc + z]))
    F = np.stack(rows); c = F[0].mean(0); out = [Patch('airbox', F, 'M_Livery', part='airbox', out=[X.mean(), 0, 910], tol=.7)]
    N = grid_normals(F); sg = 1 if ((F[:3]-c)*N[:3]).sum() > 0 else -1; L = rolled_edge(F, 'u0', a['lip'], 0, n=7, inset=sg); out.append(Patch('airbox_lip', L, 'M_Livery', part='airbox', out=[X[0]+60, 0, c[2]], tol=.6)); D = [L[-1]]
    for k in (.15, .5, 1.): D.append(L[-1]*[1, 0, 0] + A([300*k, 0, 0]) + (c + (L[-1]-c)*(1-.34*k))*[0, 1, 1])
    D.append(np.repeat(D[-1].mean(0)[None], len(D[-1]), 0)); out.append(Patch('airbox_duct', np.stack(D), 'M_Duct', out='in', tol=2, lod=1))
    for sgn, n in ((1, 'L'), (-1, 'R')): out.append(Patch('airbox_strut_'+n, sweep(resample(A([(1812, sgn*10, 1004), (1806, sgn*62, 826)]), 6), superellipse(5, 20, 2.2, 12), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=1))
    return out + pedestal(spec)


def cover(spec):
    """Engine cover above the shoulder line: one flank from the spine down, open behind the red airbox, raked at both ends."""
    f = spec['fin']; T = spec['body']['tracks']; sh, ha = A(T['shoulder']), A(T['haunch']); V = np.linspace(0, 1, 46); U = np.linspace(0, 1, 90); th = np.linspace(np.pi/2, 0, 17); P = np.zeros((90, 46, 3))
    for j, v in enumerate(V):
        x = f['front']['top'] + (f['front']['foot']-f['front']['top'])*v; X = x + (f['rear']['top'] + (f['rear']['foot']-f['rear']['top'])*v - x)*U
        zt, w, dr = prof(f['top'], X), prof(f['half_width'], X), prof(f['drop'], X); s = np.column_stack([prof(sh[:, [0, 1]], X), prof(sh[:, [0, 2]], X)]); h = np.column_stack([prof(ha[:, [0, 1]], X), prof(ha[:, [0, 2]], X)])
        if v < .36:                                                            # rounded spine
            a = np.interp(v, np.linspace(0, .36, 17), th); y, z = w*np.cos(a)**.88, zt - dr + dr*np.sin(a)**.88
        else:                                                                  # flank: tangent to the spine and to the body below
            t = (v-.36)/.64; p0 = np.column_stack([w, zt-dr]); L = np.linalg.norm(s-p0, axis=1)[:, None]; d = s-h; d /= np.linalg.norm(d, axis=1)[:, None]; p1 = p0 - np.array([0, 1.])*L*.34; p2 = s + d*np.minimum(L[:, 0]*.26, .5*np.maximum(s[:, 0]-w, 4)/np.maximum(-d[:, 0], .2))[:, None]; q = (1-t)**3*p0 + 3*(1-t)**2*t*p1 + 3*(1-t)*t*t*p2 + t**3*s; y, z = q.T
        P[:, j] = np.column_stack([X, y, z])
    E1 = P[-1]*[1, .45, 1] + [3, 0, -1.5]; E2 = P[-1]*[1, 0, 1] + [3.5, 0, -2]; F1 = P[0]*[1, .93, 1] + [3, 0, -6]; F2 = P[0]*[1, .84, 1] + [46, 0, -20]; G = np.concatenate([F2[None], F1[None], P, E1[None], E2[None]])
    p = Patch('fin_L', G, 'M_Livery', part='fin', out=[2500, 0, 700], tol=.8); q = p.mirror(); q.name = 'fin_R'; q.part = 'fin'; return [p, q]


def boards(spec):
    """Outer panel (MGM), slat (ZOOMEX) behind it, wide lower board, footplate and the struts."""
    b = spec['boards']; p = b['panel']; pl = A(b['plan']); out = []; x0, x1 = p['x']; z0, z1 = p['z']
    X = np.linspace(x0, x1, 16); t = (X-x0)/(x1-x0); r = 34; k = np.linspace(0, 1, 18)
    top = z1 - r + np.sqrt(np.clip(r*r - np.clip(r-(X-x0), 0, r)**2, 0, None)); y = p['y'][0] + (p['y'][1]-p['y'][0])*t
    M = np.stack([np.column_stack([X, y - 34*(1-kk)**2 + 8*np.sin(np.pi*t), z0 + (top-z0)*kk]) for kk in k], 1); out += both(Patch('board_panel_L', plate(M, 11), 'M_Livery', part='board_L', tol=.8))
    X = np.linspace(728, pl[-1, 0], 34); y = prof(pl, X); t = (X-X[0])/(X[-1]-X[0]); lo = 250 - 6*t; hi = prof(b['slat_top'], X)
    M = np.stack([np.column_stack([X, y - 10 - 22*np.sin(np.pi*kk)*(1-.4*t), lo + (hi-lo)*kk]) for kk in np.linspace(0, 1, 9)], 1); out += both(Patch('board_slat_L', plate(M, 10), 'M_Livery', part='board_L', tol=.8))
    M = np.stack([np.column_stack([X, y - 6 + 18*(1-kk)**2, 104 + 128*kk + 0*X]) for kk in np.linspace(0, 1, 7)], 1); out += both(Patch('board_low_L', plate(M, 9), 'M_Livery', part='board_L', tol=.8, lod=1))
    f = b['foot']; X = np.linspace(*f['x'], 30); y = prof(np.vstack([[640, 812], pl]), X); e = np.interp(X, [f['x'][0], f['x'][0]+110, 760, f['x'][1]], [f['y_out']-10, f['y_out'], f['y_out']-6, 752])
    M = np.stack([np.column_stack([X, y-40 + (e-y+40)*kk, f['z'] + 14*(2*kk-1)**2 + 0*X]) for kk in np.linspace(0, 1, 9)], 1); out += both(Patch('board_foot_L', plate(M, 9), tol=.8, **CARBON))
    M = np.stack([np.column_stack([np.linspace(700 + 60*kk, 1160 - 20*kk, 22), 330 + (806-60*np.linspace(0, 1, 22)-330)*kk, 236 + 34*np.sin(np.pi*np.linspace(0, 1, 22)) + 30*kk]) for kk in np.linspace(0, 1, 10)], 1); out += both(Patch('board_wing_L', plate(M, 12), tol=1., lod=1, **CARBON))
    out += both(Patch('board_strut_L', sweep(A([(664, 236, 466), (700, 460, 468), (742, 740, 454), (752, 812, 430)]), superellipse(7, 34, 2.2, 14), up=(1, 0, 0)), lod=1, tol=.8, **CARBON))
    for j, (a, c) in enumerate((((610, 210, 430), (650, 770, 250)), ((725, 480, 462), (715, 560, 250)))): out += both(Patch(f'board_stay{j}_L', tube([a, c], 3, 7), 'M_CarbonMatte', chart=32., lod=0))
    for j in range(5):                                                         # turning vanes at the floor's leading edge
        y = 320 + j*64; M = np.stack([crom([(1046 - j*4, y+22, z), (1116, y+4, z), (1215, y-6, z)], 12) for z in np.linspace(60, 152-j*8, 5)], 1); out += both(Patch(f'le_vane{j}_L', plate(M, 6), lod=0, **CARBON))
    return out


def fw_endplate(e):
    """S-curved in front view: outline from the side photo, separate half widths for the leading and trailing edges."""
    O = A(e['side']); X = np.linspace(O[0, 0], O[-1, 0], 60); lo, hi = np.interp(X, O[:, 0], O[:, 1]), np.interp(X, O[:, 0], O[:, 2]); k = np.linspace(0, 1, 30); rows = []
    for x, a, b in zip(X, lo, hi): z = a + (b-a)*k; t = np.clip((x+1055)/600, 0, 1); rows.append(np.column_stack([np.full(30, x), prof(e['y_lead'], z)*(1-t) + prof(e['y_trail'], z)*t, z]))
    return both(Patch('fw_endplate_L', plate(np.stack(rows), e['thick']), 'M_Livery', part='fw_endplate_L', tol=.6))


def front_wing(spec):
    f = spec['front_wing']; py = f['pylon']; s = dict(spec); g = dict(f); g['pylon'] = {'y': 120, 'x': [-1100, -1000], 'thick': 10, 'top_y': 110}
    g['endplate'] = dict(f['endplate'], y=[[-1055, 640], [-430, 640]]); fp = f['footplate']; g['footplate'] = {'plan': [[-1055, 690], [-420, 890]], 'z': [[-1055, 130], [-420, 130]], 'arch': 0, 'lip': 0, 'thick': 8}; dv = f['diveplane']; g['diveplane'] = None; s['front_wing'] = g
    out = [p for p in R.front_wing(s) if not p.name.startswith(('fw_pylon', 'fw_footplate', 'fw_endplate'))] + fw_endplate(f['endplate'])
    # swan-neck pylons that meet the flanks of the nose
    (xb0, xb1), (xt0, xt1) = py['x']; yb, yt = py['y']; z0, z1 = py['z']; k = np.linspace(0, 1, 12); q = np.linspace(0, 1, 16); rows = []
    for a in k: rows.append(np.column_stack([xb0 + (xt0-xb0)*a + ((xb1-xb0) + ((xt1-xt0)-(xb1-xb0))*a)*q, np.full(16, yb + (yt-yb)*a - 20*np.clip((a-.75)/.25, 0, 1)**2), np.full(16, z0-16 + (z1-z0+16)*a)]))
    th = 15*np.sqrt(np.clip(np.sin(np.linspace(.06, np.pi*.97, 16)), .05, 1))[None]*np.ones((12, 1)); out += both(Patch('fw_pylon_L', plate(np.stack(rows), th), tol=.8, lod=1, **CARBON))
    # footplate: flat beside the endplate, then an arch that curls down at its outer edge
    X = np.linspace(*fp['x'], 46); u = (X-X[0])/(X[-1]-X[0]); g1 = np.clip(u/.16, 0, 1)**.8; rows = []
    for x, uu, w in zip(X, u, g1):
        yo = fp['flat_y'] + (fp['tip_y']-fp['flat_y'])*np.sqrt(np.clip((uu-.1)/.12, 0, 1)); h = np.clip((uu-.1)/.2, 0, 1); pk = fp['flat_z'] + (fp['peak_z']-fp['flat_z'])*h; zt = fp['flat_z'] + (fp['tip_z']-fp['flat_z'])*h
        c = crom([(fp['inner']-3, fp['flat_z']+6), (fp['inner']+24, fp['flat_z']), (fp['inner']+(fp['flat_y']-fp['inner'])*(.35+.65*w), fp['flat_z']+2*h), ((fp['flat_y']+yo)/2-2, pk), (yo+.5, zt)], 26); rows.append(np.column_stack([np.full(26, x), c]))
    out += both(Patch('fw_footplate_L', plate(np.stack(rows), 8), 'M_Livery', part='fw_footplate_L', tol=.7))
    X = np.linspace(-705, -585, 8); M = np.stack([np.column_stack([X + 30*a, np.full(8, 776-10*a), 134 + 72*a + 0*X]) for a in np.linspace(0, 1, 5)], 1); out += both(Patch('fw_footvane_L', plate(M, 6), lod=0, **CARBON))
    # diveplane
    a, b = A(dv['root']), A(dv['tip']); y0 = 640; t = np.linspace(0, 1, 18); k = np.linspace(0, 1, 12)
    M = np.stack([np.column_stack([(a[0, 0]+(b[0, 0]-a[0, 0])*kk) + ((a[1, 0]-a[0, 0])*(1-kk)+(b[1, 0]-b[0, 0])*kk)*t, np.full(18, y0 + (dv['y1']-y0)*kk), a[0, 1] + (b[0, 1]-a[0, 1])*kk + (a[1, 1]-a[0, 1])*t - 26*np.clip((kk-.93)/.07, 0, 1)**2]) for kk in k], 1)
    out += both(Patch('fw_diveplane_L', plate(M, 8), 'M_Livery', part='fw_diveplane_L', tol=.7, lod=1))
    # tyre-temperature camera on the endplate top
    out += both(Patch('fw_sensor_L', sweep(A([(-772, 646, 372), (-772, 706, 374)]), superellipse(5, 5, 2, 10), up=(1, 0, 0)), 'M_CarbonMatte', chart=32., lod=0), Patch('fw_sensor_head_L', rbox((36, 26, 26), 11, 3) + [-772, 712, 374], 'M_CarbonMatte', chart=32., lod=0))
    return out


def rear_wing(spec):
    out = R.rear_wing(spec); p = spec['rear_wing']['pod']; x0, x1 = p['x']; z0, z1 = p['z']; s0, s1 = p['stalk_x']; w = p['half_width']
    n = 26; t = np.linspace(0, 1, n); X = x0 + (x1-x0)*t; zt = z1 - 30*np.clip(1-t/.12, 0, 1)**2 - 6*t; zb = z0 - 2*np.sin(np.pi*t); k = np.sqrt(np.clip(1-np.clip(1-t/.2, 0, 1)**2, .02, 1))*(1-.12*np.clip((t-.7)/.3, 0, 1)); ring = superellipse(1, 1, 3.2, 28); rows = []
    for x, a, b, kk in zip(X, zt, zb, k): rows.append(np.column_stack([np.full(len(ring), x), ring[:, 0]*w*kk, (a+b)/2 + ring[:, 1]*(a-b)/2*max(kk, .55)]))
    G = np.stack(rows); e0, e1 = G[:1].mean(1, keepdims=True), G[-1:].mean(1, keepdims=True); m = G.shape[1]; G = np.concatenate([np.repeat(e0, m, 1), G, np.repeat(e1, m, 1)])
    out.append(Patch('rw_pod', G, 'M_Livery', part='rw_pod', tol=.7))
    q = np.linspace(0, 1, 16); k = np.linspace(0, 1, 14); th = 26*np.sqrt(np.clip(np.sin(np.linspace(.06, np.pi*.97, 16)), .06, 1))[None]*np.ones((14, 1))
    M = np.stack([np.column_stack([s0 + (s1-s0+26*np.clip((.18-a)/.18, 0, 1)**2)*q, 0*q, np.full(16, 836 + (z0+26-836)*a)]) for a in k]); out.append(Patch('rw_pod_stalk', plate(M, th), 'M_CarbonMatte', chart=32., tol=.8))
    out.append(Patch('rw_link', sweep(A([(x1-14, 0, 975), (3786, 0, 988), (3871, 0, 936), (3900, 0, 902)]), superellipse(4, 9, 2.2, 12), up=(0, 1, 0)), 'M_Metal', 'body', lod=1, tol=.8))
    return out


def mirrors(spec):
    """Library housings on broad flat arms (they carry the FIX NETWORK lettering)."""
    m = spec['mirrors']; out = [p for p in R.mirrors(spec) if not p.name.startswith('mirror_stalk')]; C = crom(A(m['stalk']) + [spec['xc'], 0, 0], 22); c0, c1 = m['arm_chord']; k = np.linspace(0, 1, 22); q = np.linspace(0, 1, 18); c = (c0 + (c1-c0)*k)[:, None]
    M = np.stack([C[:, None, 0] + (q[None]-.5)*c, np.repeat(C[:, 1:2], 18, 1), np.repeat(C[:, 2:3], 18, 1) + 5*np.sin(np.pi*q)[None]], -1); th = m['arm_thick']*np.sqrt(np.clip(np.sin(np.linspace(.05, np.pi*.97, 18)), .05, 1))[None]*np.ones((22, 1))
    return out + both(Patch('mirror_arm_L', plate(M, th), 'M_Livery', part='mirror_arm_L', tol=.7, lod=1))


def nose_pods(spec):
    """Rounded camera pods on the flanks of the nose, with their metal collars."""
    n = spec['details']['nose_pod']; y0, y1 = n['y']; z0, z1 = n['z']; ly = y1-y0; p = rbox((n['length'], ly, z1-z0), 20, 6); c = np.array([n['x'], (y0+y1)/2, (z0+z1)/2]); r = (z1-z0)/2
    return both(Patch('nose_cam_L', p + c, 'M_CarbonMatte', chart=32., lod=1), Patch('nose_cam_collar_L', sweep(A([(n['x'], y0-34, c[2]), (n['x'], y0+4, c[2])]), superellipse(r*.9, r*1.7, 2.6, 24), up=(1, 0, 0)), 'M_Metal', lod=1),
                Patch('nose_cam_lens_L', revolve([(-2, 0), (-2, 9), (1, 11)], 17, axis='x') + [n['x']-n['length']/2, c[1]+18, c[2]], 'M_Lens', lod=0, double=True))


def wheel(spec, axle='front', side='L'):
    """Las Vegas wheels (photo 01): front = black dish with a flat recessed centre, rear = black ring with eight spokes in front of a bowl; steel nut with a red ring and a lime cap."""
    keep = ('tread', 'wall_', 'rim_lip', 'rim_barrel', 'brake_disc'); out = [q for q in R.wheel(spec, axle, side) if q.name.startswith(keep)]; w = spec['wheels'][axle]; hw = w['rim_w']/2; nd = 'wheel'
    ring = lambda pr, name, mat, n=73, chart='unit', **k: out.append(Patch(name, revolve(pr, n), mat, nd, chart, cu=True, **k))
    r0 = 158 if axle == 'front' else 166
    ring(rounded([(hw-34, 226), (hw-25, 223), (hw-23, r0+4), (hw-29, r0-3), (hw-48, r0-6)], [0, 4, 5, 5, 0], 5), 'cover', 'M_Livery', chart='livery', tol=.5, part='cover')
    for j in range(12): a = 2*np.pi*(j+.5)/12; out.append(Patch(f'cover_bolt{j}', revolve([(3, 0), (2.6, 3), (0, 4.4)], 9) + [np.sin(a)*208, hw-24, np.cos(a)*208], 'M_Metal', nd, lod=0))
    if axle == 'front':
        ring(rounded([(hw-48, r0-6), (hw-54, r0-14), (hw-58, 60), (hw-66, 50), (hw-68, 0)], [0, 5, 8, 4, 0], 4), 'rim_disc', 'M_RimDark', tol=.8)
        for j, (a, r) in enumerate(((2.5, 118), (3.9, 118), (5.3, 118))): out.append(Patch(f'recess_bolt{j}', revolve([(6, 0), (5, 6), (0, 8)], 11) + [np.sin(a)*r, hw-56, np.cos(a)*r], 'M_CarbonMatte', nd, lod=0))
    else:
        ring(rounded([(hw-48, r0-6), (hw-78, r0-12), (hw-112, 118), (hw-124, 58), (hw-124, 0)], [0, 16, 30, 10, 0], 5), 'rim_disc', 'M_Rim', tol=.8); C = crom([(0, hw-88, 44), (0, hw-74, 84), (0, hw-56, 126), (0, hw-42, r0-2)], 9)
        S = sweep(C, superellipse(9, 9, 3, 12), scale=np.column_stack([np.interp(np.linspace(0, 1, 9), [0, .5, 1], [1.7, .85, 1.25]), np.ones(9)]), up=(0, 1, 0))
        for j in range(8): out.append(Patch(f'spoke{j}', S.copy(), 'M_CarbonMatte', nd, lod=0, tol=1.2).xf(rot('y', 45*j)))
    ring(rounded([(hw-96, 60), (hw-72, 56), (hw-64, 50), (hw-64, 40)], [0, 5, 3, 0], 4), 'hub', 'M_CarbonMatte', n=49, lod=1)
    N = revolve(rounded([(hw-72, 43), (hw-42, 41), (hw-36, 36), (hw-36, 24)], [0, 3, 3, 0], 3), 73); k = 1 - .06*(np.arange(73) % 6 < 3)[:, None]; N[..., 0] *= k; N[..., 2] *= k; out.append(Patch('nut_ring', N, 'M_Metal', nd, 'unit', cu=True, tol=.6, lod=1))
    ring([(hw-37, 32), (hw-31, 32), (hw-30, 25)], 'nut_red', 'M_AccentRed', n=33, lod=0); out.append(Patch('nut', revolve([(hw-32, 25), (hw-16, 25), (hw-5, 21), (hw+2, 12), (hw+4, 0)], 33), 'M_Nut_'+side, nd, 'unit', cu=True, tol=.6, lod=1)); return out


def post(patches, spec):
    """RUCKUS on the leading upper front arm: a painted skin 1 mm above it."""
    out = []
    for q in patches:
        if q.name.startswith('susp_front_upper0_'):                            # RUCKUS on the leading upper arm: a painted skin 1 mm above it
            C0 = q.P.mean(1); t = np.linspace(0, 1, len(C0)); rows = []
            for u in np.linspace(.12, .9, 14):
                r = np.stack([np.interp(u, t, q.P[:, j, k]) for j in range(q.P.shape[1]) for k in range(3)]).reshape(-1, 3); mid = r[:, 2].mean(); r = r[r[:, 2] >= mid]; r = r[np.argsort(r[:, 0])]; X = np.linspace(r[0, 0]+9, r[-1, 0]-9, 8); rows.append(np.column_stack([X, np.interp(X, r[:, 0], r[:, 1]), np.interp(X, r[:, 0], r[:, 2]) + 1.2]))
            G = np.stack(rows); out.append(Patch('susp_tag_'+q.name[-1], G, 'M_Livery', q.node, part='susp_tag_'+q.name[-1], lod=0, tol=.6, out=(0, G[..., 1].mean(), 0)))
        out.append(q)
    return out


OVERRIDE = dict(body=body, airbox=airbox, boards=boards, front_wing=front_wing, rear_wing=rear_wing, mirrors=mirrors, fin=cover, halo=halo, cockpit=cockpit, details=details)
EXTRA = [nose_pods]
BASE = dict(chassis=B.chassis, body=B.body, airbox=B.airbox, fin=B.fin, floor=B.floor, boards=B.boards, tail=B.tail, suspension=R.suspension, front_wing=R.front_wing, rear_wing=R.rear_wing, halo=R.halo, mirrors=R.mirrors, details=R.details, cockpit=CK.cockpit)


def all_patches(s, skip=()):
    """Every patch in car position (wheels included). For photo overlays only; Blender uses build.Car."""
    out = []
    for k, f in BASE.items():
        f = OVERRIDE.get(k, f)
        if f and k not in skip: out += f(s)
    for e in EXTRA: out += e(s)
    if 'wheels' in skip: return out
    for ax, x in (('front', 0), ('rear', s['wheelbase'])):
        w = s['wheels'][ax]
        for p in R.wheel(s, ax):
            for sg in (1, -1): out.append(Patch(p.name, np.array(p.P)*[1, sg, 1] + [x, sg*(w['face_y'] + w['tread']/2), w['r'] - 5], p.mat))
    return out
