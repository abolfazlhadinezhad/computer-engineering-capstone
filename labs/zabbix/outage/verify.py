"""Check the archived Lab 07 trial without Docker or external packages."""
import csv
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
SECOND = 10**9


def instant(utc):
    whole, fraction = utc.removesuffix("Z").split(".")
    return int(datetime.fromisoformat(whole + "+00:00").timestamp()) * SECOND + int(fraction.ljust(9, "0"))


with (ROOT / "markers.csv").open() as file:
    markers = {row["marker"]: instant(row["utc"]) for row in csv.DictReader(file)}
stop = markers["stop"]
start = markers["start"]
with (ROOT / "history.csv").open() as file:
    rows = list(csv.DictReader(file))


def series(key):
    return [(int(r["clock"]) * SECOND + int(r["ns"]), int(r["value"]))
            for r in rows if r["source_id"] == str(key)]


ping = series(42237)
availability = series(42266)
problem, recovery = series(22391)
events = [r for r in rows if r["source_id"] == "22391"]
assert events[0]["recovery_id"] == events[1]["event_id"] != ""
assert problem[1] == 1 and recovery[1] == 0
assert stop < problem[0] < start < recovery[0]
assert any(t < stop and v == 1 for t, v in availability)
assert any(t < stop and v == 1 for t, v in ping)
assert not any(stop < t < start for t, _ in ping)
first_zero = min(t for t, v in availability if t > stop and v == 0)
first_one = min(t for t, v in availability if t > start and v == 1)
first_ping = min(t for t, v in ping if t > start and v == 1)
assert first_zero <= problem[0] and first_one == recovery[0]
for when, state in (problem, recovery):
    window = [v for t, v in availability if when - 180 * SECOND < t <= when]
    assert int(max(window) == 0) == state
    print("Event", state, "window", window)
for label, end, origin in [
    ("First unavailable sample", first_zero, stop),
    ("Detection", problem[0], stop),
    ("Stopped duration", start, stop),
    ("First stored ping after start", first_ping, start),
    ("Recovery detection", recovery[0], start),
    ("Open problem", recovery[0], problem[0]),
]:
    print(f"{label}: {(end - origin) / SECOND:.3f} s")
