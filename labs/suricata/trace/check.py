"""Reconcile the fixed Lab 01 loopback exchange. No live capture or external input."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import struct
import subprocess

LAB = Path(__file__).resolve().parents[1]
CAPTURE = LAB / "runs/fixtures/marker.pcap"
RULE = LAB.parents[1] / "docs/reviews/suricata/marker.rules"
ZEEK = "zeek/zeek@sha256:3e411089767bdcb3c5e6c07c1326d8bbad95a7a5515c7fc345ca48373ca66366"
SURICATA = "jasonish/suricata@sha256:8265743d05e225ed0a83c9223ec25fb2eeb019098e1f3d0c5d53a1db4d4d3559"


def replay(image, command, capture=CAPTURE):
    args = ["docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp",
            "-w", "/tmp", "--mount", f"type=bind,source={capture},target=/in.pcap,readonly"]
    if image == SURICATA:
        args += ["--user", "suricata", "--mount",
                 f"type=bind,source={RULE},target=/marker.rules,readonly"]
    output = subprocess.check_output(args + ["--entrypoint", "sh", image, "-c", command],
                                     text=True, timeout=60)
    return [json.loads(line) for line in output.splitlines()]


def read_fixture(raw):
    """Lab 01 only: little-endian microsecond Ethernet, IPv4, TCP, no retransmits."""
    assert raw[:4] == bytes.fromhex("d4c3b2a1") and struct.unpack_from("<I", raw, 20)[0] == 1
    pos = 24
    frames = []
    initial = {}
    next_seq = {"C": 0, "S": 0}
    while pos < len(raw):
        sec, usec, length, original = struct.unpack_from("<IIII", raw, pos)
        pos += 16
        frame = raw[pos:pos + length]
        pos += length
        assert len(frame) == length == original and frame[12:14] == b"\x08\x00"
        ip = frame[14:]
        assert ip[0] >> 4 == 4 and ip[9] == 6 and len(ip) == int.from_bytes(ip[2:4], "big")
        tcp = ip[(ip[0] & 15) * 4:]
        src, dst, seq, ack = struct.unpack_from("!HHII", tcp)
        side, peer = {(41000, 18080): ("C", "S"), (18080, 41000): ("S", "C")}[src, dst]
        assert ip[12:20] == (bytes([127, 0, 0, 2, 127, 0, 0, 1]) if side == "C"
                             else bytes([127, 0, 0, 1, 127, 0, 0, 2]))
        flags = tcp[13]
        payload = tcp[(tcp[12] >> 4) * 4:]
        if flags & 2:
            initial[side] = seq
        relative = (seq - initial[side]) % 2**32
        assert relative == next_seq[side], "unexpected order or retransmission"
        reply = None
        if flags & 16:
            reply = (ack - initial[peer]) % 2**32
            assert reply == next_seq[peer], "unexpected acknowledgement"
        next_seq[side] += len(payload) + bool(flags & 2) + bool(flags & 1)
        frames.append(dict(time=sec * 1000000 + usec, side=side, seq=relative, ack=reply,
                           flags=flags, payload=len(payload), data=payload, ip=len(ip), frame=length,
                           marker=side == "C" and payload == b"capstone" * 16,
                           response=side == "S" and payload == b"response" * 128))
    assert next_seq == {"C": 130, "S": 1026}
    return frames


def check():
    raw = CAPTURE.read_bytes()
    frames = read_fixture(raw)
    zeek, = replay(ZEEK, "zeek -C -r /in.pcap LogAscii::use_json=T && cat conn.log")
    rows = replay(SURICATA, "suricata -c /etc/suricata/suricata.yaml -S /marker.rules "
                  "-l /tmp --runmode single -k none -r /in.pcap >&2 && cat eve.json")
    assert CAPTURE.read_bytes() == raw
    alert, = [r for r in rows if r["event_type"] == "alert"]
    final, = [r for r in rows if r["event_type"] == "flow"]
    assert alert["flow_id"] == final["flow_id"] and alert["alert"]["signature_id"] == 1000001
    assert zeek["conn_state"] == "SF" and zeek["missed_bytes"] == 0
    packet = alert["pcap_cnt"]
    marker, = [i for i, f in enumerate(frames, 1) if f["marker"]]
    response, = [i for i, f in enumerate(frames, 1) if f["response"]]
    assert response > marker and alert["direction"] == "to_server"
    assert alert["alert"]["rev"] == 1
    assert [f["flags"] for f in frames[:3]] == [2, 18, 16]
    assert frames[-1]["flags"] == 16 and frames[-2]["flags"] & 1
    assert marker <= packet <= len(frames)
    start = frames[0]["time"]
    assert round(zeek["ts"] * 1e6) == start
    assert abs(zeek["duration"] * 1e6 - (frames[-2]["time"] - start)) < 1
    for stamp, index in [(alert["timestamp"], packet), (final["flow"]["start"], 1),
                         (final["flow"]["end"], len(frames))]:
        assert round(datetime.fromisoformat(stamp).timestamp() * 1e6) == frames[index-1]["time"]
    print("Capture SHA-256", hashlib.sha256(raw).hexdigest())
    print("No.  us  sender  flags  seq  ack  payload  IP  frame")
    for i, f in enumerate(frames, 1):
        print(i, f["time"] - start, f["side"], hex(f["flags"]), f["seq"], f["ack"],
              f["payload"], f["ip"], f["frame"])
    for side, z, s in [("C", "orig", "toserver"), ("S", "resp", "toclient")]:
        group = [f for f in frames if f["side"] == side]
        assert len(group) == zeek[z + "_pkts"]
        for field in ("payload", "ip"):
            key = z + ("_bytes" if field == "payload" else "_ip_bytes")
            assert sum(f[field] for f in group) == zeek[key]
        for record, stop in [(alert, packet), (final, len(frames))]:
            sizes = [f["frame"] for f in frames[:stop] if f["side"] == side]
            assert len(sizes) == record["flow"]["pkts_" + s]
            assert sum(sizes) == record["flow"]["bytes_" + s]
    print("Marker, alert, gap in microseconds:", marker, packet,
          frames[packet-1]["time"] - frames[marker-1]["time"])
    print("Zeek and capture durations in microseconds:", round(zeek["duration"] * 1e6),
          frames[-1]["time"] - start)
    print("Both directions and both snapshots verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check()
