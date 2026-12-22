#!/bin/bash
# ./publish.sh [--art] [--track] : builds in Blender, compresses, writes everything to build/preview (look at it with shot.mjs)
# ./publish.sh --live            : copies the finished preview to public/models/env, file by file, manifest last
set -e; cd "$(dirname "$0")"; O=../../../public/models/env; P=build/preview; mkdir -p $P
if [ "$1" = "--live" ]; then
  for f in $P/*.glb $P/paddock_zones.json $P/paddock.json; do n=$(basename $f); cmp -s $f $O/$n || { cp $f $O/.$n.tmp && mv $O/.$n.tmp $O/$n && echo "live: $n"; }; done; exit 0
fi
case " $* " in *" --art "*) ./run.sh atlas.py; ./run.sh atlas2.py;; esac
q() { grep -v "^Blender \|Read prefs\|^$\|Blender quit\|^Info" || true; }
case " $* " in *" --track "*) ../../../tools/bl "$PWD/trackside.py" 2>&1 | q;; esac
../../../tools/bl "$PWD/build.py" 2>&1 | q
for c in build/paddock_*.glb build/trackside_*.glb; do [ -f "$c" ] || continue; n=$(basename $c); [ $c -nt $P/$n ] || continue; node optimise.mjs $c build/out_$n 2>&1 | grep -v "quantize\|prune\|^$"; mv build/out_$n $P/$n; done
python3 -I - "$P" <<'E2'
import json,os,sys
O=sys.argv[1]; q=dict(paddock_main=(0,None),paddock_gear=(0,900),trackside_main=(1,None)); fs=[f for f in sorted(os.listdir(O)) if f.endswith('.glb') and f[:-4] in q]
json.dump({'name':'paddock','chunks':[dict(file=f,priority=q[f[:-4]][0],receiveShadow=f=='paddock_main.glb',**({'viewDistance':q[f[:-4]][1]} if q[f[:-4]][1] else {})) for f in sorted(fs,key=lambda f:q[f[:-4]][0])]},open(f'{O}/paddock.json','w'))
print(round(sum(os.path.getsize(f'{O}/{f}') for f in fs)/1e6,1),'MB',fs)
E2
