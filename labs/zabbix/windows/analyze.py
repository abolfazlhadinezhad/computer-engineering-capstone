"""Replay a fixed three-minute span of Lab 10 at six aggregation widths."""
import csv
from bisect import bisect_left
from math import isclose
from pathlib import Path
from statistics import fmean, pstdev

ROOT = Path(__file__).parent
START = 1798283340
WIDTHS = (1, 5, 10, 30, 60, 180)


def edges(rows):
    # Doubled midpoint timestamps preserve integer precision during lookup.
    times = [a + b for a, _, b in rows]
    if not rows or any(a > b for a, _, b in rows):
        raise ValueError("Invalid read bounds")
    for i in range(1, len(rows)):
        if not 0 < times[i] - times[i-1] <= 2_000_000_000 or rows[i][1] < rows[i-1][1]:
            raise ValueError("Gap over one second, clock reversal or counter reset")
    result = []
    for second in range(181):
        t = (START + second) * 2_000_000_000
        j = bisect_left(times, t)
        if j == len(times) or t < times[0]:
            raise ValueError("Incomplete coverage")
        if t == times[j]:
            result.append(rows[j][1])
        else:
            fraction = (t - times[j-1]) / (times[j] - times[j-1])
            result.append(rows[j-1][1] + fraction * (rows[j][1] - rows[j-1][1]))
    return result


def rates(counters, width):
    return [8 * (counters[i+width] - counters[i]) / width for i in range(0, 180, width)]


def main():
    with (ROOT.parent / "rate/counter.csv").open() as stream:
        samples = [tuple(map(int, row)) for row in list(csv.reader(stream))[1:]]
    counts = edges(samples)
    print(len(samples), "reads, endpoint estimates", counts[0], counts[-1])
    with (ROOT / "bins.csv").open("w", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(["width_s", "start_s", "bps"])
        for w in WIDTHS:
            values = rates(counts, w)
            assert len(values) * w == 180
            assert isclose(sum(values) * w, 8 * (counts[-1] - counts[0]))
            for i, v in enumerate(values):
                out.writerow([w, i*w, f"{v:.6f}"])
            print(w, len(values), fmean(values), min(values), max(values),
                  pstdev(values), values.index(max(values))*w)


if __name__ == "__main__":
    main()
