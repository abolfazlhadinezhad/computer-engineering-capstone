"""Compare the Linux receive counter with the last Zabbix rate in a pair."""
import csv
from pathlib import Path

ROOT = Path(__file__).parent
SEC = 10**9


def read(name):
    with (ROOT / name).open() as stream:
        return [tuple(map(int, row)) for row in list(csv.reader(stream))[1:]]


def compare(samples, rates):
    if len(rates) != 2:
        raise ValueError("Expected exactly two consecutive rate records")
    start, end = [s * SEC + ns for s, ns, _ in rates]
    dt = (end - start) / SEC
    if abs(dt - 180) > 1:
        raise ValueError("Missing or irregular scheduled poll")
    if not samples or any(a > b for a, _, b in samples):
        raise ValueError("Invalid read times")
    for (_, x, b), (a, y, _) in zip(samples, samples[1:]):
        if a < b or a - b > SEC or y < x:
            raise ValueError("Clock reversal, gap or counter reset")

    def bracket(t):
        before = [row for row in samples if row[2] <= t]
        after = [row for row in samples if row[0] >= t]
        if not before or not after:
            raise ValueError("Counter capture does not cover both endpoints")
        return before[-1], after[0]

    left, right = bracket(start), bracket(end)
    x, y = left[0], right[0]
    elapsed = ((y[0] - x[0]) + (y[2] - x[2])) / (2 * SEC)
    estimate = 8 * (y[1] - x[1]) / elapsed
    low = 8 * (right[0][1] - left[1][1]) / dt
    high = 8 * (right[1][1] - left[0][1]) / dt
    stored = rates[-1][2]
    error = abs(estimate - stored)
    return left, right, dt, elapsed, estimate, stored, error, low, high


if __name__ == "__main__":
    rows = read("counter.csv")
    left, right, dt, elapsed, estimate, stored, error, low, high = compare(rows, read("rates.csv"))
    print("Start and end brackets (ns, bytes, ns)", left, right)
    print(f"Reads {len(rows)}, scheduled interval {dt:.6f} s, observed interval {elapsed:.6f} s")
    print(f"Linux {estimate:.3f} bps, Zabbix {stored} bps, absolute difference {error:.3f} bps")
    print(f"Relative difference {100 * error / stored:.5f}%" if stored else "Zero reference, percentage undefined")
    print(f"Counter bounds at recorded timestamps [{low:.3f}, {high:.3f}] bps")
