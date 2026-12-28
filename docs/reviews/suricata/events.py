"""Offline exercise on a selected subset of one published Suricata flow."""
import json
from collections import defaultdict
from datetime import datetime
from itertools import permutations
from pathlib import Path


def correlate(rows, run):
    groups = defaultdict(list)
    for row in rows:
        key = (run, row["flow_id"])
        kind = row["event_type"]
        tx = row.get("tx_id")
        if kind == "fileinfo":
            nested = row["fileinfo"].get("tx_id")
            if tx is not None and nested is not None and tx != nested:
                raise ValueError("conflicting transaction identifiers")
            if tx is None:
                tx = nested
        groups[key, tx].append(row)
    return groups


def volume(row):
    flow = row["flow"]
    return flow["bytes_toserver"] + flow["bytes_toclient"]


def summary_total(rows):
    """Caller supplies one scoped flow. Decline missing or ambiguous summaries."""
    summaries = [r for r in rows if r["event_type"] == "flow"]
    return volume(summaries[0]) if len(summaries) == 1 else None


def check():
    rows = [json.loads(line) for line in
            Path(__file__).with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()]
    key = ("manual", 1676750115612680)
    expected = {(key, 0): ["fileinfo", "http"], (key, 1): ["alert"],
                (key, 3): ["anomaly"], (key, None): ["flow"]}
    for order in permutations(rows):
        groups = correlate(order, "manual")
        observed = {k: sorted(r["event_type"] for r in v) for k, v in groups.items()}
        assert observed == expected
        assert summary_total(order) == 3630504
    by_type = {r["event_type"]: r for r in rows}
    summary, alert = by_type["flow"], by_type["alert"]
    assert not (correlate(rows, "other").keys() & expected.keys())
    missing = dict(alert)
    del missing["tx_id"]
    assert (key, None) in correlate([missing], "manual")
    try:
        correlate([dict(by_type["fileinfo"], tx_id=1)], "manual")
    except ValueError:
        pass
    else:
        raise AssertionError("conflicting identifiers were accepted")
    assert summary_total([alert]) is None
    assert summary_total(rows + [summary]) is None
    assert volume(alert) == 9660
    assert volume(alert) + volume(summary) == 3640164
    parse = datetime.fromisoformat
    delta = parse(summary["flow"]["start"]) - parse(summary["timestamp"])
    assert delta.total_seconds() == 12.108402
    print("120 orders passed | tx 0: fileinfo + http | tx 1: alert | tx 3: anomaly")
    print("Flow bytes: 3630504 | excluded snapshot: 9660")
    print("Review timestamp: precedes start by", delta.total_seconds(), "seconds")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    check()
