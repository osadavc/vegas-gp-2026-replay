"""USGS NAIP aerial mosaic (June 2022, public domain) and 3DEP bare-earth DEM (2022 lidar) around the circuit.
Writes data/geo/imagery/naip.jpg + dem.npy and meta.json (EPSG:3857 bounds)."""
import io, json, math, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
O = Path(__file__).resolve().parents[2]/"geo/imagery"; O.mkdir(exist_ok=True)
R = 6378137.0
mx = lambda lon: math.radians(lon)*R
my = lambda lat: math.log(math.tan(math.pi/4+math.radians(lat)/2))*R
x0, x1, y0, y1 = mx(-115.1815), mx(-115.1505), my(36.0995), my(36.1335)
def get(url, q):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url+"?"+urllib.parse.urlencode(q), headers={"User-Agent": "python-urllib"}), timeout=120).read()
        except Exception as e: print("retry", e); time.sleep(3*(k+1))
    raise SystemExit("failed")
def mosaic(url, res, tile, fmt, extra, conv):
    W, H = int((x1-x0)/res), int((y1-y0)/res); out = None
    for ty in range(0, H, tile):
        for tx in range(0, W, tile):
            w, h = min(tile, W-tx), min(tile, H-ty)
            b = (x0+tx*res, y1-(ty+h)*res, x0+(tx+w)*res, y1-ty*res)
            a = conv(get(url, dict(bbox=",".join(map(str, b)), bboxSR=3857, imageSR=3857, size=f"{w},{h}", format=fmt, f="image", **extra)))
            if out is None: out = np.zeros((H, W)+a.shape[2:], a.dtype)
            out[ty:ty+h, tx:tx+w] = a
            print(tx, ty, a.shape, flush=True)
    return out, dict(x0=x0, y1=y1, res=res, w=W, h=H)
im, m1 = mosaic("https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage", .5, 2400, "jpg", dict(interpolation="RSP_BilinearInterpolation"), lambda b: np.array(Image.open(io.BytesIO(b)).convert("RGB")))
Image.fromarray(im).save(O/"naip.jpg", quality=92)
dm, m2 = mosaic("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage", 2.0, 2000, "tiff", dict(pixelType="F32", interpolation="RSP_BilinearInterpolation"), lambda b: np.array(Image.open(io.BytesIO(b))))
np.save(O/"dem.npy", dm.astype("float32")); print("dem range", np.nanmin(dm), np.nanmax(dm))
json.dump(dict(naip=m1, dem=m2, note="EPSG:3857; pixel (c,r) -> x=x0+(c+.5)*res, y=y1-(r+.5)*res. NAIP 2022-06-11, 0.6 m, public domain. DEM metres NAVD88."), open(O/"meta.json", "w"), indent=1)
