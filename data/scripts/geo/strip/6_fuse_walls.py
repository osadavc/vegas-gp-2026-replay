"""Wall feet picked by eye on the overhead strip (survey.WALLS) -> data/geo/walls_from_video.json (metres from the onboard camera, every 5 m)."""
import json, sys, numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d as gf
R = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(R/"data/scripts/geo")); import survey as V
W = np.array(V.WALLS, float); s = np.arange(765, 6001, 5.); fit = lambda k: np.round(gf(np.interp(s, W[:, 0], W[:, k]), 1.2), 3).tolist()
(R/"data/geo/walls_from_video.json").write_text(json.dumps(dict(s=s.tolist(), left=fit(1), right=fit(2))))
