"""Measure metadata on the Lab 01 marker without changing the persistent worker."""
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "revisions"))
from verify import BASE, LAB, RULE, run

CASES = [
    (1, "", "", 3),
    (3, "classtype:misc-activity;", "Misc activity", 3),
    (4, "classtype:misc-activity; priority:1;", "Misc activity", 1),
]


def measure(folder):
    source = RULE.read_text().strip()
    if source.count("rev:1;") != 1 or len(source.splitlines()) != 1:
        raise ValueError("Review the baseline rule")
    path = folder / "candidate.rules"
    rows = []
    for rev, options, category, severity in CASES:
        path.write_text(source.replace("rev:1;", f"rev:{rev}; {options}"))
        run(path, BASE + " -T").check_returncode()
        row = {"revision": rev, "options": options}
        for case in ("control", "marker"):
            replay = run(path, BASE + " --runmode single -k none -r /fixtures/" +
                         case + ".pcap >&2 && cat eve.json")
            replay.check_returncode()
            events = [json.loads(line) for line in replay.stdout.splitlines()]
            alerts = [e["alert"] for e in events if e["event_type"] == "alert"]
            row[case] = len(alerts)
            if sum(e["event_type"] == "flow" for e in events) != 1 or len(alerts) != int(case == "marker"):
                raise ValueError(rev, case, "Unexpected flow or alert count")
            if alerts:
                alert = alerts[0]
                observed = [alert[k] for k in ("signature_id", "rev", "signature", "category", "severity")]
                if observed != [1000001, rev, "Marker found", category, severity]:
                    raise ValueError(observed)
                row.update(category=alert["category"], severity=alert["severity"])
                if rev == 4:
                    snapshot = replay.stdout
        rows.append(row)
    (LAB / "runs/severity-preview.json").write_bytes(snapshot.encode())
    return rows


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=LAB / "runs") as work:
        print(json.dumps(measure(Path(work)), indent=2))
