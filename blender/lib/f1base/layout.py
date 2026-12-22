"""Steering wheel layout, shared by the geometry (cockpit.py) and the face textures (textures.py). mm on the wheel face: p = driver's right, q = up."""
FACE = (300, 200)                                                               # mm covered by wheel_face.webp, centred on the wheel
R, O, Y, G, B, C, P, W, K = '#d92b2b', '#f2662b', '#f5c518', '#23a45a', '#2456c9', '#2f9fe0', '#e667a8', '#e9ecef', '#1b1d20'
BUTTONS = [(-107, 48, 6.4, G, 'N'), (-86, 44, 6.4, O, 'TALK'), (-73, 29, 6., K, 'KO'), (-66, 11, 6., Y, ''), (-64, -9, 6.4, C, 'BBAL-'), (-63, -28, 6.4, W, '-'),
           (86, 53, 6.4, C, 'OK'), (105, 58, 6.4, R, 'PIT'), (75, 38, 6., B, 'CHRG'), (70, 20, 6., W, ''), (71, 1, 6.4, C, 'BBAL+'), (72, -18, 6.4, W, '+')]
# p, q, ring radius, knob radius, wedge colours
ROTARIES = [(-31, -31, 16.5, 7, [G, Y, O, R, P, B, C, W]), (5, -28, 15.5, 7, [K, K, G, C, B, W, R, K]), (41, -26, 11.5, 6, [K, W, K, R, K, W, K, K]),
            (-11, -57, 15.5, 7, [Y, O, R, W, B, G, Y, K]), (25, -56, 16, 7, [P, P, P, B, B, P, P, P])]
LABELS = [(-83, 66, 'ENERGY', 4.6), (-61, 74, 'L-MOD', 4.2), (59, 74, 'R-MOD', 4.2), (76, 70, 'SLM', 5), (90, 66, 'MARK', 4.4), (-118, 41, 'ENT', 5), (120, 52, 'MID', 5), (-92, 20, 'REV', 4.2), (-66, -18.5, 'AXLE', 5), (73, -8.5, 'TORQUE', 5),
          (-31, -51, 'CHARGE', 3.6), (5, -48, 'SOC', 3.6), (41, -41, 'BOOST', 3.6), (-33, -66, 'TYRE', 3.8), (47, -66, 'DIFF', 3.8)]
DISPLAY = (-1, 29, 102, 70)                                                      # centre p, q, width, height
SHIFT = (-1, 72.5, 104, 6.5)
OUTLINE = [(0, 81), (56, 81), (98, 73), (124, 56), (116, 30), (86, 22), (84, -26), (70, -48), (44, -78), (0, -80)]   # right half, top centre to bottom centre
GLOVE_LABELS = ['sparco', 'alpinestars', 'PUMA', 'OMP', 'adidas', 'Sabelt', 'VEGAS 26']      # rows of tex/gloves.webp, top to bottom; spec cockpit.glove_label picks one
