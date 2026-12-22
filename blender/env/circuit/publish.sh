#!/bin/bash
# build, compress, publish the circuit: ./publish.sh [--data] [road walls rig ...]   (no names = all parts). Files are swapped in whole; the manifest goes last.
# --data: also the drafts of data/geo (track.json, floodlights.json, crowd_zones.json), all in the same second as the models
set -e; cd "$(dirname "$0")"; O=../../../public/models/env; D=../../../public/data; G=../../../data/geo; DATA=0; [ "$1" = "--data" ] && { DATA=1; shift; }
P=${@:-road walls rig}
[ "$BUILT" = 1 ] || ./run.sh build.py $P   # BUILT=1: publish the models that are already in build/
for n in $P; do node optimise.mjs build/circuit_$n.glb build/out_$n.glb 2>&1 | grep -v "quantize:\|prune\|^$"; done
if [ $DATA = 1 ]; then
  (cd ../../.. && uv run -q --with numpy --with shapely python data/scripts/geo/publish_track.py) | tee build/publish.txt; ! grep -q "^FAIL" build/publish.txt
  for f in track floodlights crowd_zones; do python3 -I -c "import json,sys; json.load(open(sys.argv[1]))" $G/${f}_draft.json; cp $G/${f}_draft.json $D/$f.json.new; done
  for f in track floodlights crowd_zones; do mv $D/$f.json.new $D/$f.json; done
fi
for n in $P; do mv build/out_$n.glb $O/circuit_$n.glb; done
case " $P " in *" fix "*) python3 -I -c "import json; json.load(open('build/circuit_lightpanels.json'))"; cp build/circuit_lightpanels.json $O/circuit_lightpanels.json.new; mv $O/circuit_lightpanels.json.new $O/circuit_lightpanels.json;; esac   # places of the FIA light panels, read by src/engine/env/panels.ts
python3 -I - "$O" <<'P'
import json,os,sys
O=sys.argv[1]; q=dict(road=(0,None,False,True),walls=(0,None,False,True),rig=(0,None,False,False),fix=(1,None,False,True))
fs=[c for c in q if os.path.exists(f'{O}/circuit_{c}.glb')]
json.dump({'name':'circuit','chunks':[dict(file=f'circuit_{c}.glb',priority=q[c][0],castShadow=q[c][2],receiveShadow=q[c][3]) for c in fs]},open(f'{O}/circuit.json.tmp','w')); os.replace(f'{O}/circuit.json.tmp',f'{O}/circuit.json')
print(round(sum(os.path.getsize(f'{O}/circuit_{f}.glb') for f in fs)/1e6,1),'MB',fs)
P
