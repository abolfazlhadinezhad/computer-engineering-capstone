"""Generate two verified loopback captures, then release raw socket access."""
from pathlib import Path
import subprocess
import sys
import tempfile

for case, args in [("marker", []), ("control", ["--control"])]:
    target = Path("/fixtures") / (case + ".pcap")
    if target.exists():
        continue
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([sys.executable, "-B", "/lab/exchange.py", *args],
                       cwd=work, check=True, timeout=15)
        capture = (Path(work) / "local.pcap").read_bytes()
        expected = b"capstone" if case == "marker" else b"notebook"
        if expected * 16 not in capture or b"response" * 128 not in capture:
            raise ValueError("Unexpected loopback data")
        temp = target.with_suffix(".tmp")
        temp.write_bytes(capture)
        temp.replace(target)
        print(case, "ready")
