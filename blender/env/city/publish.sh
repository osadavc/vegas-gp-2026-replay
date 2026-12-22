#!/bin/bash
# compress build/city_*.glb into public/models/env and write the manifest
set -e; cd "$(dirname "$0")"; O=../../../public/models/env
for c in ground sphere hero fabric street show far; do [ -f build/city_$c.glb ] || continue; node optimise.mjs build/city_$c.glb build/out_$c.glb 2>&1 | grep -v "quantize\|prune\|^$"; mv build/out_$c.glb $O/city_$c.glb; done
[ -f build/city_lights.bin ] && cp build/city_lights.bin $O/.city_lights.tmp && mv $O/.city_lights.tmp $O/city_lights.bin
python3 -I - "$O" <<'P'
import json,os,sys
O=sys.argv[1]; q=[('ground',0,None),('sphere',0,None),('hero',0,None),('fabric',1,None),('street',1,None),('show',1,None),('far',2,None)]
json.dump({'name':'city','chunks':[dict(file=f'city_{c}.glb',priority=p,**({'viewDistance':v} if v else {})) for c,p,v in q if os.path.exists(f'{O}/city_{c}.glb')]},open(f'{O}/city.json','w'))
print(round(sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O) if f.startswith('city_'))/1e6,1),'MB')
P
