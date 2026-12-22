"""Crop cameras: the same viewpoint aimed at the middle of a crop -> cams_crop.json, and the photo crops -> crops/ref_<key>.jpg"""
import json, numpy as np; from PIL import Image
A='/private/tmp/claude-501/s/322996098258/scratchpad/audi/'; C=json.load(open('/Users/osadavc/Documents/Projects/randoms/f1-explore/research/cars/audi/measure/cameras.json')); C.update(json.load(open(A+'cams_night.json')))
K={'n309':('v309','photos/lv_134309.jpg',(1000,950,4200,2450)),'n309w':('v309','photos/lv_134309.jpg',(1800,1850,4200,2400)),'n309h':('v309','photos/lv_134309.jpg',(1800,1000,3500,1800)),
'n312':('v312','photos/lv_134312.jpg',(2300,1130,4900,2380)),'n312w':('v312','photos/lv_134312.jpg',(3700,1380,4800,2300)),'n312c':('v312','photos/lv_134312.jpg',(3100,1380,3950,2060)),
'w1':('lvtop','photos/lv_134302.jpg',(3080,1100,3900,1420)),'w2':('mex','big/134142.jpg',(1380,1640,2600,2230)),'ab':('mex','big/134142.jpg',(1470,480,1950,800)),'m2':('mex','big/134142.jpg',(900,350,2900,1750)),'t1':('lvtop','photos/lv_134302.jpg',(3150,250,4000,1450)),'s1':('lvside','photos/lv_134301.jpg',(1250,2640,2800,3080))}
out={}
for k,(v,f,b) in K.items():
    c=C[v]; R=np.array(c['R']); W,H=c['wh']; d=R.T@np.array([((b[0]+b[2])/2-W/2)/c['f'],((b[1]+b[3])/2-H/2)/c['f'],1]); d/=np.linalg.norm(d); r=R[0]-d*(R[0]@d); r/=np.linalg.norm(r); dn=R[1]-d*(R[1]@d)-r*(R[1]@r); dn/=np.linalg.norm(dn)
    out[k]=dict(wh=[b[2]-b[0],b[3]-b[1]],pos=c['pos'],R=[r.tolist(),dn.tolist(),d.tolist()],f=c['f']); im=Image.open(A+f).convert('RGB').crop(b); im.resize((1900,round(1900*im.height/im.width)),Image.LANCZOS).save(A+f'crops/ref_{k}.jpg',quality=93)
json.dump(out,open(A+'cams_crop.json','w'),indent=1); print(list(out))
