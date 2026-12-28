"""Only replay the two local fixtures and the single reviewed marker rule."""
import json
from pathlib import Path
import subprocess
import time

public = Path("/data/public")
public.mkdir(exist_ok=True)
request = Path("/queue/run")
version = subprocess.check_output(["suricata", "-V"], text=True).strip()
base = ["suricata", "-c", "/etc/suricata/suricata.yaml", "-S", "/lab/marker.rules"]


def publish(name, result):
    temp = public / (name + ".tmp")
    temp.write_text(json.dumps(result))
    temp.replace(public / name)


def replay(work, case):
    path = work / case
    path.mkdir()
    subprocess.run(base + ["-l", str(path), "--runmode", "single", "-k", "none",
                           "-r", "/fixtures/" + case + ".pcap"], check=True, timeout=30)
    rows = [json.loads(line) for line in (path / "eve.json").read_text().splitlines()]
    flows = [row for row in rows if row["event_type"] == "flow"]
    alerts = [row for row in rows if row["event_type"] == "alert"]
    if len(flows) != 1:
        raise ValueError(f"{case}: expected one flow")
    flow = flows[0]
    if (flow["src_ip"], flow["src_port"], flow["dest_ip"], flow["dest_port"],
            flow["proto"]) != ("127.0.0.2", 41000, "127.0.0.1", 18080, "TCP"):
        raise ValueError("Unexpected endpoints")
    counters = flow["flow"]
    if min(counters["pkts_toserver"], counters["pkts_toclient"]) < 1:
        raise ValueError("Missing direction")
    if bool(alerts) != (case == "marker"):
        raise ValueError(f"{case}: unexpected alert count {len(alerts)}")
    for row in alerts:
        if (row["flow_id"], row["alert"]["signature_id"], row["alert"]["rev"]) != (
                flow["flow_id"], 1000001, 1):
            raise ValueError("Unexpected signature or flow")
    # Keep identifiers exact when JavaScript reads the published copy.
    for row in [flow, *alerts]:
        row["flow_id"] = str(row["flow_id"])
    print(case, len(alerts), "alerts")
    return dict(flow=flow, alerts=alerts,
                packets=counters["pkts_toserver"] + counters["pkts_toclient"])


def run():
    work = Path("/data") / str(time.time_ns())
    work.mkdir()
    subprocess.run(base + ["-T", "-l", str(work)], check=True, timeout=30)
    results = {case: replay(work, case) for case in ("marker", "control")}
    publish(work.name + ".json", results)
    print("Verified", work.name)


state = "idle"
first = not any(public.glob("[0-9]*.json"))
print(version)
while True:
    if first or request.exists():
        first = False
        publish("status.json", dict(state="running", version=version, heartbeat=time.time()))
        request.unlink(missing_ok=True)
        try:
            run()
            state = "idle"
        except Exception as exc:
            print("Experiment failed", exc)
            state = "failed"
    publish("status.json", dict(state=state, version=version, heartbeat=time.time()))
    time.sleep(2)
