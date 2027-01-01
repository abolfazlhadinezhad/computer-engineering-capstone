"""Freeze one verified Lab 01 pair for EveBox. No live tail or replay duplicates."""
import json
from pathlib import Path
import time

source = Path("/console")
target = Path("/export/eve.json")
if target.exists():
    print("Keeping existing snapshot")
    raise SystemExit(0)

for attempt in range(60):
    verified = sorted((source / "public").glob("[0-9]*.json"))
    if verified:
        break
    time.sleep(1)
else:
    raise RuntimeError("No verified Lab 01 result. Check the Suricata worker.")

run = verified[-1]
saved = json.loads(run.read_text())
events = []
for case in ("marker", "control"):
    path = source / run.stem / case / "eve.json"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    flow, = [row for row in rows if row["event_type"] == "flow"]
    alerts = [row for row in rows if row["event_type"] == "alert"]
    if str(flow["flow_id"]) != saved[case]["flow"]["flow_id"]:
        raise ValueError("Flow does not match verified run")
    if len(alerts) != int(case == "marker"):
        raise ValueError("Expected one marker alert and no control alert")
    for row in alerts:
        if row["flow_id"] != flow["flow_id"] or row["alert"]["signature_id"] != 1000001:
            raise ValueError("Unexpected alert")
    events.extend(alerts + [flow])

temp = target.with_suffix(".tmp")
temp.write_text("".join(json.dumps(row) + "\n" for row in events))
temp.replace(target)
print("Saved one alert and two flows from run", run.stem)
