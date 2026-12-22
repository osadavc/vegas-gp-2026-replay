"""Poses for people at work around the track: pit wall engineers, marshals with flags, photographers and TV camera operators, crews on folding chairs.
Same frame and solver as people_anim.py; male skeleton, stored after the pit clips. Fixed sizes used by src/engine/crowd/staff:
stool seat .74 above the feet (desk top .93, screens .8 m ahead); folding chair seat .45; TV camera on a tripod: pivot .62 m ahead, 1.45 high; flag pole held in the right hand.
"""
from math import sin, cos, pi, tau
from people_anim import V, RX, RY, RZ, stand, sit, wob, bump, up, DOWN
from pit_anim import kneel, FWD

CROSSED = dict(handL=((-.10, -.21, -.21), (.8, .1, -.8), ((-1, -.2, .15), (0, 1, 0))), handR=((-.10, -.25, -.25), (.8, .1, -.8), ((-1, -.1, .1), (0, 1, 0))))
KEYS = ((-.1, -1, -.12), (0, .15, -1))
PALM = ((0, -.35, 1), (-1, 0, 0))

def stool(rig, u, seed, lean):
    a = rig.j['ankle'][2]
    return dict(pelvis=(.006 * wob(u, seed, 1), .02, .74 + .115 * rig.s), pel=(-.04 + lean * .3, 0, .03 * wob(u, seed + 1, 1)), spine=(.06 + lean * .4, .02 * wob(u, seed + 2, 1), 0), chest=(.06 + lean * .4 + .01 * wob(u, seed + 3, 2, 3), 0, .03 * wob(u, seed + 4, 1)),
                neck=(.02, 0, 0), head=(-.02 - lean * .5, .03 * wob(u, seed + 6, 1), .05 * wob(u, seed + 7, 1, 2)), knees=.20, footL=(.13, -.24, a + .20, .10), footR=(.12, -.20, a + .20, .10), handL=((.15, -.30, -.42), (.7, .4, -.3)), handR=((.14, -.29, -.42), (.7, .4, -.3)))

def clips(rig):
    def stool_work(u):  # typing, eyes go from the desk to the screens
        p = stool(rig, u, 401, .35); d = .5 + .5 * sin(tau * u + .6); k = .010; p['head'] = (.10 * d - .10, 0, .16 * wob(u, 407, 1, 2)); t = lambda q: k * sin(tau * 9 * u + q)
        return up(p, worldL=1, worldR=1, handL=((.13, -.47, .985 + t(0)), (.9, .4, -.6), KEYS), handR=((.12, -.48, .985 + t(2)), (.9, .4, -.6), KEYS))
    def stool_radio(u):  # pressing the talk button at the headset, other hand on the desk
        p = stool(rig, u, 411, .15); p['head'] = (-.06 + .05 * wob(u, 415, 1, 2), -.06, .22 * wob(u, 417, 1)); return up(p, worldL=1, handL=((.15, -.44, .985), (.9, .4, -.6), KEYS), handR=((.128, -.055, .205), (1, .2, -.7), ((-.15, .25, 1), (-1, -.3, 0))))
    def stool_back(u):  # leaning back, arms crossed
        p = stool(rig, u, 421, -.12); return up(p, **CROSSED)
    def talk(u):  # explaining something with one hand
        p = stand(rig, u, 431, 1.2); g = wob(u, 435, 2, 3, 5); h = wob(u, 436, 3, 4); p['head'] = (.02 + .07 * wob(u, 437, 2, 3), .05 * wob(u, 438, 1), .10 * wob(u, 439, 1, 2))
        return up(p, handR=((.15 + .06 * g, -.30 - .05 * h, -.17 + .08 * h), (.9, .3, -.6), ((-.2, -1, .35), (-.5, .2, .85))), handL=((.165, -.03, -.46), (.7, .8, -.2), ((-.1, -.25, -1), (-1, 0, 0))))
    def hips(u):  # hands on the hips
        p = stand(rig, u, 441, 1.1, 0, .14); G = ((-.55, -.75, -.25), (-1, .4, 0)); return up(p, handL=((.12, -.03, -.375), (1, .55, .1), G), handR=((.12, -.03, -.375), (1, .55, .1), G))
    def radio(u):  # standing, one hand at the headset
        p = stand(rig, u, 451, 1.1); p['head'] = (.03 + .05 * wob(u, 455, 1, 2), -.08, .18 * wob(u, 457, 1)); return up(p, clavR=.10, handR=((.128, -.055, .205), (1, .2, -.7), ((-.15, .25, 1), (-1, -.3, 0))), handL=((.10, -.13, -.28), (.8, .3, -.8), ((-1, -.3, -.1), (0, 1, 0))))
    def tripod(u):  # both hands on the pan bars, eye at the viewfinder
        p = stand(rig, u, 461, .4, .035, .17); p['pel'] = (.05, 0, 0); p['spine'] = (.05, 0, 0); p['head'] = (.03, 0, .02 * wob(u, 467, 1)); w = .008 * wob(u, 468, 1, 2); G = ((-.25, -1, -.1), (0, .1, -1))
        return up(p, worldL=1, worldR=1, handL=((.21, -.37, 1.17 + w), (1, .5, -.6), G), handR=((.21, -.37, 1.17 + w), (1, .5, -.6), G))
    def shoulder(u):  # broadcast camera on the right shoulder
        p = stand(rig, u, 471, .7, .02, .16); y = .006 * wob(u, 476, 1, 2, 3); p['head'] = (.01, .10, .0); p['chest'] = (0, 0, .05 * wob(u, 478, 1))
        return up(p, clavR=.12, worldL=1, worldR=1, handL=((-.03, -.43, 1.50 + y), (.9, .1, -1), ((-.6, -.6, .5), (-.2, .3, 1))), handR=((.145, -.32, 1.49 + y), (.7, .1, -1), ((.2, -.8, .5), (-1, 0, 0))), propW=((-.155, -.12, 1.62 + y), RX(0)))
    def low_lens(u):  # photographer on one knee
        p = kneel(rig, u, 481, .06); p['head'] = (.0, 0, 0); y = .005 * wob(u, 486, 1, 2)
        return up(p, handL=((-.05, -.36, .10 + y), (.5, 0, -1), ((-.4, -1, .3), (-.1, .1, 1))), handR=((.075, -.20, .17 + y), (.9, .1, -1), ((-.5, -1, .2), (-1, 0, 0))), prop=((.0, -.215, .235 + y), RX(.02)))
    def check(u):  # looking at the last pictures on the back of the camera
        p = stand(rig, u, 491, 1.0); y = .01 * wob(u, 496, 1, 2); p['head'] = (.46 + .03 * wob(u, 497, 1, 2), 0, .04 * wob(u, 498, 1)); p['neck'] = (.12, 0, 0)
        return up(p, handL=((-.04, -.36, -.13 + y), (.8, .2, -.9), ((-.5, -.8, .1), (0, .1, 1))), handR=((.085, -.24, -.10 + y), (.9, .3, -.9), ((-.4, -1, .1), (-1, 0, 0))), prop=((.0, -.27, -.05 + y), RX(.10)))
    def flag_wave(u):  # fast side to side in front of the body
        a = sin(tau * u); b = cos(tau * u); p = stand(rig, u, 501, .7, .02, .17); p['chest'] = (.06, .03 * a, -.12 * a); p['head'] = (-.02, 0, .10 * a)
        return up(p, clavR=.18, handR=((.02 - .24 * a, -.40 - .04 * b, .05 + .05 * b * a), (1, .2, -.6), ((-.5 * a, -.8, .6), (-1, -.2, 0))), handL=((.165, -.03, -.46), (.7, .8, -.2), ((-.1, -.25, -1), (-1, 0, 0))), prop=('R', RY(1.05 * a) @ RX(.62)))
    def flag_rest(u):  # flag rolled under the arm, pole pointing down
        p = stand(rig, u, 511, .9, 0, .14); return up(p, handR=((.20, -.10, -.42), (.8, .5, -.4), ((-.1, -.35, -1), (-1, 0, 0))), handL=((.165, -.03, -.46), (.7, .8, -.2), ((-.1, -.25, -1), (-1, 0, 0))), prop=('R', RX(2.75)))
    def drive(u):  # in the cab of a truck, hands on the wheel (seat .45)
        p = sit(rig, u, 521, .05); G = ((-.5, -.8, .35), (-.6, .1, -.8)); return up(p, handL=((.17, -.40, -.16), (.8, .3, -.8), G), handR=((.17, -.40, -.16), (.8, .3, -.8), G))
    def lean_wall(u):  # forearms on the pit wall or a barrier 1.15 m high
        p = stand(rig, u, 531, .7, .03); sway = .02 * wob(u, 536, 1, 2); p['pelvis'] = (p['pelvis'][0], .0, p['pelvis'][2] - .02); p['pel'] = (.24, 0, 0); p['spine'] = (.16 + sway, 0, 0); p['chest'] = (.10 + sway, 0, .04 * wob(u, 538, 1)); p['head'] = (-.30 + .04 * wob(u, 535, 1, 2), 0, .25 * wob(u, 537, 1, 2)); G = ((-1, -.25, 0), (0, .1, -1))
        return up(p, worldL=1, worldR=1, handL=((-.02, -.50, 1.20), (1, .3, -.3), G), handR=((-.04, -.53, 1.21), (1, .3, -.3), G))
    return [('stoolWork', 9, 56, stool_work, 0), ('stoolRadio', 8, 24, stool_radio, 0), ('stoolBack', 10, 20, stool_back, 0), ('talk', 7, 44, talk, 0), ('hips', 9, 24, hips, 0), ('radio', 8, 24, radio, 0), ('tripod', 7, 16, tripod, 0), ('shoulder', 5, 20, shoulder, 0),
            ('lowLens', 6, 16, low_lens, 0), ('check', 7, 20, check, 0), ('flagWave', 1.05, 20, flag_wave, 0), ('flagRest', 10, 20, flag_rest, 0), ('drive', 8, 14, drive, 0), ('leanWall', 9, 24, lean_wall, 0)]
