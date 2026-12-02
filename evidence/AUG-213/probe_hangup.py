#!/usr/bin/env python3
"""AUG-213 probe: after the client hangs up, does an ERROR path still answer it?

The defect: `send_response()` prints the access line BEFORE it writes a byte, so a route
whose substrate call fails while the peer is already gone still logs `... 5xx -` — a
response nobody received (the phantom). AUG-212 only silenced the traceback and the
success path.

Why this probe is timing-safe: the peer is not a timer. auger is pointed at a SINK
substrate this script runs. The sink's receipt of the route's substrate read IS route
entry — the route cannot be anywhere else — so the RST is sent strictly after the route
was entered, and the sink answers only after the RST, so the fallback write is strictly
after the hang-up. No sleeps, no races.

    python evidence/AUG-213/probe_hangup.py --surface serve --expect phantom|silent
    python evidence/AUG-213/probe_hangup.py --surface api   --expect phantom|silent

Exit 0 when the observed log matches --expect, 1 otherwise.
"""

from __future__ import annotations

import argparse
import os
import re
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
#: Which auger to run. Defaults to this worktree; point it at a base checkout to re-record the
#: pre-fix arm of the same probe (AUG-213's red proof).
AUGER = REPO / "auger.py"

#: serve (`EmbeddingsHTTPHandler`): the embeddings route resolves its namespace through the
#: substrate, so an unknown namespace is a SubstrateError -> 502 fallback.
SERVE_ROUTE = "/api/ns/auger-cos-probe-nonexistent/embeddings/search?q=phantom&limit=1"
#: api (`APIHandler.do_GET`): the status route reads the project row through the substrate.
API_ROUTE = "/api/ns/auger-cos-probe-nonexistent/status"

PHANTOM_LINE = re.compile(r'"\s*5\d\d\s+-?\s*$')


class Sink(BaseHTTPRequestHandler):
    """A substrate that answers /health, then stalls the route's read on demand."""

    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # quiet: this is not the log under test
        pass

    def _answer(self, status: int, raw: bytes):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.startswith("/health"):
            return self._answer(
                200,
                b'{"status":"ok","embedding":{"healthy":true,'
                b'"provider":"probe","model":"probe"}}',
            )
        if self.server.prime:
            # `auger api`'s /status route asks the project table twice: once in the
            # namespace gate, once for the project row the route hangs its reads on. The
            # gate must PASS so the SECOND read is the one that fails — that is the route's
            # own 502 (SubstrateError -> APIError(502)), not a 503 from the gate.
            self.server.prime -= 1
            return self._answer(200, b'[{"id":"probe-1"}]')
        # THE ROUTE IS ENTERED: announce it and hold until the client has hung up.
        self.server.entered.set()
        self.server.release.wait(20)
        # Transport death: the store stops answering instead of refusing. `db` reports st==0,
        # the route raises SubstrateError, and the handler takes its fast 5xx fallback — the
        # exact arm this row is about (both surfaces answer 502).
        self.close_connection = True
        try:
            self.connection.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.connection.close()


def start_sink(prime: int = 0) -> tuple[ThreadingHTTPServer, threading.Event, threading.Event]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Sink)
    server.daemon_threads = True
    server.entered = threading.Event()
    server.release = threading.Event()
    server.prime = prime
    # The held request is closed under the handler's feet on purpose; that is the probe,
    # not a failure of the sink.
    server.handle_error = lambda request, client_address: None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.entered, server.release


def one_attempt(surface: str, sink, entered, release, hangup: str = "rst") -> list[str]:
    sink_port = sink.server_address[1]
    log = Path(tempfile.mkstemp(prefix=f"auger-213-{surface}-", suffix=".log")[1])
    env = dict(os.environ, DUCKBRAIN_URL=f"http://127.0.0.1:{sink_port}")
    port = 0
    # The server's whole output IS the evidence under test, so it is captured verbatim to
    # the log file; the banner (which names the ephemeral port) is read back from it.
    # `--port 0` binds an ephemeral port; a fixed port would collide across attempts.
    with open(log, "w", encoding="utf-8") as log_fh:
        proc = subprocess.Popen(
            [sys.executable, str(AUGER), surface, "--port", "0"],
            cwd=str(AUGER.parent),
            env=env,
            stdout=log_fh,
            stderr=subprocess.STDOUT,
        )
        return _attempt(proc, log, surface, entered, release, hangup)


def _attempt(proc, log: Path, surface: str, entered, release, hangup: str = "rst") -> list[str]:
    """Enter the error route, hang up mid-read, then let the substrate fail. Return the log."""
    port = 0
    try:
        deadline = time.time() + 20
        while time.time() < deadline and not port:
            m = re.search(
                r"http://127\.0\.0\.1:(\d{4,5})",
                log.read_text(errors="replace"),
            )
            if m:
                port = int(m.group(1))
                break
            if proc.poll() is not None:
                raise SystemExit(
                    f"`auger {surface}` exited rc={proc.returncode}:\n"
                    f"{log.read_text(errors='replace')}"
                )
            time.sleep(0.05)
        if not port:
            raise SystemExit(
                f"no banner/port from `auger {surface}`:\n"
                f"{log.read_text(errors='replace')}"
            )

        route = SERVE_ROUTE if surface == "serve" else API_ROUTE
        request = f"GET {route} HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"

        entered.clear()
        release.clear()
        conn = socket.create_connection(("127.0.0.1", port), timeout=5)
        conn.sendall(request.encode())
        if not entered.wait(10):
            raise SystemExit("the route never reached the substrate: not a route-entry probe")

        # The route is INSIDE its substrate read. Hang up for real, two shapes:
        #   rst — SO_LINGER 0 forces an RST (the AC1 shape, and what `curl -m` costs at abort);
        #   fin — an ordinary close(): the peer half-closes, the descriptor reads EOF.
        if hangup == "rst":
            conn.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        conn.close()
        release.set()  # the substrate now fails the read -> the handler's 5xx fallback

        # Let the server finish the request thread and flush its access line.
        deadline = time.time() + 15
        while time.time() < deadline:
            if PHANTOM_LINE.search(log.read_text(errors="replace")):
                break
            if proc.poll() is not None:
                break
            time.sleep(0.1)
        time.sleep(0.5)  # a late line cannot hide behind the read above
        return [ln for ln in log.read_text(errors="replace").splitlines() if ln.strip()]
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--surface", choices=["serve", "api"], required=True)
    ap.add_argument("--expect", choices=["phantom", "silent"], required=True)
    ap.add_argument("--log", help="also write the server's raw log here")
    ap.add_argument(
        "--auger",
        help="the auger.py to run (default: this worktree's; point at a base checkout for RED)",
    )
    ap.add_argument(
        "--hangup",
        choices=["rst", "fin"],
        default="rst",
        help="rst: SO_LINGER 0 (the AC1 shape); fin: an ordinary close()/half-close",
    )
    args = ap.parse_args()

    if args.auger:
        global AUGER
        AUGER = Path(args.auger).resolve()

    sink, entered, release = start_sink(prime=1 if args.surface == "api" else 0)
    try:
        lines = one_attempt(args.surface, sink, entered, release, args.hangup)
    finally:
        sink.shutdown()
        sink.server_close()

    if args.log:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        Path(args.log).write_text("\n".join(lines) + "\n")

    phantom = [ln for ln in lines if PHANTOM_LINE.search(ln)]
    print(f"--- auger {args.surface}: server log ({len(lines)} line(s)) ---")
    for ln in lines:
        print(ln)
    print(f"--- phantom 5xx access lines: {len(phantom)} ---")
    for ln in phantom:
        print(ln)

    observed = "phantom" if phantom else "silent"
    print(f"observed={observed} expected={args.expect}")
    return 0 if observed == args.expect else 1


if __name__ == "__main__":
    raise SystemExit(main())
