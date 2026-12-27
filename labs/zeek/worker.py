"""Run a fixed local exercise on request. No user-supplied commands or captures."""
import json
from pathlib import Path
import subprocess
import time

public = Path("/data/public")
public.mkdir(exist_ok=True)
request = Path("/queue/run")
version = subprocess.check_output(["zeek", "--version"], text=True).strip()
print(version, "ready for loopback experiments")


def publish(name, result):
    tmp = public / (name + ".tmp")
    tmp.write_text(json.dumps(result))
    tmp.replace(public / name)


def run():
    work = Path("/data") / str(time.time_ns())
    work.mkdir()
    print("Starting", work.name)
    for command in [
        ["python3", "/lab/exchange.py"],
        ["zeek", "-C", "-r", "local.pcap", "LogAscii::use_json=T"],
        ["python3", "/labs/zeek/verify.py", "conn.log"],
    ]:
        subprocess.run(command, cwd=work, timeout=30, check=True)
    record = json.loads((work / "conn.log").read_text())
    publish(work.name + ".json", record)
    print("Verified", work.name)


state = "idle"
first = not any(public.glob("[0-9]*.json"))
while True:
    publish("status.json", dict(state=state, version=version, heartbeat=time.time()))
    if first or request.exists():
        first = False
        publish("status.json", dict(state="running", version=version, heartbeat=time.time()))
        request.unlink(missing_ok=True)
        try:
            run()
            state = "idle"
        except Exception as exc:
            print("Experiment failed", exc)
            state = "failed"
    time.sleep(2)
