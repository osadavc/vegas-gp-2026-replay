"""Motion clips for the crowd, solved with simple kinematics (no Blender needed).

Each clip gives, for every bone and frame, a global rotation (quaternion x y z w) and the posed joint position. A vertex is
  v' = rotate(q, v - restJoint) + joint
which blends cleanly between clips. Frame here: Blender's (facing -Y, left +X, up Z); converted to three.js on export.
"""
import numpy as np
from math import sin, cos, pi, tau, exp

V = lambda *a: np.array(a, float)
def norm(v): return v / (np.linalg.norm(v) + 1e-9)
def rot(axis, a):
    x, y, z = norm(np.asarray(axis, float)); c, s = cos(a), sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
RX = lambda a: rot((1, 0, 0), a)  # + = lean forward (top moves to -Y)
RY = lambda a: rot((0, 1, 0), a)  # + = top moves to the person's left (+X)
RZ = lambda a: rot((0, 0, 1), a)  # + = turn to the person's left
def frame(a, b):
    a = norm(a); b = norm(b - a * a.dot(b)); return np.stack([a, b, np.cross(a, b)], 1)
def quat(m):
    t = np.trace(m)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2
        q = [0] * 4; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s
    return np.array(q) / np.linalg.norm(q)

class Rig:
    def __init__(self, r):
        self.s = r['scale']; j = {k: np.array(v, float) for k, v in r.items() if k not in ('scale', 'top')}; self.j = j
        self.arm = np.linalg.norm(j['elbow'] - j['shoulder']) + np.linalg.norm(j['wrist'] - j['elbow'])
    def side(self, k, x): v = self.j[k].copy(); v[0] *= x; return v

def limb(a0, b0, c0, a, c, pole, straight=.985):
    """Two-bone chain from posed root a to target c. Returns rotations of both bones and the posed joints."""
    l1, l2 = np.linalg.norm(b0 - a0), np.linalg.norm(c0 - b0); d = c - a; L = np.linalg.norm(d); m = (l1 + l2) * straight
    if L > m: c = a + d / L * m; d = c - a; L = m
    lo = abs(l1 - l2) + .03
    if L < lo: c = a + norm(d) * lo; d = c - a; L = lo
    ax = d / L; h = (l1 * l1 - l2 * l2 + L * L) / (2 * L); k = np.sqrt(max(0, l1 * l1 - h * h)); p = norm(pole - ax * ax.dot(pole)); b = a + ax * h + p * k
    ax0 = norm(c0 - a0); p0 = b0 - a0; p0 = norm(p0 - ax0 * ax0.dot(p0)); n0, n = np.cross(ax0, p0), np.cross(ax, p)
    R1 = frame(b - a, n) @ frame(b0 - a0, n0).T; R2 = frame(c - b, n) @ frame(c0 - b0, n0).T
    return R1, R2, b, c

def solve(rig, pose):
    """pose keys: pelvis (dx, dy, height factor), pel (pitch, roll, yaw), spine, chest, neck, head (same), clavL/R (raise),
    hands: (target in shoulder frame, pole, optional (fingers, palm)), feet: ankle positions, prop: (position fn or 'R', matrix)."""
    J, R, j = {}, {}, rig.j
    E = lambda k: (lambda p, r, y: RZ(y) @ RY(r) @ RX(p))(*pose.get(k, (0, 0, 0)))
    px, py, pz = pose['pelvis']
    J['pelvis'] = V(px, py, pz); R['pelvis'] = E('pel')
    child = lambda a, b, ka, kb: J[a] + R[a] @ (rig.j[kb] - rig.j[ka])
    for a, b in (('pelvis', 'spine'), ('spine', 'chest'), ('chest', 'neck'), ('neck', 'head')):
        J[b] = child(a, b, a, b); R[b] = R[a] @ E(b)
    k = rig.arm / .54
    centre = (rig.side('shoulder', 1) + rig.side('shoulder', -1)) / 2; C = J['chest'] + R['chest'] @ (centre - j['chest'])
    for S, x in (('L', 1), ('R', -1)):
        c0 = rig.side('clav', x); J['clav' + S] = J['chest'] + R['chest'] @ (c0 - j['chest']); R['clav' + S] = R['chest'] @ RY(-x * pose.get('clav' + S, 0))
        s0, e0, w0 = rig.side('shoulder', x), rig.side('elbow', x), rig.side('wrist', x)
        a = J['clav' + S] + R['clav' + S] @ (s0 - c0); t, pole, *hand = pose['hand' + S]
        m = V(x, 1, 1); c = C + R['chest'] @ (V(*t) * m * k)
        if pose.get('world' + S): c = V(*t) * m * V(rig.s, rig.s, rig.s) / 1.05
        R1, R2, b, w = limb(s0, e0, w0, a, c, R['chest'] @ (V(*pole) * m))
        J['uarm' + S], R['uarm' + S], J['farm' + S], R['farm' + S], J['hand' + S] = a, R1, b, R2, w
        f0 = norm(rig.side('finger', x) - w0); p0 = np.cross(V(0, -1, 0), f0) * x; p0 = norm(p0 - f0 * f0.dot(p0))
        if p0[0] * x > 0: p0 = -p0
        if hand and hand[0]: fd, pd = hand[0]; R['hand' + S] = R['chest'] @ frame(V(*fd) * m, V(*pd) * m) @ frame(f0, p0).T
        else: R['hand' + S] = R2
        h0, k0, n0, t0 = [rig.side(q, x) for q in ('hip', 'knee', 'ankle', 'toe')]
        a = J['pelvis'] + R['pelvis'] @ (h0 - j['pelvis']); ft = pose['foot' + S]; c = V(ft[0] * x, ft[1], ft[2]) * V(rig.s / 1.05, 1, 1); lift = ft[3] if len(ft) > 3 else 0
        R1, R2, b, n = limb(h0, k0, n0, a, c, V(*pose['pole' + S]) * m if 'pole' + S in pose else V(x * pose.get('knees', .12), -1, .1), .998)
        J['thigh' + S], R['thigh' + S], J['shin' + S], R['shin' + S], J['foot' + S] = a, R1, b, R2, n
        out = pose.get('toes', .12) - .02; R['foot' + S] = RZ(x * out) @ RX(lift)
    if 'propW' in pose: pos, mat = pose['propW']; J['prop'] = V(*pos) * V(rig.s, rig.s, rig.s) / 1.05; R['prop'] = mat; return R, J
    pr = pose.get('prop')
    if pr is None: J['prop'] = J['handR'] + R['handR'] @ (norm(rig.side('finger', -1) - rig.side('wrist', -1)) * .09); R['prop'] = R['handR'] @ frame(norm(rig.side('finger', -1) - rig.side('wrist', -1)), V(0, -1, 0)) @ frame(V(0, 0, 1), V(0, -1, 0)).T
    else:
        pos, m = pr; J['prop'] = (C + R['chest'] @ (V(*pos) * V(1, 1, 1) * k)) if not isinstance(pos, str) else J['handR'] + R['handR'] @ (norm(rig.side('finger', -1) - rig.side('wrist', -1)) * .07)
        R['prop'] = R['chest'] @ m
    return R, J

# ---------------------------------------------------------------- poses
DOWN = (.15, .35, -.4)
def wob(u, seed, *cyc):
    """Smooth looping noise in -1..1 made of whole-number cycles."""
    rng = np.random.default_rng(seed); return sum(rng.uniform(.4, 1) * sin(tau * (c * u + rng.uniform())) for c in cyc) / len(cyc)
def bump(u, c, w):
    d = (u - c + .5) % 1 - .5; return exp(-(d / w) ** 2)

def stand(rig, u, seed, sway=1.0, bend=0.0, wide=.115, bob=0.0, lift=0.0):
    s = rig.s; dx = .022 * sway * wob(u, seed, 1, 2); hip = rig.j['pelvis'][2] - .012 - bend + bob
    foot = (wide, -.12 + .02, rig.j['ankle'][2] + lift, .55 * min(1, lift * 8) if lift else 0)
    footR = (wide * .96, -.12 - .035, *foot[2:])
    return dict(pelvis=(dx, -.12, hip), pel=(.02 + bend * .9, -dx * 1.2, .04 * wob(u, seed + 1, 1)), spine=(.02, dx * .8, .03 * wob(u, seed + 2, 1)), chest=(.0 + .012 * wob(u, seed + 3, 2, 3), dx * .6, .03 * wob(u, seed + 4, 1)),
                neck=(.04, 0, 0), head=(-.02 + .05 * wob(u, seed + 5, 1, 2), .05 * wob(u, seed + 6, 1), .16 * wob(u, seed + 7, 1, 2, 3)), footL=foot, footR=footR,
                handL=((.235, .0, -.50), DOWN), handR=((.24, -.01, -.50), DOWN))
def sit(rig, u, seed, lean=.06):
    s = rig.s; a = rig.j['ankle'][2]
    return dict(pelvis=(.008 * wob(u, seed, 1), .20, .43 + .115 * s), pel=(-.10 + lean * .3, 0, .03 * wob(u, seed + 1, 1)), spine=(.08 + lean * .5, .02 * wob(u, seed + 2, 1), 0), chest=(.10 + lean * .5 + .012 * wob(u, seed + 3, 2, 3), 0, .04 * wob(u, seed + 4, 1)),
                neck=(.02 - lean * .3, 0, 0), head=(-.08 - lean * .4 + .05 * wob(u, seed + 5, 1, 2), .05 * wob(u, seed + 6, 1), .22 * wob(u, seed + 7, 1, 2, 3)), knees=.22,
                footL=(.13, -.20, a), footR=(.125, -.16, a), handL=((.15, -.30, -.42), (.7, .4, -.3), ((-.1, -1, -.25), (0, .2, -1))), handR=((.14, -.29, -.42), (.7, .4, -.3), ((-.1, -1, -.25), (0, .2, -1))))
def up(p, **k): p.update(k); return p

def clips(rig):
    """name -> (seconds, frames, fn(u), how much the whole upper body follows the cars)."""
    PALM_IN = ((0, -.35, 1), (-1, 0, 0))
    def sit_a(u): return sit(rig, u, 1)
    def sit_b(u):  # leaning forward, elbows on knees
        p = sit(rig, u, 11, .75); return up(p, handL=((.02, -.42, -.30), (.9, -.1, -.6)), handR=((.05, -.40, -.31), (.9, -.1, -.6)))
    def sit_c(u):  # arms crossed, relaxed
        p = sit(rig, u, 21, -.05); return up(p, handL=((-.10, -.21, -.21), (.8, .1, -.8), ((-1, -.2, .15), (0, 1, 0))), handR=((-.10, -.25, -.25), (.8, .1, -.8), ((-1, -.1, .1), (0, 1, 0))))
    def sit_phone(u):
        p = sit(rig, u, 31, .25); p['head'] = (.38 + .04 * wob(u, 37, 1, 2), .03, .05 * wob(u, 38, 1)); y = .02 * wob(u, 36, 1, 2)
        return up(p, handL=((.03, -.27 + y, -.25), (.8, .2, -.8), ((-.5, -.8, .4), (-.3, .5, .8))), handR=((.02, -.27 + y, -.25), (.8, .2, -.8), ((-.5, -.8, .4), (-.3, .5, .8))), prop=((-.0, -.33 + y, -.20), RX(-.85)))
    def clap_hands(u, n, z=-.12, y=-.36, amp=.12):
        o = amp * (.5 + .5 * cos(tau * n * u)) ** 1.4; return dict(handL=((.028 + o, y + .01, z + .3 * o), (1, .1, -.8), ((-.25, -.75, .6), (-1, -.1, .15))), handR=((.024 + o * .8, y, z - .01), (1, .1, -.8), ((-.15, -.8, .55), (-1, -.1, .1))))
    def sit_clap(u): return up(sit(rig, u, 41, .1), **clap_hands(u, 5, -.16))
    def stand_a(u): return stand(rig, u, 51, 1.3)
    def stand_b(u):  # arms crossed
        p = stand(rig, u, 61, 1.2); return up(p, handL=((-.10, -.21, -.21), (.8, .1, -.8), ((-1, -.2, .15), (0, 1, 0))), handR=((-.10, -.25, -.25), (.8, .1, -.8), ((-1, -.1, .1), (0, 1, 0))))
    def stand_c(u):  # hands in pockets
        p = stand(rig, u, 71, 1.4); return up(p, handL=((.165, -.03, -.46), (.7, .8, -.2), ((-.1, -.25, -1), (-1, 0, 0))), handR=((.165, -.03, -.46), (.7, .8, -.2), ((-.1, -.25, -1), (-1, 0, 0))))
    def stand_drink(u):
        p = stand(rig, u, 81, 1.2); sip = bump(u, .55, .06); z = -.20 + .28 * sip; y = -.30 + .10 * sip; x = .10 - .10 * sip
        p['head'] = (p['head'][0] - .18 * sip, 0, p['head'][2] * (1 - sip)); return up(p, handL=((.165, -.03, -.46), (.7, .8, -.2), ((-.1, -.25, -1), (-1, 0, 0))), handR=((x, y, z), (.8, .2, -.9), ((-.5, -.8, .1), (-.8, .5, 0))), prop=((-x + .045, y - .065, z + .02), RX(-.7 * sip)))
    def clap(u):
        b = .010 * abs(sin(tau * 3 * u)); return up(stand(rig, u, 91, 1.0, .01, bob=b), **clap_hands(u, 6))
    def clap_high(u):
        p = stand(rig, u, 101, 1.0, .015, bob=.014 * abs(sin(tau * 2 * u))); o = .15 * (.5 + .5 * cos(tau * 4 * u)) ** 1.3
        p['head'] = (-.12, 0, .1 * wob(u, 107, 1)); return up(p, clavL=.35, clavR=.35, handL=((.03 + o, -.16, .44 - .2 * o), (1, -.3, -.2), PALM_IN), handR=((.03 + o, -.17, .43 - .2 * o), (1, -.3, -.2), PALM_IN))
    def cheer(u):  # both arms up, pumping
        k = .5 + .5 * sin(tau * 3 * u); p = stand(rig, u, 111, 1.4, .02 * (1 - k), bob=.012 * k); p['head'] = (-.16, .04 * wob(u, 116, 1), .12 * wob(u, 117, 1, 2)); w = .05 * wob(u, 118, 2, 3)
        return up(p, clavL=.40, clavR=.42, handL=((.27 + w, -.10, .33 + .13 * k), (1, .1, -.3), ((.1, -.1, 1), (-.4, -1, 0))), handR=((.25 - w, -.12, .35 + .12 * k), (1, .1, -.3), ((.1, -.1, 1), (-.4, -1, 0))))
    def pump(u):  # one fist
        k = (.5 + .5 * sin(tau * 3 * u)) ** .8; p = stand(rig, u, 121, 1.3, .02 * (1 - k)); p['chest'] = (0, 0, .16 * k); p['head'] = (-.1, 0, -.12 * k + .1 * wob(u, 127, 1))
        return up(p, clavR=.42 * k, handR=((.20, -.20 - .03 * k, .12 + .34 * k), (.9, .1, -.5), ((0, -.2, 1), (-1, 0, 0))), handL=((.20, -.22, -.30), (.8, .3, -.6), ((-.3, -1, .4), (-1, 0, 0))))
    def jump(u):
        h = (u * 2) % 1; air = max(0, sin(pi * (h - .32) / .50)) if .32 < h < .82 else 0; crouch = bump(h, .16, .12) + .8 * bump(h, .90, .08)
        p = stand(rig, u, 131, .5, .10 * crouch, bob=.19 * air, lift=.17 * air); k = max(air, .35)
        p['head'] = (-.14, 0, .1 * wob(u, 137, 1)); return up(p, clavL=.4 * k, clavR=.4 * k, handL=((.24, -.13, .20 + .28 * k), (1, .1, -.3), ((.1, -.1, 1), (-.4, -1, 0))), handR=((.25, -.12, .18 + .30 * k), (1, .1, -.3), ((.1, -.1, 1), (-.4, -1, 0))))
    def film(u):  # phone held level in both hands
        p = stand(rig, u, 141, .8); y = .01 * wob(u, 146, 2, 3); p['head'] = (.03, 0, 0); p['chest'] = (0, 0, .06 * wob(u, 148, 1))
        G = ((-.35, -.35, .9), (-.7, -.2, -.3)); return up(p, clavL=.12, clavR=.12, handL=((.075, -.31, .16 + y), (.9, .1, -1), G), handR=((.075, -.31, .16 + y), (.9, .1, -1), G), prop=((0, -.375, .225 + y), RY(pi / 2)))
    def film_high(u):
        p = stand(rig, u, 151, .8); y = .012 * wob(u, 156, 2, 3); p['head'] = (-.22, 0, .02); p['chest'] = (0, 0, .06 * wob(u, 158, 1))
        return up(p, clavR=.42, handR=((.09, -.22, .36 + y), (1, .1, -.5), ((-.1, -.25, 1), (-1, -.4, 0))), handL=((.235, .0, -.50), DOWN), prop=((-.055, -.285, .50 + y), RX(.12)))
    def flag(u):  # big slow figure of eight overhead
        a = sin(tau * u); b = sin(tau * 2 * u); p = stand(rig, u, 161, 1.6); p['chest'] = (0, .08 * a, -.10 * a); p['head'] = (-.12, 0, .10 * a)
        return up(p, clavR=.40, handR=((.17 - .17 * a, -.22 + .04 * b, .36 + .05 * b), (1, .1, -.4), ((-.6 * a, -.2, 1), (-1, -.2, 0))), handL=((.17, -.26, -.05 + .06 * b), (.9, .2, -.7), ((-.3, -.6, 1), (-1, 0, 0))), prop=('R', RY(.85 * a) @ RX(.30 + .12 * b)))
    def wave(u):
        a = sin(tau * 3 * u); p = stand(rig, u, 171, 1.4); p['chest'] = (0, .05 * a, 0); p['head'] = (-.10, .05 * a, .05)
        return up(p, clavR=.38, handR=((.24 + .14 * a, -.14, .40 - .05 * a * a), (1, .1, -.4), ((.55 * a, -.1, 1), (-.1, -1, 0))), handL=((.235, .0, -.50), DOWN))
    def point(u):
        k = .5 + .5 * sin(tau * u); p = stand(rig, u, 181, 1.2); p['chest'] = (.04, 0, .20); p['head'] = (0, 0, -.14 + .05 * wob(u, 187, 1))
        return up(p, clavR=.2, handR=((.14, -.52, .03 + .04 * k), (.6, .2, -1), ((0, -1, .05), (0, .1, -1))), handL=((.235, .0, -.50), DOWN))
    def hands_head(u):  # disbelief: hands on the head
        p = stand(rig, u, 191, 1.4); p['head'] = (.02 + .05 * wob(u, 196, 1), 0, .15 * wob(u, 197, 1))
        return up(p, clavL=.30, clavR=.30, handL=((.085, .02, .28), (1, -.15, .1), ((-.8, .2, .5), (-.6, -.1, -1))), handR=((.085, .02, .28), (1, -.15, .1), ((-.8, .2, .5), (-.6, -.1, -1))))
    def photo(u):  # photographer behind a long lens
        p = stand(rig, u, 201, .7, .05, .17); p['head'] = (.05, 0, .0); p['chest'] = (.05, 0, .10 * wob(u, 208, 1))
        return up(p, handL=((-.05, -.36, .10), (.5, 0, -1), ((-.4, -1, .3), (-.1, .1, 1))), handR=((.075, -.20, .17), (.9, .1, -1), ((-.5, -1, .2), (-1, 0, 0))), prop=((.0, -.215, .235), RX(.02)))
    def behind(u):  # hands behind the back: marshals, security
        p = stand(rig, u, 211, .8, 0, .15); return up(p, handL=((.03, .17, -.42), (1, .3, 0), ((-1, .1, -.3), (0, 1, 0))), handR=((.03, .20, -.44), (1, .3, 0), ((-1, .1, -.3), (0, 1, 0))))
    def lean_rail(u):  # leaning on a balcony rail 1.08 m high, looking down at the pit lane
        p = stand(rig, u, 221, .8, .015); sway = .02 * wob(u, 226, 1, 2); p['pelvis'] = (p['pelvis'][0], -.04, p['pelvis'][2] - .01); p['pel'] = (.20, 0, 0); p['spine'] = (.15 + sway, 0, 0); p['chest'] = (.13 + sway, 0, .05 * wob(u, 228, 1))
        p['neck'] = (-.02, 0, 0); p['head'] = (-.16 + .05 * wob(u, 225, 1, 2), .03 * wob(u, 224, 1), .22 * wob(u, 227, 1, 2, 3)); G = ((-.45, -1, -.35), (0, .3, -1))
        return up(p, worldL=1, worldR=1, handL=((.17, -.47, 1.13), (1, .5, -.5), G), handR=((.13, -.49, 1.13), (1, .5, -.5), G))
    S = [('sitA', 9, 40, sit_a, 0), ('sitB', 10, 40, sit_b, 0), ('sitC', 9, 36, sit_c, 0), ('sitPhone', 8, 32, sit_phone, 0), ('sitClap', 2.0, 40, sit_clap, 0),
         ('standA', 9, 40, stand_a, 0), ('standB', 10, 40, stand_b, 0), ('standC', 11, 44, stand_c, 0), ('standDrink', 12, 60, stand_drink, 0),
         ('clap', 2.1, 48, clap, 0), ('clapHigh', 1.9, 40, clap_high, 0), ('cheer', 2.0, 40, cheer, 0), ('pump', 1.8, 36, pump, 0), ('jump', 1.36, 40, jump, 0),
         ('film', 6, 30, film, 1), ('filmHigh', 6, 30, film_high, 1), ('flag', 2.6, 44, flag, 0), ('wave', 2.0, 40, wave, 0), ('point', 4, 24, point, 1), ('handsHead', 5, 24, hands_head, 0),
         ('photo', 7, 30, photo, 1), ('behind', 10, 36, behind, 0), ('leanRail', 11, 40, lean_rail, 0)]
    return S

def bake(rig, bones, make=None):
    """Rows x (bones * 2) x 4 floats: rotation then joint. One extra row per clip repeats the first frame so loops interpolate."""
    rows, table = [], []
    for name, sec, n, fn, track in (make or clips)(rig):
        start = len(rows); prev = None; first = None
        for i in range(n):
            R, J = solve(rig, fn(i / n)); row = []
            for b_i, b in enumerate(bones):
                q = quat(R[b])
                if prev is not None and q.dot(prev[b_i]) < 0: q = -q
                row.append((q, J[b]))
            prev = [r[0] for r in row]; rows.append(row); first = first or row
        rows.append([(q if q.dot(prev[k]) >= 0 else -q, p) for k, (q, p) in enumerate(first)])
        table.append(dict(name=name, seconds=sec, start=start, frames=n, track=track))
    return rows, table
