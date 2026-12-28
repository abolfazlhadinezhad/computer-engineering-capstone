"""Offline teaching model for one fixed rule, not a Suricata parser."""
from dataclasses import dataclass, replace
from pathlib import Path


@dataclass(frozen=True)
class Observation:
    protocol: str = "tcp"
    source: tuple = ("127.0.0.2", 41000)
    destination: tuple = ("127.0.0.1", 18080)
    established: bool = True
    to_server: bool = True
    payload: bytes = b"capstone" * 16


BASE = Observation()
WORD = b"capstone"


def contains_marker(data):
    """Track matched prefix length. Only the first byte of this word is c."""
    state = 0
    for byte in data:
        if byte == WORD[state]:
            state += 1
            if state == len(WORD):
                return True
        else:
            state = int(byte == WORD[0])
    return False


def evaluate(row):
    """Report the first failed condition in our teaching order."""
    if (row.protocol, row.source, row.destination) != (
        BASE.protocol, BASE.source, BASE.destination
    ):
        return "header"
    if not (row.established and row.to_server):
        return "flow"
    return "match" if contains_marker(row.payload) else "content"


def check():
    # Pin the example so a rule edit prompts a review of this fixed model.
    expected_rule = 'alert tcp 127.0.0.2 41000 -> 127.0.0.1 18080 (msg:"Marker found"; flow:established,to_server; content:"capstone"; sid:1000001; rev:1;)'
    if Path(__file__).with_suffix(".rules").read_text(encoding="utf-8").strip() != expected_rule:
        raise ValueError("Review model against the changed rule")
    cases = [
        ("lab request", BASE, "match"),
        ("equal length", replace(BASE, payload=b"notebook" * 16), "content"),
        ("capital letter", replace(BASE, payload=b"Capstone" * 16), "content"),
        ("embedded", replace(BASE, payload=b"xcapstoney"), "match"),
        ("restart prefix", replace(BASE, payload=b"capcapstone"), "match"),
        ("truncated", replace(BASE, payload=b"capston"), "content"),
        ("other port", replace(BASE, destination=("127.0.0.1", 18081)), "header"),
        ("reverse", replace(BASE, source=BASE.destination, destination=BASE.source,
                            to_server=False), "header"),
        ("role only", replace(BASE, to_server=False), "flow"),
        ("state only", replace(BASE, established=False), "flow"),
    ]
    for name, row, expected in cases:
        result = evaluate(row)
        if result != expected or contains_marker(row.payload) != (WORD in row.payload):
            raise AssertionError((name, result, expected))
        print(f"{name:16} {result}")
    print(f"{len(cases)} cases passed")


if __name__ == "__main__":
    check()
