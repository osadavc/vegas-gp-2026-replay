#!/usr/bin/env python3
"""Run a command while holding one of N machine-wide slots: slot.py <pool> <max> cmd args...
First come, first served: every waiter holds a locked ticket, and a slot goes to the oldest ticket that may use it. A ticket whose process is gone no longer counts."""
import fcntl, os, subprocess, sys, tempfile, time
pool, n, cmd = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
if pool == "browser": n = max(n, 3)
d = os.path.join(tempfile.gettempdir(), "vegas-slots"); os.makedirs(d, exist_ok=True)
LOCK = fcntl.LOCK_EX | fcntl.LOCK_NB
name = f"{pool}.q.{time.time_ns():020d}.{os.getpid()}.{n}"; path = os.path.join(d, name)
hidden = os.path.join(d, "." + name); ticket = open(hidden, "w"); fcntl.flock(ticket, LOCK); os.rename(hidden, path)  # visible only once it is locked

def ahead():
    """How many slots each older, living waiter may use."""
    out = []
    for f in sorted(os.listdir(d)):
        if not f.startswith(f"{pool}.q.") or f >= name: continue
        p = os.path.join(d, f)
        try:
            with open(p) as h: fcntl.flock(h, LOCK)
            os.unlink(p)  # nobody holds it: left behind
        except BlockingIOError: out.append(int(f.rsplit(".", 1)[1]))
        except FileNotFoundError: pass
    return out

try:
    while True:
        first = max(ahead(), default=0)  # slots below this number belong to somebody who came earlier
        for i in range(first, n):
            f = open(os.path.join(d, f"{pool}.{i}"), "w")
            try: fcntl.flock(f, LOCK)
            except BlockingIOError: f.close(); continue
            os.unlink(path); ticket.close(); path = None
            sys.exit(subprocess.call(cmd))
        time.sleep(0.5)
finally:
    if path and os.path.exists(path): os.unlink(path)
