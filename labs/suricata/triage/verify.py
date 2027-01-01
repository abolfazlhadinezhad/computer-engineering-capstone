"""Read-only evidence checks for the Lab 04 snapshot. No database writes."""
from datetime import datetime
import json
from pathlib import Path
import sys

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "trace"))
from check import read_fixture


def verify(rows):
    assert len(rows) == 3
    alert, = [r for r in rows if r["event_type"] == "alert"]
    flows = {r["flow_id"]: r for r in rows if r["event_type"] == "flow"}
    assert len(flows) == 2 and alert["flow_id"] in flows
    assert (alert["alert"]["signature_id"], alert["alert"]["rev"]) == (1000001, 1)
    for key, row in flows.items():
        linked = key == alert["flow_id"]
        name, word = ("marker", b"capstone") if linked else ("control", b"notebook")
        frames = read_fixture((LAB / f"runs/fixtures/{name}.pcap").read_bytes())
        flow = row["flow"]
        assert flow["alerted"] is linked
        assert round(datetime.fromisoformat(flow["start"]).timestamp() * 1e6) == frames[0]["time"]
        assert b"".join(f["data"] for f in frames if f["side"] == "C") == word * 16
        assert b"".join(f["data"] for f in frames if f["side"] == "S") == b"response" * 128
        for side, direction in [("C", "toserver"), ("S", "toclient")]:
            group = [f for f in frames if f["side"] == side]
            assert len(group) == flow["pkts_" + direction]
            assert sum(f["frame"] for f in group) == flow["bytes_" + direction]
        print(name, key, len(frames), sum(f["frame"] for f in frames), linked)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    source = LAB / "runs/evebox/input/eve.json"
    verify([json.loads(line) for line in source.read_text().splitlines()])
