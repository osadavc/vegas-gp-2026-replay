"""Checks and an overview picture of public/data/track.json -> research/track/check/*.png"""
import json; from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
R = Path(__file__).resolve().parents[3]; T = json.loads((R/"public/data/track.json").read_text()); O = R/"research/track/check"; O.mkdir(parents=True, exist_ok=True)
a = lambda k: np.array(T[k], float); X = np.c_[a("x"), -a("z")]; Lf = np.c_[a("leftX"), -a("leftZ")]; F = json.loads((R/"data/geo/frame.json").read_text()); M = json.loads((R/"data/geo/imagery/meta.json").read_text())
def merc(w):
    ca, sa = np.cos(F["rotationRad"]), np.sin(F["rotationRad"]); v = w-[F["tx"], F["ty"]]; e = v[:, 0]*ca+v[:, 1]*sa; n = -v[:, 0]*sa+v[:, 1]*ca
    return np.c_[np.radians(e/F["mPerDegLon"]+F["lon0"])*6378137, np.log(np.tan(np.pi/4+np.radians(n/F["mPerDegLat"]+F["lat0"])/2))*6378137]
def px(w, k): m = M[k]; q = merc(w); return np.c_[(q[:, 0]-m["x0"])/m["res"]-.5, (m["y1"]-q[:, 1])/m["res"]-.5]
dem = np.load(R/"data/geo/imagery/dem.npy"); q = np.clip(px(X, "dem").round().astype(int), 0, None); D = dem[q[:, 1], q[:, 0]]; h = a("y"); s = np.arange(T["count"])*T["step"]
ok = (s > 700) & (s < 5900); b = np.median((D-h)[ok]); r = D-h-b; print("DEM vs feed elevation on public roads: offset %.2f m, std %.2f m, slope %.3f" % (b, r[ok].std(), np.polyfit(h[ok], D[ok], 1)[0]))
print("residual every 400 m", [(int(x), round(float(np.median(r[(s >= x) & (s < x+400)])), 1)) for x in range(0, 6200, 400)])
im = Image.open(R/"data/geo/imagery/naip.jpg"); d = ImageDraw.Draw(im)
ln = lambda w, c, wd=2, close=True: d.line([tuple(v) for v in (lambda z: np.vstack([z, z[:1]]) if close else z)(px(w, "naip"))], fill=c, width=wd)
ln(X+Lf*a("widthLeft")[:, None], (255, 255, 255)); ln(X-Lf*a("widthRight")[:, None], (255, 255, 255)); ln(X+Lf*a("wallLeft")[:, None], (255, 60, 60)); ln(X-Lf*a("wallRight")[:, None], (60, 160, 255))
ln(np.c_[T["pit"]["x"], -np.array(T["pit"]["z"])], (0, 255, 120), 2, False)
for g in T["grid"]: p = px(np.array([[g["x"], -g["z"]]]), "naip")[0]; d.ellipse([*(p-3), *(p+3)], outline=(255, 255, 0))
for g in T["pit"]["boxes"]: p = px(np.array([[g["x"], -g["z"]]]), "naip")[0]; d.rectangle([*(p-3), *(p+3)], fill=(255, 0, 255))
for c in T["corners"]: p = px(np.array([[c["x"], -c["z"]]]), "naip")[0]; d.text(tuple(p+10), "T%d" % c["number"], fill=(255, 255, 0), font_size=26)
def crop(name, s0, rad, size=1000): i = int(s0/T["step"]) % T["count"]; p = px(X[i:i+1], "naip")[0]; im.crop((int(p[0]-rad), int(p[1]-rad), int(p[0]+rad), int(p[1]+rad))).resize((size, size), Image.LANCZOS).save(O/name)
crop("pit.jpg", 150, 620, 1400); [crop(f"t{n}.jpg", s0, 170, 700) for n, s0 in (("1", 320), ("3", 560), ("5", 1580), ("7", 2110), ("9", 2240), ("12", 3245), ("14", 5230), ("17", 6040))]
S = Image.new("RGB", (2800, 1400)); [S.paste(Image.open(O/f"t{n}.jpg"), ((k % 4)*700, (k//4)*700)) for k, n in enumerate(("1", "3", "5", "7", "9", "12", "14", "17"))]; S.save(O/"corners.jpg")
