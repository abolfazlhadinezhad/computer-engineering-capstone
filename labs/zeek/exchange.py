"""One fixed loopback exchange inside a disposable, network-disabled container."""
import socket
import struct
import sys
import fcntl
from pathlib import Path

client = ("127.0.0.2", 41000)
server = ("127.0.0.1", 18080)
request = (b"notebook" if sys.argv[1:] == ["--control"] else b"capstone") * 16
if sys.argv[1:] in (["--single-marker"], ["--split-marker"]):
    request = b"capstone" + b"." * 120
elif sys.argv[1:] in (["--single-control"], ["--split-control"]):
    request = b"notebook" + b"." * 120
reply = b"response" * 128
if set(name for _, name in socket.if_nameindex()) != {"lo"}:
    raise RuntimeError("Run only inside the isolated lab container")

with socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(0x0800)) as capture:
    capture.bind(("lo", 0x0800))
    capture.settimeout(0.3)
    with socket.socket() as listener, socket.socket() as sender:
        for sock in (listener, sender):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.settimeout(3)
        sender.settimeout(3)
        listener.bind(server)
        listener.listen(1)
        sender.bind(client)
        sender.connect(server)
        peer, address = listener.accept()
        with peer:
            peer.settimeout(3)
            split = sys.argv[1:] in (["--split-marker"], ["--split-control"])
            parts = (request[:3], request[3:]) if split else (request,)
            data = b""
            for part in parts:
                sender.sendall(part)
                data += peer.recv(len(part), socket.MSG_WAITALL)
            assert address == client and data == request
            peer.sendall(reply)
            result = sender.recv(len(reply), socket.MSG_WAITALL)
            assert result == reply
            sender.shutdown(socket.SHUT_WR)
            assert peer.recv(1) == b""
        assert sender.recv(1) == b""
    print("Application verified", len(data), "request bytes and", len(result), "response bytes")
    count = 0
    with Path("local.pcap").open("xb") as out:
        out.write(struct.pack("<IHHIIII", 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1))
        while True:
            try:
                frame, meta = capture.recvfrom(65535)
            except TimeoutError:
                break
            if meta[2] == socket.PACKET_OUTGOING or frame[23] != 6:
                continue
            offset = 14 + (frame[14] & 15) * 4
            ports = struct.unpack_from("!HH", frame, offset)
            if set(ports) != {client[1], server[1]}:
                continue
            stamp = fcntl.ioctl(capture, 0x8906, bytes(16))  # Linux SIOCGSTAMP
            sec, usec = struct.unpack("ll", stamp)
            out.write(struct.pack("<IIII", sec, usec, len(frame), len(frame)))
            out.write(frame)
            count += 1
    print("Frames written", count)
