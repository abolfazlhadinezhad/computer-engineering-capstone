"""Synthetic flow-level evaluation. No packets, signatures or sensor required."""
from dataclasses import dataclass
from math import isclose


@dataclass(frozen=True)
class Counts:
    tp: int
    fp: int
    fn: int
    tn: int

    def rates(self):
        def ratio(a, b):
            return a / b if b else None

        return {
            "accuracy": ratio(self.tp + self.tn, self.tp + self.fp + self.fn + self.tn),
            "precision": ratio(self.tp, self.tp + self.fp),
            "recall": ratio(self.tp, self.tp + self.fn),
            "F1": ratio(2 * self.tp, 2 * self.tp + self.fp + self.fn),
            "false positive rate": ratio(self.fp, self.fp + self.tn),
        }


def evaluate(threats, benign, alert_rows):
    """IDs belong to one run. Each labeled flow has complete observation."""
    if threats & benign:
        raise ValueError("conflicting labels")
    flagged = set(alert_rows)
    if flagged - (threats | benign):
        raise ValueError("alert outside the labeled cohort")
    return Counts(len(threats & flagged), len(benign & flagged),
                  len(threats - flagged), len(benign - flagged))


def check():
    threats = set(range(1, 11))
    benign = set(range(11, 1001))
    # One repeated alert on flow 1, plus eight distinct benign flows.
    rows = list(range(1, 9)) + [1] + list(range(11, 19))
    silent = evaluate(threats, benign, [])
    example = evaluate(threats, benign, rows)
    assert silent == Counts(0, 0, 10, 990)
    assert example == Counts(8, 8, 2, 982)
    assert evaluate(threats, benign, set(rows)) == example
    assert silent.rates()["precision"] is None
    assert evaluate(set(), benign, []).rates()["recall"] is None
    assert all(v is None for v in evaluate(set(), set(), []).rates().values())
    for bad in [({1}, {1}, []), ({1}, {2}, [3])]:
        try:
            evaluate(*bad)
        except ValueError:
            continue
        raise AssertionError("invalid cohort accepted")
    assert example.rates()["accuracy"] == silent.rates()["accuracy"] == 0.99
    assert isclose(example.rates()["F1"], 8 / 13)
    assert isclose(example.rates()["false positive rate"], 8 / 990)
    for label, counts in [("Silent", silent), ("Example", example)]:
        print(label, counts)
        for name, value in counts.rates().items():
            print(" ", name, "undefined" if value is None else f"{value:.2%}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    check()
