#!/usr/bin/env python3
"""Show a log of the live mode: python3 show_live.py build/live_iphone.json"""
import json
import statistics
import sys

d = json.load(open(sys.argv[1]))
events = d.get("events", [])
if "-q" not in sys.argv:
    for e in events:
        print(f"{e['at']:6.1f}", e.get("heard", ""), "|", e.get("said", ""), "|", *(f"{k[:-2]} {e.get(k, 0) / 1000:.1f}" for k in ("asrMs", "mtMs", "voiceMs", "lateMs", "waitingMs")), e.get("error") or "")
print({k: v for k, v in d.items() if k not in ("events", "health")})
late = sorted(e["lateMs"] / 1000 for e in events if e.get("lateMs"))
if late:
    print(f"{len(late)} phrases, behind speech: median {statistics.median(late):.1f} s, slowest 5% {late[int(len(late) * .95)]:.1f} s")
for h in d.get("health", [])[:: max(1, len(d["health"]) // 8)] + d.get("health", [])[-1:]:
    x = h["health"]
    print(f"{h['at'] / 60:5.1f} min, heat {x['heat']}, battery {x['batteryPercent']}%, {x['batteryCelsius']} °C, charging {x['charging']}, peak {x['peakMb']:.0f} MB")
