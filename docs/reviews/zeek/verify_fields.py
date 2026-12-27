"""Offline checks for the selected public facts and constructed edge cases."""


import json
from pathlib import Path


def total_payload(row):
    sent, received = row.get("orig_bytes"), row.get("resp_bytes")
    if sent is None or received is None:
        return None
    return sent + received


def inbound_payload(row, device_side):
    if device_side == "orig":
        return row.get("resp_bytes")
    if device_side == "resp":
        return row.get("orig_bytes")
    return None


if __name__ == "__main__":
    example = json.loads(Path(__file__).with_name("example.json").read_text())
    assert total_payload(example) == 49200
    assert inbound_payload(example, "orig") == 48000
    assert "service" not in example and example["id.resp_p"] == 443

    # Selected measurements from the public conn.log walkthrough cited in fields.md.
    tcp = dict(orig_bytes=77, resp_bytes=295, orig_ip_bytes=397,
               resp_ip_bytes=511, missed_bytes=0)
    assert total_payload(tcp) == 372
    assert tcp["orig_ip_bytes"] + tcp["resp_ip_bytes"] == 908
    assert inbound_payload(tcp, "orig") == 295
    assert inbound_payload(tcp, "resp") == 77
    assert inbound_payload(tcp, None) is None
    assert tcp.get("local_orig") is None and tcp.get("local_resp") is None
    assert tcp["missed_bytes"] == 0

    # Synthetic variants keep zero and false distinct from absent fields.
    partial = dict(orig_bytes=77, local_orig=False)
    assert partial.get("local_orig") is False
    assert total_payload(partial) is None
    assert inbound_payload(partial, "resp") == 77
    assert inbound_payload(partial, "orig") is None
    assert total_payload(dict(partial, resp_bytes=0)) == 77
    print("372 payload bytes, 908 IP bytes. Direction and missing-value checks passed.")
