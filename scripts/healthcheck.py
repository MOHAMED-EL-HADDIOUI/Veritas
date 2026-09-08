from __future__ import annotations
"""make health: probe API + readiness."""
import json
import urllib.request
API = "http://localhost:8000"
def get(p):
    with urllib.request.urlopen(API + p, timeout=10) as r: return r.status, json.loads(r.read() or b"{}")
try:
    print("live:", get("/live"))
    print("ready:", get("/ready")[1].get("ready"), get("/ready")[1].get("dependencies"))
except Exception as e:
    print("UNHEALTHY:", e); raise SystemExit(1)
