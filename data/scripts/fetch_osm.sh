#!/bin/bash
# Fetch OSM geometry around the circuit, backing off when Overpass is busy.
cd "$(dirname "$0")/../geo"
for w in 20 40 80 160 240 300; do
  c=$(curl -s -m 200 -A "python-urllib" -w "%{http_code}" -o osm.tmp --data-urlencode "data@q.overpassql" https://overpass-api.de/api/interpreter)
  if [ "$c" = 200 ] && python3 -I -c "import json;json.load(open('osm.tmp'))['elements'][0]" 2>/dev/null; then mv osm.tmp osm.json; echo "OK $(wc -c < osm.json) bytes"; exit 0; fi
  echo "HTTP $c, waiting ${w}s"; sleep $w
done
echo "GAVE UP"; exit 1
