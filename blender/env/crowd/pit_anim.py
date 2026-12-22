"""Poses for pit stops. Same frame and solver as people_anim.py (Blender: facing -Y, left +X, up Z; the person stands around the origin).
Hands that must meet a tool or a wheel are given in the person's own ground frame ('world'), so contact holds wherever the person is placed.
Sizes used by src/engine/crowd/pit: gun socket tip 0.82 m in front, wheel centre 0.42 m in front, jack handle 0.46 m (up) or 0.36 m (down) in front.
"""
from math import sin, cos, pi, tau
import numpy as np
from people_anim import V, RX, RY, RZ, stand, wob, up, DOWN

I = np.eye(3)
FWD = ((-.12, -1, -.05), (-.8, .1, -.5))        # fingers forward, palms turned in and down
RIM = ((-.75, -.65, .05), (-.75, .65, 0))       # hands on both sides of a tyre tread

def kneel(rig, u, seed, lean=.15):
    a = rig.j['ankle'][2]
    return dict(pelvis=(.006 * wob(u, seed, 1), .03, .50), pel=(lean, 0, 0), spine=(lean, 0, .02 * wob(u, seed + 1, 1)), chest=(lean * .9 + .01 * wob(u, seed + 2, 2), 0, 0), neck=(.02, 0, 0), head=(-lean * 1.3, 0, .06 * wob(u, seed + 3, 1, 2)),
                footL=(.17, -.36, a), footR=(.12, .43, .115, .95), poleL=(.25, -1, .5), poleR=(.02, -1, -.7), handL=((.2, -.1, -.4), DOWN), handR=((.2, -.1, -.4), DOWN))

def gait(rig, u, A, lift, bob, lean, duty):
    """Legs of a walk or run at phase u: the foot on the ground moves straight back, the other swings through."""
    a = rig.j['ankle'][2]; out = {}
    for S, ph in (('L', 0.), ('R', .5)):
        q = (u + ph) % 1
        if q < duty: k = q / duty; y = -A + 2 * A * k; z = 0; tip = .5 * max(0, k - .7) / .3
        else: k = (q - duty) / (1 - duty); y = A - 2 * A * (k * k * (3 - 2 * k)); z = lift * sin(pi * k) ** .9; tip = .8 * (1 - k) - .25 * k
        out['foot' + S] = (.085, -.03 + y, a + z + .03 * max(0, tip), tip)
    return dict(pelvis=(0, -.03, rig.j['pelvis'][2] - .035 + bob * cos(2 * tau * (u - duty * .5))), pel=(lean, 0, .10 * cos(tau * u)), spine=(lean * .5, 0, -.10 * cos(tau * u)), chest=(lean * .3, 0, -.14 * cos(tau * u)), neck=(0, 0, 0), head=(-lean * 1.2, 0, .12 * cos(tau * u)), knees=.05, **out)

def clips(rig):
    def walk(u):
        p = gait(rig, u, .34, .10, .018, .05, .60); s = cos(tau * u); return up(p, handL=((.21, -.05 + .20 * s, -.46), DOWN), handR=((.21, -.05 - .20 * s, -.46), DOWN))
    def run(u):
        p = gait(rig, u, .42, .27, .035, .20, .38); s = cos(tau * u); G = ((-.2, -1, .35), (-1, 0, 0)); return up(p, handL=((.20, -.16 + .24 * s, -.22), (.5, 1, -.3), G), handR=((.20, -.16 - .24 * s, -.22), (.5, 1, -.3), G))
    def carry(u):  # walking with a wheel held in front at waist height
        p = gait(rig, u, .28, .09, .014, -.04, .60); z = .80 + .012 * cos(2 * tau * u); p['chest'] = (0, 0, 0); p['spine'] = (0, 0, 0); p['pel'] = (-.04, 0, 0)
        return up(p, worldL=1, worldR=1, handL=((.36, -.40, z), (1, .3, -.6), RIM), handR=((.36, -.40, z), (1, .3, -.6), RIM), propW=((0, -.42, z), I))
    def grab(u):  # bent over a wheel standing on the ground in front, ready to pull or lift it
        a = rig.j['ankle'][2]; w = .008 * wob(u, 301, 1, 2)
        return dict(pelvis=(w, .20, .60), pel=(.55, 0, 0), spine=(.28, 0, 0), chest=(.22, 0, .03 * wob(u, 302, 1)), neck=(-.05, 0, 0), head=(-.62, 0, .10 * wob(u, 303, 1, 2)), knees=.45, footL=(.25, -.02, a), footR=(.23, .16, a, .15),
                    worldL=1, worldR=1, handL=((.355, -.42, .42), (1, .3, -.3), RIM), handR=((.355, -.42, .42), (1, .3, -.3), RIM), propW=((0, -.42, .40), I))
    def gun(u):  # gun on the nut
        p = kneel(rig, u, 311, .20); v = .004 * sin(tau * 5 * u); p['head'] = (-.16, 0, 0)
        return up(p, worldL=1, worldR=1, handL=((.045, -.70, .455 + v), (.8, .2, -1), FWD), handR=((.05, -.49, .47 + v), (.8, .3, -1), ((-.1, -1, .3), (-1, 0, 0))), propW=((0, -.58, .478 + v), I))
    def gun_back(u):  # waiting: gun pulled back, eyes on the car
        p = kneel(rig, u, 321, .10); v = .008 * wob(u, 325, 1, 2); p['head'] = (-.06, 0, .15 * wob(u, 326, 1))
        return up(p, worldL=1, worldR=1, handL=((.045, -.47, .555 + v), (.9, .3, -.9), FWD), handR=((.06, -.27, .57 + v), (.8, .6, -.8), ((-.1, -1, .3), (-1, 0, 0))), propW=((0, -.35, .575 + v), RX(-.10)))
    def gun_done(u):  # hand up: this corner is finished
        p = kneel(rig, u, 331, .06); w = .03 * wob(u, 335, 1, 2); p['head'] = (-.12, 0, 0)
        return up(p, clavL=.4, handL=((.16 + w, -.12, .48), (1, .1, -.3), ((.05, -.1, 1), (-.1, -1, 0))), worldR=1, handR=((.18, -.28, .47), (.8, .6, -.6), ((-.1, -1, .1), (-1, 0, 0))), propW=((-.16, -.36, .475), RX(.12)))
    def jack_up(u):  # holding the jack handle, waiting
        p = stand(rig, u, 341, .6, .02, .16); p['pel'] = (.08, 0, 0); p['spine'] = (.08, 0, 0); w = .008 * wob(u, 345, 1, 2)
        return up(p, worldL=1, worldR=1, handL=((.13, -.46, 1.0 + w), (.8, .4, -.8), FWD), handR=((.13, -.46, 1.0 + w), (.8, .4, -.8), FWD), propW=((0, -.46, 1.0 + w), I))
    def jack_down(u):  # whole weight on the handle
        p = stand(rig, u, 351, .3, .13, .19); p['pelvis'] = (0, .05, p['pelvis'][2]); p['pel'] = (.42, 0, 0); p['spine'] = (.22, 0, 0); p['chest'] = (.16, 0, 0); p['head'] = (-.45, 0, .08 * wob(u, 357, 1))
        return up(p, worldL=1, worldR=1, handL=((.13, -.40, .60), (.9, .5, -.4), FWD), handR=((.13, -.40, .60), (.9, .5, -.4), FWD), propW=((0, -.40, .60), I))
    def wing(u):  # crouched at the front wing with a tool
        a = rig.j['ankle'][2]; w = .02 * wob(u, 361, 2, 3)
        return dict(pelvis=(0, .16, .37), pel=(.30, 0, 0), spine=(.25, 0, 0), chest=(.20, 0, 0), neck=(0, 0, 0), head=(-.35, 0, .05 * wob(u, 363, 1)), knees=.5, footL=(.17, -.10, a, .25), footR=(.15, .06, .11, .7),
                    worldL=1, worldR=1, handL=((.12, -.56, .33 + w), (1, .3, -.3), FWD), handR=((.06, -.60, .35 - w), (1, .3, -.3), FWD))
    def steady(u):  # both hands on the car
        p = stand(rig, u, 371, .5, .03, .17); p['pel'] = (.17, 0, 0); p['spine'] = (.12, 0, 0); p['chest'] = (.10, 0, 0); p['head'] = (-.20, 0, .2 * wob(u, 377, 1))
        return up(p, worldL=1, worldR=1, handL=((.20, -.58, .86), (.8, .5, -.8), FWD), handR=((.20, -.58, .88), (.8, .5, -.8), FWD))
    return [('walk', 1.0, 24, walk, 0), ('run', .7, 24, run, 0), ('carry', 1.0, 24, carry, 0), ('grab', 6, 12, grab, 0), ('gun', .5, 12, gun, 0), ('gunBack', 6, 14, gun_back, 0), ('gunDone', 3, 10, gun_done, 0),
            ('jackUp', 6, 12, jack_up, 0), ('jackDown', 3, 8, jack_down, 0), ('wing', 3, 14, wing, 0), ('steady', 5, 10, steady, 0)]
