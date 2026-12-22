"""Download per-car telemetry for the 2026 Las Vegas GP (OpenF1 session 11420)."""
import json, sys, time, urllib.request, urllib.error
from pathlib import Path
RAW = Path(__file__).resolve().parents[1] / "raw"; BASE = "https://api.openf1.org/v1"; KEY = 11420
nums = [d["driver_number"] for d in json.loads((RAW / "drivers.json").read_text())]
jobs = [(e, n) for n in nums for e in ("location", "car_data")]
for e, n in jobs:
    out = RAW / f"{e}_{n}.json"
    if out.exists() and out.stat().st_size > 1000: continue
    for attempt in range(6):
        try:
            req = urllib.request.Request(f"{BASE}/{e}?session_key={KEY}&driver_number={n}", headers={"User-Agent": "python-urllib"})
            body = urllib.request.urlopen(req, timeout=90).read(); rows = json.loads(body)
            out.write_bytes(body); print(e, n, len(rows), flush=True); break
        except urllib.error.HTTPError as x:
            print("HTTP", x.code, e, n, "attempt", attempt, flush=True)
            if x.code == 404: break
            time.sleep(15 * (attempt + 1))
        except Exception as x:
            print("ERR", type(x).__name__, x, e, n, "attempt", attempt, flush=True); time.sleep(10 * (attempt + 1))
    else: print("GAVE UP", e, n, flush=True)
    time.sleep(2.5)
print("DONE", flush=True)
