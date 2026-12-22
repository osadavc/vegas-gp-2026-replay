# appcams.py : cams.json (this folder) -> cameras_app.json, the format of tools/appshot.mjs --cams (design mm, rows right/down/forward, focal length in photo pixels)
import json,os; D=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(D+'/cams.json')); O={}
cr=lambda a,b:[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
for k,c in C.items():
    b=c.get('blender')
    if not b: continue
    d=lambda v:[v[1],v[0],v[2]]; p=b['location_m']; f,u=b['forward'],b['up']; r=cr(f,u); O[k]=dict(wh=c['size'],pos=[p[1]*1000+1700,p[0]*1000,p[2]*1000],R=[d(r),[-x for x in d(u)],d(f)],f=b['lens_mm_for_36mm_sensor']/36*c['size'][0],file='photos/'+os.path.basename(c['file']),rms_px=c.get('rms_px'))
json.dump(O,open(D+'/cameras_app.json','w'),indent=1); print(list(O))
