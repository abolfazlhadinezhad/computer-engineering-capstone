"""Loopback-only lab viewer. Only a fixed run marker can be written."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import time

HOST = "127.0.0.1:" + os.environ.get("LAB_PORT", "18082")
ROOT = Path("/results")
QUEUE = Path("/queue/run")


def status():
    try:
        info = json.loads((ROOT / "status.json").read_text())
    except FileNotFoundError:
        return {"state": "starting"}
    if time.time() - info["heartbeat"] > 12:
        info["state"] = "offline"
    elif QUEUE.exists():
        info["state"] = "queued"
    return info


class Panel(BaseHTTPRequestHandler):
    def send(self, code, body, mime="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != HOST:
            return self.send_error(403)
        if self.path == "/":
            return self.send(200, Path("/web/index.html").read_bytes(), "text/html")
        if self.path != "/results":
            return self.send_error(404)
        files = sorted(ROOT.glob("[0-9]*.json"), reverse=True)
        data = dict(status(), count=len(files), rows=[
            dict(key=f.stem, record=json.loads(f.read_text())) for f in files[:30]])
        self.send(200, json.dumps(data).encode())

    def do_POST(self):
        if (self.path != "/run" or self.headers.get("Host") != HOST
                or self.headers.get("Origin") != "http://" + HOST
                or self.headers.get("X-Lab") != "repeat"):
            return self.send_error(403)
        if status()["state"] not in ("idle", "failed"):
            return self.send(409, b"{}")
        try:
            QUEUE.touch(exist_ok=False)
        except FileExistsError:
            return self.send(409, b"{}")
        self.send(202, b"{}")


ThreadingHTTPServer(("0.0.0.0", 8080), Panel).serve_forever()
