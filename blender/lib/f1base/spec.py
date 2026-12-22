"""Default (neutral) 2026 car in the design frame, mm: x rearward from the front axle, y left, z up from the ground.
A team overrides any value: `spec = merge(DEFAULT, team_dict)`. Lists replace, dicts merge. Values follow research/cars/regs/regs2026.json."""
import copy, json


WHOLE = ('tracks', 'on_chassis')                                                 # ordered sets of lines on one surface: a car gives all of them or none


def merge(a, b):
    """Deep merge. Lists and scalars in b replace those in a, and so do body.tracks and body.on_chassis as a whole (their order is the order on the
    surface; to change one line write {**DEFAULT['body']['tracks'], 'pod_side': [...]}). {'value': v, 'tag': ...} entries are unwrapped."""
    a = copy.deepcopy(a)
    for k, v in (b or {}).items():
        if isinstance(v, dict) and 'value' in v and 'tag' in v: v = v['value']
        a[k] = merge({} if k in WHOLE else a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else merge({}, v) if k in WHOLE and isinstance(v, dict) else copy.deepcopy(v)
    return a


def check_lines(spec):
    """Stop with a clear message when the character lines cannot make a clean surface."""
    b = spec['body']; T = [k for k, v in b['tracks'].items() if v is not None]
    if len(T) < 4: raise SystemExit(f"body.tracks has only {T}. It replaces the neutral set as a whole: give every line, or start from {{**spec.DEFAULT['body']['tracks'], ...}}")
    if T[-1] != 'ridge': raise SystemExit(f"body.tracks: the last line must be 'ridge' (the centreline), but it is '{T[-1]}'. Lines run from the floor up to the spine: {T}")
    lost = [k for k in b.get('on_chassis') or {} if k not in T]
    if lost: raise SystemExit(f'body.on_chassis names lines that body.tracks does not have: {lost}')


def load(path):
    return merge(DEFAULT, json.load(open(path)))


DEFAULT = {
 'team': 'demo', 'name': 'Neutral 2026 car',
 'wheelbase': 3400, 'xc': 1780,              # xc: rear of the cockpit (FIA XC=0). Halo pin = xc-975, roll hoop top = xc+55
 'ride': [32, 52],                           # reference plane above ground at the front and rear axle

 # ---------------------------------------------------------------- nose + survival cell (one hull, tip to xc+90)
 'chassis': {
  'tip': {'x': -1238, 'round': 150, 'p': 2.3},   # tip position, length over which it rounds off, bluntness (2 = ellipse, 3 = blunt)
  # x, z of the centreline top; in the cockpit zone this is the height of the cockpit sides
  'top': [[-1238, 268], [-1100, 312], [-900, 382], [-600, 470], [-300, 546], [0, 604], [300, 643], [600, 668], [830, 682], [1000, 690],
          [1180, 698], [1360, 706], [1500, 718], [1600, 734], [1700, 754], [1800, 772], [1900, 782]],
  'bottom': [[-1238, 158], [-1100, 162], [-900, 178], [-600, 212], [-300, 244], [0, 262], [300, 262], [600, 246], [880, 225], [1200, 150], [1900, 120]],
  # widest half-width, half-width of the flat top, half-width of the flat bottom
  'half_width': [[-1238, 112], [-1100, 122], [-900, 130], [-600, 138], [-300, 147], [0, 160], [300, 186], [600, 218], [830, 246], [1050, 282],
                 [1300, 318], [1500, 342], [1780, 352], [1900, 350]],
  'top_width': [[-1238, 60], [-900, 84], [-600, 96], [0, 122], [300, 146], [600, 176], [830, 204], [1050, 238], [1300, 262], [1500, 272], [1900, 280]],
  'bottom_width': [[-1238, 55], [-900, 70], [-600, 74], [-300, 72], [0, 74], [300, 84], [600, 104], [880, 140], [1200, 240], [1900, 300]],
  'waist': [[-1238, .5], [-600, .62], [0, .74], [600, .78], [1000, .75], [1500, .7], [1900, .7]],  # height of the widest line, 0 bottom .. 1 top
  'r_top': [[-1238, 60], [-600, 50], [0, 48], [900, 48], [1300, 62], [1900, 62]],
  'r_waist': [[-1238, 60], [0, 90], [900, 110], [1900, 160]],
  'r_bottom': [[-1238, 50], [-600, 40], [0, 40], [900, 50], [1900, 60]],
  'crown': [[-1238, 14], [-600, 12], [0, 10], [600, 8], [1000, 5], [1900, 4]],
  'x_end': 1880,
  'opening': {'x0': 955, 'round': 330, 'half_width': [[955, 176], [1300, 186], [1500, 176], [1780, 168]], 'x1': 1722, 'p': 2.4,
              'lip': 11, 'liner': 150},
 },

 # ---------------------------------------------------------------- sidepods + engine cover (one hull): character lines
 # Order goes from the floor up to the centreline. Tracks listed in 'on_chassis' follow the survival cell skin ahead of xc.
 'body': {
  'tracks': {
   'base':      [[1075, 288, 100], [1180, 318, 88], [1300, 388, 86], [1500, 505, 86], [1700, 572, 87], [2000, 566, 90], [2300, 512, 93], [2600, 446, 97], [2900, 382, 104], [3150, 334, 114], [3345, 300, 126]],
   'foot':      [[1085, 296, 210], [1190, 330, 140], [1300, 392, 128], [1500, 490, 122], [1700, 545, 122], [2000, 528, 122], [2300, 466, 124], [2600, 396, 128], [2900, 330, 136], [3150, 284, 148], [3345, 256, 162]],
   'under':     [[1100, 318, 332], [1200, 398, 292], [1320, 480, 258], [1500, 546, 232], [1700, 562, 214], [2000, 524, 198], [2300, 446, 188], [2600, 362, 184], [2900, 288, 188], [3150, 242, 198], [3345, 214, 212]],
   'pod_low':   [[1165, 520, 372], [1250, 612, 356], [1350, 664, 344], [1500, 688, 330], [1700, 680, 312], [2000, 614, 288], [2300, 518, 266], [2600, 408, 250], [2900, 306, 244], [3150, 240, 248], [3345, 204, 256]],
   'pod_side':  [[1235, 652, 452], [1300, 690, 458], [1400, 706, 456], [1500, 708, 448], [1700, 692, 424], [2000, 616, 390], [2300, 512, 358], [2600, 398, 334], [2900, 292, 318], [3150, 226, 312], [3345, 190, 308]],
   'pod_edge':  [[1175, 610, 560], [1260, 664, 556], [1400, 684, 544], [1600, 672, 516], [1800, 634, 486], [2000, 578, 458], [2300, 470, 424], [2600, 360, 398], [2900, 264, 380], [3150, 206, 368], [3345, 174, 358]],
   'pod_top':   [[1045, 476, 602], [1200, 528, 610], [1400, 546, 602], [1600, 534, 582], [1800, 498, 556], [2000, 450, 528], [2300, 364, 490], [2600, 284, 460], [2900, 214, 436], [3150, 172, 418], [3345, 150, 404]],
   'pod_in':    [[965, 330, 634], [1100, 372, 646], [1300, 402, 650], [1500, 408, 640], [1800, 392, 608], [2000, 360, 578], [2300, 288, 538], [2600, 224, 504], [2900, 172, 476], [3150, 144, 454], [3345, 128, 438]],
   'valley':    [[1880, 336, 664], [2000, 312, 640], [2300, 240, 592], [2600, 182, 552], [2900, 142, 520], [3150, 122, 494], [3345, 112, 474]],
   'haunch':    [[1880, 322, 744], [2000, 292, 722], [2150, 244, 706], [2300, 200, 686], [2600, 142, 628], [2900, 110, 580], [3150, 98, 544], [3345, 94, 516]],
   'shoulder':  [[1880, 268, 796], [2000, 222, 794], [2150, 168, 800], [2300, 130, 786], [2600, 88, 706], [2900, 72, 636], [3150, 70, 588], [3345, 74, 548]],
   'ridge_side':[[1880, 120, 802], [2000, 104, 830], [2150, 80, 890], [2300, 58, 884], [2600, 34, 786], [2900, 26, 694], [3150, 30, 628], [3345, 44, 570]],
   'ridge':     [[1880, 0, 794], [2000, 0, 850], [2150, 0, 934], [2300, 0, 932], [2450, 0, 890], [2600, 0, 832], [2900, 0, 726], [3150, 0, 650], [3345, 0, 580]],
  },
  'on_chassis': {'valley': .56, 'haunch': .75, 'shoulder': .93},  # share of the chassis side height (0 bottom .. 1 top)
  'inlet': {'lip': 11, 'depth': 420, 'from': 'under', 'to': 'pod_in'},   # mouth between these tracks
  'tail_lip': 5,
 },
 'airbox': {
  # x, top z, bottom z, half-width at the top third, half-width at the bottom third
  'stations': [[1802, 1006, 834, 104, 74], [1860, 1010, 834, 112, 82], [1960, 1011, 840, 114, 88], [2100, 1006, 846, 108, 92], [2250, 988, 850, 94, 90], [2400, 950, 838, 76, 80], [2550, 892, 800, 58, 66], [2700, 822, 748, 42, 52], [2820, 752, 690, 28, 36]],
  'rake': -14, 'lip': 9, 'depth': 260, 'splitter': False, 'legs': [[[1868, 58, 850], [1846, 118, 772]], [[1990, 64, 860], [2010, 128, 800]]], 'leg_size': [62, 22],
 },
 'fin': {'top': [[2100, 1000], [2300, 1003], [2420, 1001], [2700, 950], [2925, 905], [3252, 869]], 'bottom': [[2100, 900], [2300, 880], [2600, 780], [2900, 690], [3335, 560]], 'thick': 11},

 # ---------------------------------------------------------------- floor
 'floor': {
  'edge': [[1080, 300], [1110, 560], [1150, 700], [1220, 742], [1500, 736], [2300, 716], [3040, 694]],     # x, half-width up to the rear tyre
  'top': [[1080, 84], [1400, 82], [2300, 88], [2900, 98], [3065, 104], [3400, 176], [3700, 300]], 'edge_z': [[1080, 74], [1400, 66], [2300, 70], [3065, 80]],
  'edge_curl': 16, 'rear_half_width': 352, 'x_cut': 3065, 'x_end': 3700, 'exit_z': 292, 'kick': 2800,
  'bib': {'x0': 440, 'x1': 1250, 'half_width': [[440, 60], [520, 96], [1075, 270], [1250, 292]]},
  'fences': [150, 262], 'strake_h': 1.0,
  'corner_slots': 4,
 },
 'boards': {                                  # upright boards ahead of the sidepods (2026)
  'plan': [[668, 868], [860, 858], [1100, 806], [1300, 748]], 'slats': [[[668, 122], [1300, 116], [1300, 178], [668, 232]], [[690, 250], [1240, 196], [1200, 262], [690, 330]], [[712, 346], [1130, 284], [1080, 330], [712, 372]]],
  'thick': 9, 'lean': 8, 'foot': {'x': [660, 1330], 'width': 120, 'z': 88}, 'posts': [720, 940, 1160], 'brace': [[742, 852, 352], [742, 232, 300]], 'vanes': 5,
 },

 # ---------------------------------------------------------------- front wing. element stations: y, x_le, z_le, chord, angle, thickness, camber
 'front_wing': {
  'elements': [
   [[0, -1226, 112, 232, 1, .085, .05], [110, -1216, 111, 232, 2, .085, .05], [300, -1142, 116, 236, 5, .085, .07], [480, -1072, 122, 232, 6, .085, .07], [677, -1002, 132, 220, 4, .085, .06]],
   [[112, -1004, 134, 128, 10, .08, .06], [300, -922, 154, 166, 17, .075, .08], [480, -856, 164, 176, 18, .075, .08], [677, -800, 164, 168, 13, .075, .07]],
   [[118, -888, 170, 92, 18, .08, .06], [220, -826, 190, 128, 24, .07, .08], [340, -762, 212, 172, 27, .065, .09], [480, -704, 226, 200, 26, .065, .09], [600, -662, 224, 190, 23, .065, .09], [677, -644, 212, 178, 18, .065, .08]]],
  'moving': [1, 2], 'hinge': [[112, -990, 137], [677, -786, 167]], 'open_deg': -24,
  'gurney': 0, 'hangers': [235, 455], 'pylon': {'y': 74, 'x': [-1168, -985], 'thick': 24, 'top_y': 70},
  'endplate': {'side': [[-1012, 98, 176], [-960, 88, 236], [-860, 88, 292], [-740, 88, 342], [-640, 90, 372], [-560, 92, 380], [-490, 96, 372], [-455, 100, 300], [-438, 112, 214]],
               'y': [[-1012, 676], [-800, 678], [-600, 684], [-438, 690]], 'flare': 10, 'thick': 11},
  'footplate': {'plan': [[-1012, 700], [-960, 806], [-880, 892], [-700, 898], [-520, 898], [-378, 894]], 'z': [[-1012, 104], [-800, 96], [-600, 98], [-460, 112], [-378, 142]], 'arch': 20, 'lip': 26, 'thick': 9},
  'diveplane': {'x': [-905, -690], 'z': [240, 292], 'y1': 868, 'twist': 10}, 'strakes': [[505, -930, -520, 84]],
 },

 # ---------------------------------------------------------------- rear wing (x given from the rear axle)
 'rear_wing': {
  'elements': [
   [[-577, 182, 846, 226, 1, .10, .05], [-420, 176, 826, 246, 4, .10, .07], [-200, 172, 806, 262, 7, .10, .085], [0, 170, 800, 266, 8, .10, .09], [200, 172, 806, 262, 7, .10, .085], [420, 176, 826, 246, 4, .10, .07], [577, 182, 846, 226, 1, .10, .05]],
   [[-577, 400, 862, 122, 11, .09, .06], [-420, 412, 856, 124, 16, .09, .08], [0, 424, 847, 128, 20, .09, .09], [420, 412, 856, 124, 16, .09, .08], [577, 400, 862, 122, 11, .09, .06]],
   [[-577, 508, 894, 104, 18, .08, .05], [-420, 520, 897, 104, 19, .08, .06], [0, 534, 899, 102, 19, .08, .06], [420, 520, 897, 104, 19, .08, .06], [577, 508, 894, 104, 18, .08, .05]]],
  'flap_y': 530, 'hinge': [590, 905], 'open_deg': -24, 'gurney': 8,
  'endplate': {'rows': [[936, 556, 262, 744], [930, 556, 214, 748], [905, 556, 178, 749], [860, 556, 164, 748], [755, 556, 163, 744], [690, 526, 188, 736], [610, 466, 228, 712], [530, 410, 270, 684], [450, 372, 312, 658], [370, 360, 350, 636], [312, 360, 372, 626]], 'thick': 11, 'flare': 14},
  'pylons': {'y': 62, 'foot': [70, 250, 470], 'top': [235, 395, 812], 'thick': 15, 'lean': 0}, 'actuator': {'x': [235, 420], 'z': 905, 'r': [26, 34], 'strut': True}, 'brace': [430, 380, 90, 22],
 },
 'tail': {'exhaust': {'r': 57, 'z': 512, 'x0': -150, 'x1': 395}, 'crash_z': [278, 426], 'crash_w': 58, 'box': [[-260, 150, 105, 470], [-40, 132, 118, 452], [150, 104, 170, 436], [330, 76, 236, 430], [452, 64, 268, 428], [752, 58, 278, 426]]},

 # ---------------------------------------------------------------- halo (centreline of the tube; fairing section per point)
 'halo': {
  # x from xc. Fixed points: pin at xc-975 (Z_fia 660), rear mounts on Z_fia 695 (C12.4.2); shape scaled from the FIA orthographic drawing. Same part on every car
  'path_dx': [[-1000, 0, 668], [-940, 0, 718], [-868, 0, 776], [-800, 0, 820], [-742, 0, 848]],                       # central strut, base to the band
  'ring_dx': [[-681, 0, 861], [-676, 62, 861], [-655, 124, 859], [-612, 184, 854], [-545, 238, 842], [-460, 274, 825], [-370, 289, 806], [-280, 291, 783], [-198, 291, 761], [-110, 291, 744], [-30, 290, 730], [40, 286, 712], [100, 276, 684]],
  'strut': [[44, 20], [46, 13], [46, 11], [46, 17], [40, 44]],                                                        # half chord, half width along the strut
  'ring': [[0, 69, 30], [124, 65, 30], [184, 56, 30], [238, 45, 30], [274, 37, 30], [291, 34, 30]], 'winglets': False,  # y, half width, half height of the tube with its fairing
 },
 'mirrors': {'x_dx': [-812, -716], 'y': [488, 676], 'z': [688, 748], 'sweep': 34, 'stalk': [[-812, 268, 640], [-800, 380, 668], [-782, 500, 700]], 'rear_stay': [[-725, 560, 694], [-690, 566, 596]]},

 # ---------------------------------------------------------------- suspension. Each arm: outboard point, inboard point(s); x from its axle
 'suspension': {
  'front': {'type': 'push', 'arms': {
     'upper': {'out': [-8, 590, 492], 'in': [[-70, 128, 508], [330, 172, 560]], 'chord': 78, 'thick': 24},
     'lower': {'out': [4, 600, 212], 'in': [[-60, 74, 300], [372, 118, 296]], 'chord': 82, 'thick': 25},
     'rod':   {'out': [0, 578, 236], 'in': [[60, 138, 552]], 'chord': 46, 'thick': 20},
     'track': {'out': [-92, 590, 250], 'in': [[-96, 74, 318]], 'chord': 52, 'thick': 18}}},
  'rear': {'type': 'push', 'arms': {
     'upper': {'out': [10, 512, 498], 'in': [[-330, 112, 470], [140, 92, 470]], 'chord': 84, 'thick': 25},
     'lower': {'out': [0, 520, 216], 'in': [[-360, 210, 250], [110, 100, 250]], 'chord': 92, 'thick': 27},
     'rod':   {'out': [-6, 500, 250], 'in': [[-120, 110, 486]], 'chord': 48, 'thick': 20},
     'track': {'out': [128, 510, 262], 'in': [[150, 98, 288]], 'chord': 52, 'thick': 18}, 'shaft': {'out': [0, 520, 340], 'in': [[-20, 100, 300]], 'chord': 64, 'thick': 40}}},
 },
 # ---------------------------------------------------------------- wheels
 'wheels': {
  'front': {'r': 352.5, 'tread': 280, 'section': 340, 'face_y': 603, 'rim_w': 334, 'disc': 335}, 'rear': {'r': 355, 'tread': 375, 'section': 426, 'face_y': 525, 'rim_w': 420.3, 'disc': 275},
  'camber': [-2.6, -1.4], 'toe': [0, 0],
  'cover': {'r_in': 136, 'r_out': 226, 'dish': 16, 'style': 'ring'}, 'spokes': 10, 'spoke_w': 17, 'nut_color': {'L': [.75, .03, .02], 'R': [.05, .5, .06]},
 },
 'drums': {'front_scoop': True, 'rear_deflector': True},
 # ---------------------------------------------------------------- cockpit (x from xc)
 'cockpit': {
  'eye_dx': [-300, 0, 738], 'wheel_dx': [-652, 0, 622], 'wheel_tilt': 22, 'wheel_width': 284, 'wheel_height': 172, 'helmet_dx': [-222, 0, 730], 'helmet_scale': 1.0, 'head_pitch': 8,
  'headrest': {'x_dx': [-430, -62], 'inner': 148, 'width': 58, 'rise': 34, 'rear_rise': 40}, 'windscreen': 26, 'shoulder_dx': [-214, 176, 612], 'elbow_dx': [-397, 188, 376], 'hands': True, 'glove_label': None, 'layout': None,          # glove_label: a name from layout.GLOVE_LABELS
 },
 'details': {'tcam': {'x_dx': 150, 'z': 1094, 'size': [165, 258, 34], 'post': [1008, 1080], 'lens': [72, 115, 1075], 'pitch': -18, 'fov': 52}, 'pitot': [[430, 0]], 'antennas': [[640, 0, 170], [760, 0, 60]], 'nose_cams': {'x': -372, 'y': 236, 'z': 468, 'size': [150, 62, 40]}, 'cam360': [560, 0], 'rear_antenna': False, 'fia_light': True},
 'finish': {'M_Livery': 'gloss'},             # gloss | satin | matte, or [roughness, metallic, coat, coat_roughness]
 'colors': {'primary': '#c9ced6', 'secondary': '#23262b', 'accent': '#e8472b', 'halo': '#23262b'},
}


# Tables of absolute x behind the cockpit. A car with another wheelbase keeps its own numbers; tables it did not touch are fitted to its rear axle.
REAR = [('fin', 'top'), ('fin', 'bottom'), ('airbox', 'stations'), ('floor', 'edge'), ('floor', 'top'), ('floor', 'edge_z'), ('floor', 'x_cut'), ('floor', 'x_end'), ('floor', 'kick')]


def rebase(spec):
    """Neutral tables, still equal to DEFAULT, moved to this car's wheelbase: unchanged up to xc, squeezed to the rear axle, shifted behind it."""
    w0, w1, xc = DEFAULT['wheelbase'], spec['wheelbase'], DEFAULT['xc']
    if w0 == w1: return spec
    f = lambda x: x if x <= xc else round(xc + (x-xc)*(w1-xc)/(w0-xc), 1) if x <= w0 else x + w1 - w0
    m = lambda v: f(v) if not isinstance(v, (list, tuple)) else [[f(r[0]), *r[1:]] for r in v]; out = copy.deepcopy(spec); done = []
    for a, b in REAR + [('body', k) for k in DEFAULT['body']['tracks']]:
        d, t = (DEFAULT[a], out.get(a)) if a != 'body' else (DEFAULT[a]['tracks'], out[a]['tracks'])
        if t and b in t and t[b] == d[b]: t[b] = m(t[b]); done.append(f'{a}.{b}')
    if done: print(f"[spec] wheelbase {w1}: neutral values fitted to the rear axle for {', '.join(done)}", flush=True)
    return out
