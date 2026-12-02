from __future__ import annotations

import json
import socket
import struct
import threading
import time
import urllib.error
import urllib.request

import pytest

import auger

REAL_NAMESPACE_CHECK = auger._namespace
REAL_NAMESPACE_STATUS = auger.namespace_status


@pytest.fixture
def api(monkeypatch):
    monkeypatch.setattr(auger, "_namespace", lambda ns: None)
    monkeypatch.setattr(
        auger,
        "namespace_status",
        lambda ns, pid: {
            "namespace": ns,
            "project_id": "P-1",
            "name": "sample",
            "status": "open",
            "counts": {
                "decisions": 1,
                "options": 2,
                "escalations": 0,
                "unknowns": 0,
                "domains": 1,
            },
            "confidence": {"min": 0.8, "mean": 0.8, "max": 0.8},
            "pending_memory_warnings": [],
            "thin_decisions": [],
        },
    )
    monkeypatch.setattr(
        auger,
        "embedding_status",
        lambda: {
            "tier": "semantic",
            "healthy": True,
            "provider": "fixture",
            "model": "embed",
        },
    )
    monkeypatch.setattr(auger, "render_dump", lambda *a: "configuration: sample")
    monkeypatch.setattr(auger, "render_export", lambda *a: "export: sample")
    monkeypatch.setattr(
        auger,
        "recall",
        lambda *a, **k: [
            {
                "key": "/auger/P-1/seed",
                "score": 0.9,
                "content": "sample evidence",
                "timestamp": "2026-01-01",
            }
        ],
    )
    monkeypatch.setattr(
        auger,
        "embedding_search",
        lambda *a, **k: {
            "namespace": "sample",
            "query": "sample",
            "limit": 5,
            "project": None,
            "tier": "semantic",
            "embedding_healthy": True,
            "count": 1,
            "results": [
                {
                    "key": "/auger/P-1/seed",
                    "kind": "seed",
                    "decision_id": None,
                    "score": 0.9,
                    "domain": None,
                    "content": "sample",
                    "snippet": "sample",
                    "timestamp": None,
                }
            ],
        },
    )
    monkeypatch.setattr(
        auger,
        "select",
        lambda *a, **k: [
            {
                "id": "V-1",
                "project_id": "P-1",
                "config_summary": "sample",
                "verdict": "good",
                "judged_by": "human",
                "created_at": "2026-01-01",
            }
        ],
    )
    monkeypatch.setattr(auger, "jev", lambda *a, **k: (None, "unreachable"))
    monkeypatch.setattr(auger, "check_verdict", lambda *a: "ALREADY ANSWERED")
    server = auger.APIServer(("127.0.0.1", 0), auger.APIHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)


def request(api, path, data=None):
    req = urllib.request.Request(
        api + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
        method="POST" if data is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as response:
            return (
                response.status,
                response.headers.get_content_type(),
                response.read().decode(),
            )
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get_content_type(), exc.read().decode()


def test_all_eight_contract_operations_return_data(api):
    cases = [
        ("/health", None),
        ("/api/ns/demo/status", None),
        ("/api/ns/demo/dump", None),
        ("/api/ns/demo/export", None),
        ("/api/ns/demo/check", {"question": "sample question"}),
        ("/api/ns/demo/recall?q=sample", None),
        ("/api/ns/demo/embeddings/search?q=sample", None),
        ("/api/ns/demo/verdicts", None),
    ]
    for path, data in cases:
        status, _content_type, body = request(api, path, data)
        assert status == 200, (path, body)
        assert body, (path, body)
        if path != "/health":
            assert "sample" in body, (path, body)
    check = json.loads(
        request(api, "/api/ns/demo/check", {"question": "sample question"})[2]
    )
    assert check["verdict"] == "UNKNOWN" and check["jev_used"] is False


def test_specs_route_serves_active_blocks_without_project_lookup(api, monkeypatch):
    monkeypatch.setattr(
        auger,
        "spec_http_payload",
        lambda block_id=None: {
            "root": "specs",
            "count": 1,
            "blocks": [
                {
                    "id": "SPEC-1",
                    "kind": "requirement",
                    "status": "active",
                    "text": "build it",
                }
            ],
        },
    )
    status, content_type, body = request(api, "/api/ns/demo/specs")
    assert status == 200 and content_type == "application/json"
    assert json.loads(body)["blocks"][0]["id"] == "SPEC-1"


def test_spec_http_payload_exposes_the_shipped_active_corpus():
    payload = auger.spec_http_payload()
    assert payload["count"] == len(payload["blocks"]) > 0
    assert all(
        block["status"] == "active" and block["text"] for block in payload["blocks"]
    )


def test_check_returns_bounded_unknown_when_retrieval_times_out(api, monkeypatch):
    monkeypatch.setattr(
        auger,
        "recall",
        lambda *a, **k: (_ for _ in ()).throw(auger.SubstrateError("timed out")),
    )
    status, _content_type, body = request(
        api, "/api/ns/demo/check", {"question": "sample question"}
    )
    payload = json.loads(body)
    assert status == 200
    assert payload["verdict"] == "UNKNOWN" and payload["jev_used"] is False


def test_check_cost_matches_string_schema(api, monkeypatch):
    monkeypatch.setattr(
        auger,
        "jev",
        lambda *a, **k: (
            {"answers": {"already_answered": {"noul": 0.5}}, "usage": {"cost": 0.012}},
            None,
        ),
    )
    status, _content_type, body = request(
        api, "/api/ns/demo/check", {"question": "sample question"}
    )
    payload = json.loads(body)
    assert status == 200
    assert payload["jev_cost"] == "0.012"
    assert isinstance(payload["jev_cost"], str)


def test_unknown_namespace_is_typed_404(api, monkeypatch):
    monkeypatch.setattr(auger, "_namespace", REAL_NAMESPACE_CHECK)
    monkeypatch.setattr(
        auger,
        "select",
        lambda *a, **k: (_ for _ in ()).throw(
            SystemExit("namespace 'missing' does not exist — run: auger init first")
        ),
    )
    # AUG-216: the gate now asks the registry before repeating a TABLE 404 as a namespace claim.
    # A namespace the registry does NOT list keeps the typed "does not exist" refusal — and the
    # registry stand-in keeps this case hermetic instead of reaching for a real substrate.
    monkeypatch.setattr(
        auger,
        "db",
        lambda *a, **k: (200, {"namespaces": [{"name": "demo"}]}, {}),
    )
    status, content_type, body = request(api, "/api/ns/missing/status")
    assert (status, content_type) == (404, "application/json")
    assert "does not exist" in json.loads(body)["error"]


# ---------------------------------------------------------------- AUG-216: the two wrong 404s
# Dogfood run 20 (2026-11-29) measured `/recall` answering twice for ONE namespace that
# `GET /api/namespaces` lists: "does not exist" with the project table undeclared, then
# "unknown namespace 'auger'" once it was declared and merely empty. Both arms below run the
# REAL `_namespace` gate through the REAL HTTP server, so the body a caller sees is asserted
# end to end, not just the exception the helper raises.


def _aug216_registry_lists_auger(*_a, **_k):
    """A `db` stand-in: the registry lists the namespace the dogfood run measured."""
    return 200, {"namespaces": [{"name": "auger", "path": "/tmp/namespaces/auger"}]}, {}


def test_aug216_a_tableless_namespace_is_not_a_missing_namespace(api, monkeypatch):
    """AC1 over HTTP: listed in the registry, no declared tables — name the state, not absence."""
    monkeypatch.setattr(auger, "_namespace", REAL_NAMESPACE_CHECK)
    monkeypatch.setattr(auger, "db", _aug216_registry_lists_auger)
    monkeypatch.setattr(
        auger,
        "select",
        lambda *a, **k: (_ for _ in ()).throw(
            SystemExit("namespace 'auger' does not exist — run: auger init first")
        ),
    )
    status, content_type, body = request(api, "/api/ns/auger/recall?q=corpus")
    assert (status, content_type) == (404, "application/json"), body
    message = json.loads(body)["error"]
    assert "declared" in message and "auger init" in message, message
    assert "does not exist" not in message, message


def test_aug216_a_declared_empty_project_quotes_the_cli_start_remedy(api, monkeypatch):
    """AC2 over HTTP: declared project table, zero rows — the CLI's own "no project row"."""
    monkeypatch.setattr(auger, "_namespace", REAL_NAMESPACE_CHECK)
    monkeypatch.setattr(auger, "select", lambda *a, **k: [])
    status, content_type, body = request(api, "/api/ns/auger/recall?q=corpus")
    assert (status, content_type) == (404, "application/json"), body
    message = json.loads(body)["error"]
    assert "no project row — run: auger start --seed-file <f> [--name N]" in message, (
        message
    )
    assert "unknown namespace" not in message, message


def test_aug216_the_check_route_shares_the_gate(api, monkeypatch):
    """The gate is shared: POST /check answers the same declared-but-empty state, not a 500."""
    monkeypatch.setattr(auger, "_namespace", REAL_NAMESPACE_CHECK)
    monkeypatch.setattr(auger, "select", lambda *a, **k: [])
    status, _content_type, body = request(
        api, "/api/ns/auger/check", {"question": "sample question"}
    )
    assert status == 404, body
    assert "no project row" in json.loads(body)["error"], body


def test_unreachable_substrate_fails_closed(api, monkeypatch):
    monkeypatch.setattr(
        auger,
        "namespace_status",
        lambda *a: (_ for _ in ()).throw(RuntimeError("offline")),
    )
    status, content_type, body = request(api, "/api/ns/demo/status")
    assert status in (502, 503) and content_type == "application/json"
    assert "error" in json.loads(body)


def test_status_answers_an_unreachable_substrate_as_502_not_404(api, monkeypatch):
    """AUG-101: a dead store is not a missing namespace.

    `namespace_status` turns `_project`'s SystemExit into 404 — "run: `auger init` first".
    `SubstrateError` ("the store could not be asked") is a SystemExit SUBCLASS, so without its own
    branch the API answered 404 to a caller whose namespace is perfectly fine while the substrate
    is DOWN: the error-shape-dependent contract the row is about, on the HTTP surface. 502 is the
    code this route's own OpenAPI entry documents for a substrate failure.
    """
    monkeypatch.setattr(auger, "namespace_status", REAL_NAMESPACE_STATUS)
    monkeypatch.setattr(
        auger,
        "select",
        lambda *a, **k: (_ for _ in ()).throw(
            auger.substrate_read_failure(
                "demo", "select project", 0, {"error": "transport: connection refused"}
            )
        ),
    )
    status, content_type, body = request(api, "/api/ns/demo/status")
    assert (status, content_type) == (502, "application/json"), body
    assert auger.FAIL_CLOSED_SENTENCE in json.loads(body)["error"], body
    assert "auger init" not in body, body


def test_bind_conflict_fails_loudly_with_address():
    with socket.socket() as occupied:
        occupied.bind(("127.0.0.1", 0))
        host, port = occupied.getsockname()
        with pytest.raises(SystemExit, match=rf"cannot bind {host}:{port}"):
            auger.serve(host, port)


# ---------------------------------------------------------------- AUG-212: a mid-response hang-up is silent
# A client that aborts during the response write must leave NO phantom 5xx access-log
# line and NO traceback: a fallback status written to the socket the peer already
# closed is a line nobody received, and a chained traceback for a peer who is gone is
# noise, not a failure. Both harnesses block the route's substrate call on an Event, so
# the server's write is guaranteed to happen only AFTER the client has aborted with a
# TCP RST (SO_LINGER 0) — no timing race in the assertion.


def _rst_abort(request_line: bytes, settle: float = 0.0):
    """Return a function that connects, sends `request_line`, and aborts with an RST.

    `settle` waits AFTER the reset (and before releasing the route) so the RST is certainly
    queued on the server's descriptor when the route's fallback is decided — an error-route
    probe cannot lean on a write ever touching the socket, so it cannot lean on that either.
    """

    def connect(port: int, entered: threading.Event, release: threading.Event):
        conn = socket.create_connection(("127.0.0.1", port), timeout=5)
        conn.sendall(request_line)
        assert entered.wait(5), "server never entered the route"
        conn.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        conn.close()  # SO_LINGER 0 forces an RST: the peer's next write/read fails
        if settle:
            time.sleep(settle)
        release.set()

    return connect


def _assert_no_phantom_5xx_no_traceback(capsys):
    err = capsys.readouterr().err
    assert "Traceback" not in err, err
    assert '" 502 ' not in err and '" 500 ' not in err and '" 503 ' not in err, err


def test_api_client_hangup_mid_response_is_silent(capsys, monkeypatch):
    """AUG-212 (api surface): a hang-up during the /status write is fully silent."""
    monkeypatch.setattr(auger, "_namespace", lambda ns: None)
    entered, release = threading.Event(), threading.Event()

    def blocking_status(ns, pid=None):
        entered.set()
        release.wait(5)
        return {"namespace": ns}

    monkeypatch.setattr(auger, "namespace_status", blocking_status)
    server = auger.APIServer(("127.0.0.1", 0), auger.APIHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        connect = _rst_abort(b"GET /api/ns/demo/status HTTP/1.1\r\nHost: x\r\n\r\n")
        connect(server.server_address[1], entered, release)
        time.sleep(0.5)  # let the request thread hit the closed socket and settle
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    _assert_no_phantom_5xx_no_traceback(capsys)


def test_serve_client_hangup_mid_response_is_silent(capsys, monkeypatch):
    """AUG-212 (serve surface): the embeddings route answers a hang-up in silence."""
    monkeypatch.setattr(
        auger,
        "embedding_status",
        lambda: {
            "tier": "semantic",
            "healthy": True,
            "provider": "fixture",
            "model": "e",
        },
    )
    entered, release = threading.Event(), threading.Event()

    def blocking_search(ns, q, limit, project_id=None):
        entered.set()
        release.wait(5)
        return {"namespace": ns, "count": 0, "results": []}

    monkeypatch.setattr(auger, "embedding_search", blocking_search)
    server = auger.EmbeddingsHTTPServer(
        ("127.0.0.1", 0), auger.EmbeddingsHTTPHandler, namespace="demo"
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        connect = _rst_abort(
            b"GET /api/ns/demo/embeddings/search?q=x HTTP/1.1\r\nHost: x\r\n\r\n"
        )
        connect(server.server_address[1], entered, release)
        time.sleep(0.5)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    _assert_no_phantom_5xx_no_traceback(capsys)


# ---------------------------------------------------------------- AUG-213: an ERROR decided after a hang-up
# AUG-212 silenced the response WRITE. It could not silence the access LINE: `send_response()`
# logs the request line BEFORE the first byte is written, so a route that decides on a 5xx while
# the peer is already gone still printed `... 502 -` — a line for a response nobody received
# (judge 81142e51 proved it on both surfaces). These arms block the ERROR route's own read on an
# Event, RST the client, and only THEN let the route fail, so the fallback status is decided
# strictly after the hang-up. The `_assert_no_phantom_5xx_no_traceback` harness is unchanged: a
# phantom 5xx line or a traceback still fails these.


class RegressionError(RuntimeError):
    """An unrelated handler failure — it must stay LOUD (AUG-213's no-over-silencing arm)."""


class _RegressionRaisingHandler(auger.APIHandler):
    """A handler whose route throws something that is not a hang-up, before any translation."""

    def do_GET(self):
        raise RegressionError("an unrelated handler failure, not a hang-up")


def _health_fixture() -> dict:
    return {
        "tier": "semantic",
        "healthy": True,
        "provider": "fixture",
        "model": "e",
    }


def _connected_request(port: int, request_line: bytes) -> tuple[int, bytes]:
    """A client that STAYS: send, read the whole response, return (status, body)."""
    with socket.create_connection(("127.0.0.1", port), timeout=5) as conn:
        conn.sendall(request_line)
        chunks = []
        while True:
            chunk = conn.recv(65536)
            if not chunk:
                break
            chunks.append(chunk)
    head, _, body = b"".join(chunks).partition(b"\r\n\r\n")
    return int(head.split(b" ")[1]), body


def test_serve_error_route_hangup_emits_no_phantom_5xx(capsys, monkeypatch):
    """AUG-213 (serve surface): the SubstrateError -> 502 fallback is neither written nor logged
    once the peer has reset, and no traceback is chained behind it."""
    monkeypatch.setattr(auger, "embedding_status", _health_fixture)
    entered, release = threading.Event(), threading.Event()

    def failing_search(ns, q, limit, project_id=None):
        entered.set()
        release.wait(5)
        # The route's own fast refusal: a store that did not answer.
        raise auger.substrate_read_failure(
            ns,
            "substrate read",
            0,
            {"error": "transport: the probe sink stopped answering"},
        )

    monkeypatch.setattr(auger, "embedding_search", failing_search)
    server = auger.EmbeddingsHTTPServer(
        ("127.0.0.1", 0), auger.EmbeddingsHTTPHandler, namespace="demo"
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        connect = _rst_abort(
            b"GET /api/ns/demo/embeddings/search?q=x HTTP/1.1\r\nHost: x\r\n\r\n",
            settle=0.1,
        )
        connect(server.server_address[1], entered, release)
        time.sleep(0.5)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    _assert_no_phantom_5xx_no_traceback(capsys)


def test_api_error_route_hangup_emits_no_phantom_5xx(capsys, monkeypatch):
    """AUG-213 (api surface, do_GET): the 502 the /status route decides on is not written after
    the peer has reset — no phantom line, no traceback."""
    monkeypatch.setattr(auger, "_namespace", lambda ns: None)
    entered, release = threading.Event(), threading.Event()

    def failing_status(ns, pid=None):
        entered.set()
        release.wait(5)
        # What `namespace_status` raises when its project read cannot be answered (AUG-101).
        raise auger.APIError(
            502, "substrate read failed: the probe sink stopped answering"
        )

    monkeypatch.setattr(auger, "namespace_status", failing_status)
    server = auger.APIServer(("127.0.0.1", 0), auger.APIHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        connect = _rst_abort(
            b"GET /api/ns/demo/status HTTP/1.1\r\nHost: x\r\n\r\n", settle=0.1
        )
        connect(server.server_address[1], entered, release)
        time.sleep(0.5)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    _assert_no_phantom_5xx_no_traceback(capsys)


def test_api_post_error_route_hangup_emits_no_phantom_5xx(capsys, monkeypatch):
    """AUG-213 (api surface, do_POST): the check route's 503 fallback is silent after a reset."""
    entered, release = threading.Event(), threading.Event()

    def failing_gate(ns):
        entered.set()
        release.wait(5)
        raise auger.substrate_read_failure(
            ns,
            "select project",
            0,
            {"error": "transport: the probe sink stopped answering"},
        )

    monkeypatch.setattr(auger, "_namespace", failing_gate)
    server = auger.APIServer(("127.0.0.1", 0), auger.APIHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        connect = _rst_abort(
            b"POST /api/ns/demo/check HTTP/1.1\r\nHost: x\r\nContent-Length: 2\r\n\r\n{}",
            settle=0.1,
        )
        connect(server.server_address[1], entered, release)
        time.sleep(0.5)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    _assert_no_phantom_5xx_no_traceback(capsys)


def test_serve_error_route_connected_client_still_gets_its_502(capsys, monkeypatch):
    """AUG-213 AC3 (serve surface): a client that is STILL THERE gets its 502 and its line —
    the fix suppresses a phantom, it does not swallow SubstrateError."""
    monkeypatch.setattr(auger, "embedding_status", _health_fixture)

    def failing_search(ns, q, limit, project_id=None):
        raise auger.substrate_read_failure(
            ns,
            "substrate read",
            0,
            {"error": "transport: the probe sink stopped answering"},
        )

    monkeypatch.setattr(auger, "embedding_search", failing_search)
    server = auger.EmbeddingsHTTPServer(
        ("127.0.0.1", 0), auger.EmbeddingsHTTPHandler, namespace="demo"
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        status, body = _connected_request(
            server.server_address[1],
            b"GET /api/ns/demo/embeddings/search?q=x HTTP/1.1\r\nHost: x\r\n"
            b"Connection: close\r\n\r\n",
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    assert status == 502, (status, body)
    assert auger.FAIL_CLOSED_SENTENCE in body.decode(), body
    assert '" 502 ' in capsys.readouterr().err


def test_api_error_route_connected_client_still_gets_its_502(capsys, monkeypatch):
    """AUG-213 AC3 (api surface): the same, on the read-first API."""
    monkeypatch.setattr(auger, "_namespace", lambda ns: None)

    def failing_status(ns, pid=None):
        raise auger.APIError(
            502, "substrate read failed: the probe sink stopped answering"
        )

    monkeypatch.setattr(auger, "namespace_status", failing_status)
    server = auger.APIServer(("127.0.0.1", 0), auger.APIHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        status, body = _connected_request(
            server.server_address[1],
            b"GET /api/ns/demo/status HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    assert status == 502, (status, body)
    assert "probe sink stopped answering" in body.decode(), body
    assert '" 502 ' in capsys.readouterr().err


def test_an_unrelated_handler_exception_is_still_loud(capsys):
    """AUG-213 AC3: a failure that is NOT a hang-up still reaches socketserver's loud default.

    The suppression must be narrow: `_QuietPeerHangupServer.handle_error` swallows exactly
    BrokenPipe/ConnectionReset, and this pins that anything else still prints its traceback.
    """
    server = auger.APIServer(("127.0.0.1", 0), _RegressionRaisingHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with socket.create_connection(
            ("127.0.0.1", server.server_address[1]), timeout=5
        ) as conn:
            conn.sendall(b"GET /api/ns/demo/status HTTP/1.1\r\nHost: x\r\n\r\n")
            conn.recv(1024)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
    err = capsys.readouterr().err
    assert "Exception occurred during processing of request" in err, err
    assert "RegressionError" in err, err
