# AUG-213 — an error AFTER a client hang-up must not emit a phantom 5xx

Row: AUG-213 (auger). Judge that found it incomplete: 81142e51 (2026-11-26).
Fix commit: **8b42c86** (`fix(auger): AUG-213 — an error decided after a client hang-up is never answered`)
Branch: `wt/AUG-213` (worktree `/home/kara/worktrees/auger-AUG-213`, base `c0b703c`). Not pushed.
Evidence commit: see `git log -- evidence/AUG-213` (this file's own commit).

## The defect, precisely

AUG-212 (`5a83e38`) added `except (BrokenPipeError, ConnectionResetError): return` to both
handlers and a `_QuietPeerHangupServer.handle_error` that swallows the same two exceptions.
That removed the traceback and the *success*-path phantom — and it could never remove the
phantom *access line*, because `BaseHTTPRequestHandler.send_response()` calls `log_request()`
**before** it writes a byte. The write failure comes too late: the line is already printed.

So the shape that survived is exactly the error route:

    route entered -> client resets -> substrate read fails -> handler's 5xx fallback
    -> send_response() prints "GET ... 502 -" -> the write goes to a dead socket (or into a
    kernel buffer nobody will read) -> the line names a response nobody received.

Judge 81142e51 was right, and the row's own foreman probe reproduced it three times on
`auger serve`. Both surfaces share the shape (`_send_json` on `EmbeddingsHTTPHandler`,
`_send` on `APIHandler`).

## Fix (auger.py only, plus tests)

| site | what it does |
|---|---|
| `auger.py:1929` `_peer_gone(conn)` | Asks the socket instead of guessing: a reset parks `SO_ERROR` and leaves the descriptor readable; `select(..., 0)` + `recv(1, MSG_PEEK)` then returns EOF (`b""`) or raises `ECONNRESET`. Pending **bytes** are a live peer (a pipelined request) and are never consumed. A live idle peer is not readable and costs one zero-timeout `select`. |
| `auger.py:1955` `class _NoPhantomResponse` | Mixed into both handlers. `_peer_gone_before_response()` (line 1980) drops the fallback status **before it is composed**; `log_request` (line 1973) checks again at the exact point the access line is printed, closing the compose→print gap. |
| `auger.py:1991` `class EmbeddingsHTTPHandler(_NoPhantomResponse, BaseHTTPRequestHandler)` | `auger serve`. Guard added at `_send_json` (line 2107). |
| `auger.py:7922` `class APIHandler(_NoPhantomResponse, BaseHTTPRequestHandler)` | `auger api`, `do_GET` **and** `do_POST` (both go through `_send`, guard at line 7929). |
| `auger.py:57` / `auger.py:813` | The stdlib `select` module is imported as `_select_poll`: this module's own `select()` (the declared-table reader) owns the module-scope name. The `select()` docstring says so at the definition. |

No behaviour change for a client that is still there: `_peer_gone` is False, both hooks
defer, the route answers with its real status. Nothing else in the request path changed.

### Why these two check points and not one

* Before composing: the decision to *answer* is where a phantom is cheapest to drop — no
  status is built, no body is serialised, nothing is written.
* In `log_request`: the line is printed by `send_response`, one call before the write, so a
  peer that resets in that window would still leak a line. The second check is what makes the
  claim "never logged when the peer is gone" true at the print site rather than only at the
  write site.

## AC1 — reproduction (definitive, timing-safe)

`evidence/AUG-213/probe_hangup.py` (+ `record_red_proof.sh`). The probe does **not** use a
timer: it starts `auger serve` / `auger api` pointed at a **sink substrate** it runs itself.
The sink's receipt of the route's substrate read *is* route entry (the route cannot be
anywhere else), so the hang-up is sent strictly after entry, and the sink stops answering
strictly after the hang-up — the fallback write is after the disconnect by construction.

Recorded verbatim in `evidence/AUG-213/red-proof.txt` (base `c0b703c`, same probe, `--auger`):

    RED   serve  hangup=rst  "GET /api/ns/auger-cos-probe-nonexistent/embeddings/search?q=phantom&limit=1 HTTP/1.1" 502 -
    RED   api    hangup=rst  "GET /api/ns/auger-cos-probe-nonexistent/status HTTP/1.1" 502 -
    RED   serve  hangup=fin  ... 502 -      (ordinary close(): EOF, not RST)
    RED   api    hangup=fin  ... 502 -

    GREEN serve/api, both hang-up shapes: 0 phantom 5xx access lines, 0 tracebacks.

AC1's FAILIF ("no such line even before the fix") does not fire: four phantoms, both
surfaces, both hang-up shapes.

Note on the obvious-looking probe: `curl -m 0.5` is **not** a sound falsifier here. Measured
on this host against the live substrate, both error routes answer in ~7 ms, so the timeout
cannot land its RST inside the route — the line it leaves is a *real* delivered response, not
a phantom. A timeout-based probe can only ever show a line; it cannot prove the peer had gone
before the fallback write. `red-proof.txt` records those measurements and the reasoning.

## AC2 — post-change, both surfaces

Live CLI processes (`auger serve`, `auger api`), error routes, RST and FIN:

* `serve` `/api/ns/<nonexistent>/embeddings/search` → SubstrateError → 502 fallback: silent.
* `api` `/api/ns/<nonexistent>/status` (gate primed so the *route's own* project read fails →
  `APIError(502)`, not a 503 from the gate): silent.
* Zero `5xx` access lines, zero tracebacks, in both runs.

## AC3 — no over-silencing

* CONNECTED client, live substrate (`evidence/AUG-213/ac3_connected_probe.sh`):
  `serve` → **502** with `a failed read is NOT an empty store`; `api` → **404**
  `namespace '...' does not exist`; `/health` → 200 on both; access lines present.
  SubstrateError is not swallowed for a client that is still there.
* Connected-client arms pinned as tests (`test_*_error_route_connected_client_still_gets_its_502`).
* Unrelated exceptions still reach socketserver's loud default:
  `test_an_unrelated_handler_exception_is_still_loud` raises `RegressionError` from a handler
  and asserts `Exception occurred during processing of request` + `RegressionError` in stderr.
  `_QuietPeerHangupServer.handle_error` still swallows exactly BrokenPipe/ConnectionReset.

## AC4 — regression test

`tests/test_api_service.py` (already in the gate's pytest arm, `tests/gate.sh:273`):

* `test_serve_error_route_hangup_emits_no_phantom_5xx` (line 483)
* `test_api_error_route_hangup_emits_no_phantom_5xx` (line 520) — `do_GET`
* `test_api_post_error_route_hangup_emits_no_phantom_5xx` (line 551) — `do_POST`
* `test_serve_error_route_connected_client_still_gets_its_502` (line 583)
* `test_api_error_route_connected_client_still_gets_its_502` (line 617)
* `test_an_unrelated_handler_exception_is_still_loud` (line 644)

Each hang-up arm reuses the existing `_assert_no_phantom_5xx_no_traceback` harness: it blocks
the ERROR route on an `Event`, sets `SO_LINGER 0` and closes (RST), settles 100 ms, and only
then releases the route to fail.

Collection by the gate's arm:

    $ pytest tests/test_api_service.py -k 'error_route_hangup or unrelated_handler or connected_client' --collect-only -q
    tests/test_api_service.py::test_serve_error_route_hangup_emits_no_phantom_5xx
    tests/test_api_service.py::test_api_error_route_hangup_emits_no_phantom_5xx
    tests/test_api_service.py::test_api_post_error_route_hangup_emits_no_phantom_5xx
    tests/test_api_service.py::test_serve_error_route_connected_client_still_gets_its_502
    tests/test_api_service.py::test_api_error_route_connected_client_still_gets_its_502
    tests/test_api_service.py::test_an_unrelated_handler_exception_is_still_loud
    6/20 tests collected (14 deselected)

Pre-fix falsifier (same test file copied onto base `c0b703c`, `red-proof.txt`):

    3 failed, 1 passed
    FAILED test_serve_error_route_hangup_emits_no_phantom_5xx
    FAILED test_api_error_route_hangup_emits_no_phantom_5xx
    FAILED test_api_post_error_route_hangup_emits_no_phantom_5xx
    (phantom lines: serve 502 -, api 502 -, api POST 503 -)

## Gate

`bash tests/gate.sh` with `DUCKBRAIN_URL=http://127.0.0.1:3000`, `.venv/bin` and
`~/.local/bin` (ruff 0.15.22) on PATH. Log: `evidence/AUG-213/gate.log`.

    == gate mode: FULL gate ==
    == syntax ==
    == lint ==            All checks passed!
    == pytest ==          993 passed, 4 skipped in 1028.38s (0:17:08)
                          skips are named and pre-existing: 44-domain grid absent, upgrade
                          live-verify off, two code-factory/auger-docs corpus-drift skips
    == wrapper regression (AUG-081) ==
    == end-to-end smoke ==  passed 21, failed 0
    == openapi-parity (AUG-066) == / spec corpus / converted corpora / prd proofs / docs check
    LIVE ARMS: ran 2; skipped 0
    GATE PASS
    GATE EXIT=0

Deviation from the brief's gate command, disclosed: the brief's
`HOME=$HOME/.local:$HOME` would point `HOME` at a non-existent path, and `~/.duckbrain/foreman-status.token`
is resolved through `HOME` — the live arms would then fail closed for lack of a token. Ran with
`HOME` unchanged and `~/.local/bin` on `PATH` (which is what that construct was reaching for: ruff).

## AC-by-AC verdict

| AC | verdict | evidence |
|---|---|---|
| AC1 reproduction, timing-safe | PASS | 4 phantom `5xx` lines on base (serve/api × rst/fin) in `red-proof.txt` |
| AC2 zero 5xx / zero traceback, both surfaces | PASS | same probe post-fix: `observed=silent` on both surfaces, both shapes |
| AC3 no over-silencing | PASS | live connected-client 502/404 + lines; `RegressionError` still loud; 2 tests pin it |
| AC4 regression test on both surfaces, in gate arm | PASS | 6 tests; 3 fail on base, all pass on the fix; `tests/gate.sh:273` |

## On the judge's "partially_fixed" flag

Judge 81142e51 also reported: "flagged code still present at auger.py:1912 (was :7634),
auger.py:25 (was :7187) — the region changed but the flagged code survives." Those two lines
on base `c0b703c` are:

    1912: class EmbeddingsHTTPHandler(BaseHTTPRequestHandler):
      25:   GET  /api/ns/<ns>/embeddings/search?q=<q>&limit=<n>[&project=<id>]  ranked embedding hits, JSON

— the handler class statement and a module-docstring line describing the route table. They are
structural anchors, not the unfixed defect: line 1912 now reads
`class EmbeddingsHTTPHandler(_NoPhantomResponse, BaseHTTPRequestHandler):` and the route
docstring is unchanged because the route is unchanged. A re-judge should grade the phantom-line
behaviour (this file's evidence), not the survival of a class statement.

## Known limits / trade-offs (stated, not hidden)

1. **A peer that half-closes is treated as gone.** EOF and a full close are indistinguishable
   at this layer, so a client that shuts down its write side and then waits to read (the
   `printf … | nc -N` idiom) gets no response. Real HTTP clients do not half-close; the AC's
   "any 5xx line from a peer that had disconnected" and a judge probing with a plain
   `socket.close()` both require EOF to count as gone, so that is the choice made here.
2. **The remaining race is the OS's, not the code's.** A reset that lands between the
   `log_request` check and the header write can still print a line; the window is the two
   syscalls between them and cannot be closed without deferring every access line until after
   a successful write (which would drop the lines of every `send_error` path). A peer that
   resets *during* the route — the reported defect — is caught deterministically.
3. **A foreign `AUGER_TEST_LOCK`/fleet-sync holder skips live arms.** Both the gate run and
   the recorded pytest arms print `AUGER_BLOCKED_BY:` when a sibling process holds the
   substrate lock (`red-proof.txt` shows one such line from the AC4 re-record). The reported
   gate run itself ran with live arms `ran 2; skipped 0`.
4. **Nothing was pushed, nothing was merged, no board row was touched.** Scope: `auger.py`,
   `tests/test_api_service.py`, `evidence/AUG-213/`.
