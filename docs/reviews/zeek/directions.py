"""Offline exercise for one synthetic network with complete payload counts."""
import json
from collections import Counter
from ipaddress import ip_address, ip_network
from pathlib import Path

LOCAL = ip_network("192.0.2.0/24")
# Half-open assignment intervals in the same seconds as the fixture.
ASSIGNMENTS = [
    ("192.0.2.10", 0, 150, "A"),
    ("192.0.2.10", 150, 300, "C"),
    ("192.0.2.20", 0, 300, "B"),
]


def owner(address, when):
    matches = [name for addr, start, end, name in ASSIGNMENTS
               if addr == address and start <= when < end]
    return matches[0] if len(matches) == 1 else "unassigned"


def account(records):
    network, sent, received = Counter(), Counter(), Counter()
    for r in records:
        a, b = r["id.orig_h"], r["id.resp_h"]
        for src, dst, field in [(a, b, "orig_bytes"), (b, a, "resp_bytes")]:
            size = r.get(field)
            if type(size) is not int or size < 0:
                raise ValueError(f"Missing or invalid {field}")
            source = ip_address(src) in LOCAL
            target = ip_address(dst) in LOCAL
            if source:
                sent[owner(src, r["ts"])] += size
            if target:
                received[owner(dst, r["ts"])] += size
            if source and target:
                network["internal"] += size
            elif source:
                network["outbound"] += size
            elif target:
                network["inbound"] += size
    return network, sent, received


if __name__ == "__main__":
    rows = json.loads(Path(__file__).with_name("directions.json").read_text())
    net, sent, received = account(rows)
    assert net == {"internal": 4000, "inbound": 2650, "outbound": 350}
    assert sent == {"A": 1200, "B": 3100, "unassigned": 50}
    assert received == {"A": 4800, "B": 1500, "unassigned": 350}
    assert sum(sent.values()) + sum(received.values()) == sum(net.values()) + net["internal"]
    assert owner("192.0.2.10", 149) == "A"
    assert owner("192.0.2.10", 150) == "C"
    assert owner("192.0.2.10", 300) == "unassigned"
    print("Network", dict(net), "Sent", dict(sent), "Received", dict(received))
