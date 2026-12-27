"""Check exactly one Zeek record and print only the lab fields."""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
archive = path.resolve() == Path(__file__).with_name("observed.json").resolve()
text = path.read_text()
lines = [text] if archive else text.splitlines()
rows = [json.loads(line) for line in lines if line]
if len(rows) != 1:
    raise ValueError(f"Expected one connection, got {len(rows)}")
record = rows[0]
expected = {
    "id.orig_h": "127.0.0.2", "id.orig_p": 41000,
    "id.resp_h": "127.0.0.1", "id.resp_p": 18080,
    "proto": "tcp", "orig_bytes": 128, "resp_bytes": 1024,
    "conn_state": "SF", "missed_bytes": 0,
}
for key, value in expected.items():
    if record.get(key) != value:
        raise ValueError(f"Mismatch or missing field: {key}")
for key in (("ts", "duration") if archive else ("ts", "uid", "duration")):
    if record.get(key) is None:
        raise ValueError(f"Missing field: {key}")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs/reviews/zeek"))
sys.dont_write_bytecode = True
from verify_fields import total_payload, inbound_payload

if (total_payload(record), inbound_payload(record, "orig"), inbound_payload(record, "resp")) != (1152, 1024, 128):
    raise ValueError("Direction check failed")
print("PASS: one connection, correct endpoints, direction, payload and state")
for key in ("orig_pkts", "resp_pkts", "orig_ip_bytes", "resp_ip_bytes",
            "local_orig", "local_resp", "service", "duration"):
    print(key, record.get(key, "absent"))
