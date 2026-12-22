"""Shared sizes of the pit building (metres, local frame). m = measured (FIA CAD), s = scaled from TV frames and the 2024 aerial, e = estimated."""
import numpy as np
U0, U1 = -11.3, 291.2            # m  building ends
VF, VD, VG, VR = 21.1, 23.4, 24.4, 54.8   # m fascia; s garage doors; s glass; m rear wall
A2, L2, T2 = 4.0, 5.25, 5.7      # s  level 2 fascia: underside, low parapet, raised parapet
A3, L3, T3 = 8.65, 10.7, 11.15   # s  level 3
AR, TR_ = 14.05, 16.6            # s  roof fascia
F2, F3, DECK = 5.65, 11.1, 16.15 # s  floors
BAY = 25.6; N0 = 1.6             # s  repeat of the parapet bumps and pillars, centre of the first narrow bump
LAMP = 3.2                       # s  spacing of the lamp groups under level 2
VS0, VS1 = 14.95, 23.4           # m  concrete strip in front of the garages
FU0, FU1, FV0, FV1 = -24., 304., 14.5, 24.5   # area covered by the floor light map
_V = [14.5, 14.95, 15.4, 16.5, 17.5, 18.5, 19.5, 20.5, 21.5, 22.6, 23.4, 24.5]; _F = [.38, .42, .47, .62, .71, .65, .38, .32, .22, .20, .20, .20]
def floor_light(u, v):
    """Light leaving the concrete (scene-linear), measured across v in three TV frames; lamp rhythm along u is estimated."""
    f = np.interp(v, _V, _F); k = np.exp(-((v - 19.) / 1.9) ** 2); f = f * (1 + k * .07 * np.cos((u - N0) * 2 * np.pi / LAMP) + .05 * np.sin(u * .37) + .04 * np.sin(u * 1.13 + v))
    e = np.clip((u - (U0 - 3)) / 9, 0, 1) * np.clip((U1 + 4 - u) / 10, 0, 1); return f * (.35 + .65 * e)
