"""One fixed loopback marker, two verified TCP layouts."""
import json
from pathlib import Path
import subprocess
import sys
import time

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "trace"))
sys.path.insert(0, str(LAB.parents[1] / "docs/reviews/suricata"))
from check import read_fixture, replay, ZEEK, SURICATA
from stream import inspect_range

PYTHON = "python@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7"
REQUEST = b"capstone" + b"." * 120


def measure(root, case, sample="marker"):
    assert case in ("single", "split") and sample in ("marker", "control")
    request = REQUEST if sample == "marker" else b"notebook" + b"." * 120
    work = root / case
    work.mkdir(parents=True)
    generator = LAB.parent / "zeek/exchange.py"
    subprocess.run(["docker", "run", "--rm", "--network", "none", "--read-only",
                    "--cap-drop", "ALL", "--cap-add", "NET_RAW", "--security-opt",
                    "no-new-privileges", "--mount", f"type=bind,source={generator},target=/lab.py,readonly",
                    "--mount", f"type=bind,source={work},target=/out", "-w", "/out",
                    PYTHON, "python", "-B", "/lab.py", f"--{case}-{sample}"],
                   check=True, timeout=60)
    capture = work / "local.pcap"
    raw = capture.read_bytes()
    frames = read_fixture(raw)
    parts = [(i, f) for i, f in enumerate(frames, 1) if f["side"] == "C" and f["payload"]]
    chunks = [f["data"] for _, f in parts]
    assert b"".join(chunks) == request
    assert chunks == ([request] if case == "single" else [request[:3], request[3:]])
    assert any(b"capstone" in c for c in chunks) == (case == "single" and sample == "marker")
    window = []
    for _, frame in parts:
        offset = frame["seq"] - 1
        window.append((offset, frame["data"][:8 - offset]))
    assert inspect_range(window) == ("match" if sample == "marker" else "different")
    assert b"".join(f["data"] for f in frames if f["side"] == "S") == b"response" * 128
    z, = replay(ZEEK, "zeek -C -r /in.pcap LogAscii::use_json=T && cat conn.log", capture)
    rows = replay(SURICATA, "suricata -c /etc/suricata/suricata.yaml -S /marker.rules "
                  "-l /tmp --runmode single -k none -r /in.pcap >&2 && cat eve.json", capture)
    (work / "records.json").write_text(json.dumps([z, *rows]))
    assert raw == capture.read_bytes()
    assert (z["orig_bytes"], z["resp_bytes"], z["missed_bytes"], z["conn_state"]) == (128, 1024, 0, "SF")
    flow, = [r for r in rows if r["event_type"] == "flow"]
    alerts = [r for r in rows if r["event_type"] == "alert"]
    assert flow["flow"]["alerted"] == bool(alerts), "Incomplete or inconsistent event output"
    for row in alerts:
        assert row["flow_id"] == flow["flow_id"]
        assert (row["alert"]["signature_id"], row["alert"]["rev"]) == (1000001, 1)
    for side, prefix, direction in [("C", "orig", "toserver"), ("S", "resp", "toclient")]:
        group = [f for f in frames if f["side"] == side]
        assert len(group) == z[prefix + "_pkts"] == flow["flow"]["pkts_" + direction]
        assert sum(f["ip"] for f in group) == z[prefix + "_ip_bytes"]
        assert sum(f["frame"] for f in group) == flow["flow"]["bytes_" + direction]
    result = dict(case=case, data_frames=[i for i, _ in parts], chunks=list(map(len, chunks)),
                  packets=len(frames), ip=sum(f["ip"] for f in frames),
                  captured=sum(f["frame"] for f in frames), alerts=[r["pcap_cnt"] for r in alerts])
    print(result, flush=True)
    print([(i, f["side"], f["payload"], f["frame"]) for i, f in enumerate(frames, 1)])
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    root = LAB / "runs/segments" / str(time.time_ns())
    root.mkdir(parents=True)
    results = [measure(root, case) for case in ("single", "split")]
    (root / "summary.json").write_text(json.dumps(results, indent=2))
    assert all(r["alerts"] for r in results), "Review missing detection in saved records"
