"""Verify the frozen Lab 04 observations with Python 3.10+."""
import csv
from datetime import datetime, timezone
from itertools import pairwise
from pathlib import Path

with Path(__file__).with_name("samples.csv").open(encoding="ascii") as source:
    rows = list(csv.DictReader(source))

expected = [1798122777, *range(1798184157, 1798184758, 60)]
if len(rows) != len(expected):
    raise ValueError(f"Expected {len(expected)} records, received {len(rows)}")
for row, epoch in zip(rows, expected):
    utc = datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    if int(row["clock"]) != epoch or row["utc"] != utc or row["value"] != "1":
        raise ValueError(f"Unexpected time or value at {utc} UTC")

gaps = [int(b["clock"]) - int(a["clock"]) for a, b in pairwise(rows)]
print(f"Preceding gap: {gaps[0]} seconds")
print(f"Study window: {len(rows)-1} samples, {len(gaps)-1} intervals of {gaps[1]} seconds")
