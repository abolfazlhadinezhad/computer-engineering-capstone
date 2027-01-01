"""Offline regression check for the two reviewed marker labels."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trace"))
from check import CAPTURE, LAB, RULE, SURICATA

BASE = "suricata -c /etc/suricata/suricata.yaml -S /marker.rules --init-errors-fatal -l /tmp"


def run(rule, command):
    return subprocess.run([
        "docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
        "--read-only", "--security-opt", "no-new-privileges", "--tmpfs", "/tmp",
        "--user", "suricata", "-w", "/tmp",
        "--mount", f"type=bind,source={rule},target=/marker.rules,readonly",
        "--mount", f"type=bind,source={CAPTURE.parent},target=/fixtures,readonly",
        "--entrypoint", "sh", SURICATA, "-c", command
    ], capture_output=True, text=True, timeout=60)


def verify(folder):
    source = RULE.read_text().strip()
    if len(source.splitlines()) != 1 or 'msg:"Marker found"' not in source or 'rev:1;' not in source:
        raise ValueError("Review the new baseline before comparing revisions")
    path = folder / "candidate.rules"
    path.write_text(source.replace("rev:1;", "unknown_lab_keyword:1;"))
    bad = run(path, BASE + " -T -v")
    if not bad.returncode or "unknown_lab_keyword" not in bad.stdout + bad.stderr:
        raise RuntimeError("Expected a keyword error", bad.stderr)
    report = {"invalid_rule_exit": bad.returncode, "revisions": []}
    for rev, label in [(1, "Marker found"), (2, "Lab marker found")]:
        path.write_bytes((source.replace("Marker found", label).replace(
            "rev:1;", f"rev:{rev};") + "\n").encode())
        test = run(path, BASE + " -T -v")
        test.check_returncode()
        if "1 rules successfully loaded, 0 rules failed" not in test.stdout + test.stderr:
            raise RuntimeError(test.stdout, test.stderr)
        row = {"revision": rev, "loaded": 1, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        for case in ("marker", "control"):
            result = run(path, BASE + " --runmode single -k none -r /fixtures/" +
                         case + ".pcap >&2 && cat eve.json")
            result.check_returncode()
            events = [json.loads(line) for line in result.stdout.splitlines()]
            alerts = [e["alert"] for e in events if e["event_type"] == "alert"]
            actual = [[a["signature_id"], a["rev"], a["signature"]] for a in alerts]
            expected = [[1000001, rev, label]] if case == "marker" else []
            if actual != expected or sum(e["event_type"] == "flow" for e in events) != 1:
                raise ValueError(case, actual, "Check alerts and flow count")
            row[case] = actual
        report["revisions"].append(row)
    return report


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=LAB / "runs") as work:
        print(json.dumps(verify(Path(work)), indent=2))
