"""Replay the archived availability predicate at stored samples only."""
import csv
from datetime import datetime
from pathlib import Path

with Path(__file__).with_name("samples.csv").open(encoding="utf-8") as file:
    rows = list(csv.DictReader(file))


def timestamp(row):
    seconds = datetime.fromisoformat(row["utc"] + "+00:00").timestamp()
    return int(seconds) * 10**9 + int(row["ns"])


times = [timestamp(row) for row in rows]
assert len(times) == 34 and times == sorted(times)
history = []
changes = []
previous = 0
for row, now in zip(rows, times):
    if row["itemid"] == "42237":
        assert not row["eventid"] and row["value"] == "1"
        continue
    assert row["itemid"] == "42266"
    history.append((now, int(row["value"])))
    window = [v for t, v in history if t > now - 180 * 10**9]
    problem = int(max(window) == 0)
    assert bool(row["eventid"]) == (problem != previous)
    if problem != previous:
        assert problem == int(row["trigger_value"])
        changes.append((row["eventid"], window, now))
        print(row["utc"], window, "PROBLEM" if problem else "OK")
    previous = problem

assert len(history) == 32
assert [(key, values) for key, values, _ in changes] == [("2", [0, 0]), ("3", [0, 0, 1])]
assert round((changes[1][2] - changes[0][2]) / 10**9) == 1740
print("Both transitions match. Duration rounded to seconds: 29 minutes.")
