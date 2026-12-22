#!/bin/bash
# Slow photo queue (one request at a time).
cd "$(dirname "$0")"
while IFS='|' read -r d q; do echo "== $d | $q"; python3 commons.py "photos/$d" "$q" 6 2>&1 | tail -7; sleep 6; done <<'Q'
sphere|Sphere Las Vegas exterior night
f1|Las Vegas Grand Prix 2023 night
f1|Las Vegas Strip Circuit
f1|Las Vegas Grand Prix 2025
venetian|Venetian Las Vegas campanile night
palazzo|Palazzo Las Vegas tower
wynn|Wynn Encore Las Vegas
ti|Treasure Island Las Vegas hotel
mirage|Hard Rock Las Vegas construction
mirage|The Mirage Las Vegas hotel exterior
caesars|Caesars Palace Las Vegas night
highroller|High Roller Las Vegas night
linq|LINQ Las Vegas
harrahs|Harrah's Las Vegas Strip
flamingo|Flamingo Las Vegas hotel night
cromwell|Cromwell Las Vegas
horseshoe|Horseshoe Las Vegas
paris|Paris Las Vegas Eiffel Tower night
ph|Planet Hollywood Las Vegas night
bellagio|Bellagio Las Vegas fountains night
cosmo|Cosmopolitan Las Vegas night
vdara|Vdara CityCenter Las Vegas
aria|Aria Resort Las Vegas
parkmgm|Park MGM Las Vegas
mgm|MGM Grand Las Vegas night
strip|Las Vegas Strip night aerial
strip|Las Vegas Boulevard night 2024
strip|Las Vegas skyline night
Q
echo ALLDONE
