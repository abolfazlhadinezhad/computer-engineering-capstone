"""Lab 06: score marker presence once per verified loopback flow."""
import json
from dataclasses import asdict
from pathlib import Path
import sys
import time

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "segments"))
sys.path.insert(0, str(LAB.parents[1] / "docs/reviews/suricata"))
from compare import measure
from metrics import Counts, evaluate

CASES = {(sample, layout) for sample in ("marker", "control")
         for layout in ("single", "split")}


def score(rows):
    if any(not isinstance(row.get("alerts"), list) for row in rows):
        raise ValueError("Missing or invalid alert evidence")
    keys = [(r["sample"], r["case"]) for r in rows]
    if len(keys) != len(CASES) or set(keys) != CASES:
        raise ValueError("Expected one verified flow per condition")
    positive = {key for key in CASES if key[0] == "marker"}
    hits = [key for key, row in zip(keys, rows) if row["alerts"]]
    return evaluate(positive, CASES - positive, hits)


def run():
    root = LAB / "runs/controls" / str(time.time_ns())
    root.mkdir(parents=True)
    rows = []
    for sample, layout in sorted(CASES):
        result = measure(root / sample, layout, sample)
        rows.append(dict(sample=sample, **result))
    counts = score(rows)
    report = dict(rows=rows, counts=asdict(counts), rates=counts.rates())
    (root / "summary.json").write_text(json.dumps(report, indent=2))
    print(root.name, counts, counts.rates())
    if counts != Counts(2, 0, 0, 2):
        raise AssertionError("Unexpected rule result. Review the saved evidence.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run()
