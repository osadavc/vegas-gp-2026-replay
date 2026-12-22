"""Steering wheel of the MCL40, for f1base.cockpit (geometry) and f1base.textures.wheel (faces). mm on the wheel face: p = driver's right, q = up.
Controls beside the display: rays through the T-camera frame at 304.1 s onto the wheel plane. The rest is by eye (cockpit_top, cockpit_overhead_81)."""
R, O, Y, G, B, V, M, W, K = '#c22a2c', '#e8692a', '#e6c51c', '#2c8f4c', '#2f56c2', '#7a46c8', '#c94f9a', '#cfd3d6', '#1b1d20'
LAYOUT = dict(
    FACE=(300, 300),                                                                                 # taller than the face: the strip above it holds the top of the wheel (see TOP)
    BUTTONS=[(-122, 46, 5.6, '#b9d23c', 'M'), (-104, 56, 4.8, W, ''), (-89, 37, 4.8, R, ''), (-69, 27, 5.2, Y, ''), (-78, 6, 4.8, R, ''), (-78, -14, 4.2, W, ''),
             (106, 60, 4.8, W, ''), (85, 44, 5.0, G, ''), (68, 30, 4.8, R, ''), (80, 10, 4.8, V, ''), (78, -10, 4.8, B, ''), (122, 46, 4.8, M, '')],
    ROTARIES=[(-36, -34, 11.5, 6.5, [K, K, W, K, K, W]), (0, -40, 12.5, 7, [K, O, K, K, O, K]), (36, -34, 11.5, 6.5, [K, K, W, K, K, W])],
    LABELS=[(-104, 65, 'DRINK', 3), (106, 69, 'RADIO', 3), (-36, -51, 'ENTRY', 3), (0, -58, 'STRAT', 3), (36, -51, 'EXIT', 3), (0, 1, 'NORRIS  PIASTRI', .1)],
    DISPLAY=(-2, 37, 92, 48), SHIFT=(-2, 66, 88, 4.4),
    OUTLINE=[(0, 73), (96, 73), (126, 70), (138, 56), (126, 32), (92, 24), (86, -26), (72, -48), (46, -74), (0, -76)])
TOP = dict(p=126, z=(10., -34.), q=(74., 91.), v=(.80, .80+44/300))                                        # flat top: half length, driver side and front side, height, strip of the texture
