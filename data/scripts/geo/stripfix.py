"""Pole-lap strip distance -> true lap distance, for everything read from the onboard strip between s 4560 and 6066.
The strip's distance is integrated speed, pinned at the sector lines; after the south Strip it falls behind. Each knot: (strip s, metres to add). Evidence in research/track/track.md."""
KNOTS = [(4560, 0.), (4848, 13.5), (4940, 13.5), (5190, 14.5), (5236, 14.), (5484, 10.), (5702, 9.), (5717, 10.), (6025, 8.), (6066, 0.)]
def fx(s):
    import numpy as np
    k = np.array(KNOTS); return np.asarray(s, float)+np.interp(s, k[:, 0], k[:, 1])
def fr(s, nd=1): return round(float(fx(s)), nd)
