"""Offline role counts for the reduced step 3 fixture."""
import json
from collections import Counter, defaultdict
from ipaddress import ip_address
from pathlib import Path

from directions import LOCAL, owner


def features(rows, start, end):
    if start >= end:
        raise ValueError("Expected a positive window")
    initiated, responded = Counter(), Counter()
    destinations = defaultdict(set)
    unassigned = 0
    for row in rows:
        t = row["ts"]
        if not start <= t < end:
            continue
        origin = ip_address(row["id.orig_h"])
        target = ip_address(row["id.resp_h"])
        for endpoint, counts in ((origin, initiated), (target, responded)):
            if endpoint not in LOCAL:
                continue
            device = owner(str(endpoint), t)
            if device == "unassigned":
                unassigned += 1
                continue
            counts[device] += 1
            if counts is initiated:
                destinations[device].add(target)
    return {
        device: (initiated[device], responded[device], len(destinations[device]))
        for device in sorted(initiated.keys() | responded.keys())
    }, unassigned


if __name__ == "__main__":
    rows = json.loads(Path(__file__).with_name("directions.json").read_text())
    actual = features(rows, 100, 140)
    assert actual == ({"A": (2, 0, 2), "B": (0, 2, 0)}, 1)
    assert features(reversed(rows), 100, 140) == actual
    assert features(rows, 110, 120) == ({"A": (1, 0, 1)}, 0)
    assert features(rows, 140, 150) == ({}, 0)
    repeat = dict(rows[1], ts=115)
    assert features(rows + [repeat], 100, 140)[0]["A"] == (3, 0, 2)
    assert features([dict(rows[1], ts=150)], 150, 160) == ({"C": (1, 0, 1)}, 0)
    print("Device: (initiated, responder appearances, distinct destination addresses)")
    print(actual[0], "Unassigned local endpoints:", actual[1])
