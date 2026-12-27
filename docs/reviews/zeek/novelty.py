"""Two-window exercise. Only records initiated by an assigned local device count."""
import json
from collections import defaultdict
from ipaddress import ip_address
from pathlib import Path

from directions import LOCAL, owner


def classify(rows, start, split, end, *, history_complete):
    if not start < split < end:
        raise ValueError("Expected two ordered, nonempty windows")
    past, current = defaultdict(set), defaultdict(set)
    for row in rows:
        t = row["ts"]
        if not start <= t < end:
            continue
        source = ip_address(row["id.orig_h"])
        if source not in LOCAL:
            continue
        device = owner(str(source), t)
        if device == "unassigned":
            continue
        window = past if t < split else current
        window[device].add(str(ip_address(row["id.resp_h"])))

    result = {}
    for device, targets in current.items():
        seen = past[device]
        for target in targets:
            if target in seen:
                status = "seen"
            elif history_complete is not True:
                status = "coverage_unknown"
            elif not seen:
                status = "insufficient_history"
            else:
                status = "new_to_window"
            result[device, target] = status
    return result


if __name__ == "__main__":
    root = Path(__file__).parent
    rows = json.loads((root / "directions.json").read_text())
    rows += json.loads((root / "current.json").read_text())

    def replay(records, coverage=True):
        return classify(records, 100, 140, 180, history_complete=coverage)

    old, new = "198.51.100.8", "203.0.113.7"
    expected = {("A", old): "seen", ("A", new): "new_to_window",
                ("B", old): "insufficient_history", ("C", old): "insufficient_history"}
    assert replay(rows) == replay(reversed(rows)) == expected
    assert replay(rows + [dict(rows[-1], ts=180, **{"id.resp_h": new})]) == expected
    assert replay(rows + [dict(rows[3], ts=170)]) == expected
    for coverage in (False, None):
        partial = replay(rows, coverage)
        assert partial["A", old] == "seen"
        assert partial["A", new] == "coverage_unknown"
        assert "new_to_window" not in partial.values()
    for key, status in sorted(replay(rows).items()):
        print(*key, status)
