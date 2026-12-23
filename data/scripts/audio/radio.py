"""The team radio messages of the race with their official addresses (OpenF1, session 11420) -> public/audio/radio.json. The clips stay on Formula 1's own server; the page plays them from there."""
import json, datetime as D
from pathlib import Path
R = Path(__file__).resolve().parents[3]; race = json.loads((R/'public/data/race.json').read_text()); t0 = D.datetime.fromisoformat(race['t0Iso']); out = []
for m in json.loads((R/'data/raw/radio/radio.json').read_text()):
    t = (D.datetime.fromisoformat(m['date'])-t0).total_seconds()
    if race['tStart'] < t < race['tEnd']: out.append(dict(t=round(t, 2), driver=m['driver_number'], url=m['recording_url']))
(R/'public/audio/radio.json').write_text(json.dumps(sorted(out, key=lambda m: m['t']), indent=0)); print(len(out), 'messages', [(m['t'], m['driver']) for m in out])
