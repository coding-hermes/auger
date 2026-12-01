# AUG-187 — a `ch:trace` marker quoted as fixture data is not a claim

Status: fixed in this worktree; full gate result is recorded at the bottom.

## Defect

`auger spec align` read every added diff line with `SPEC_TRACE_MARKER_RE.search(...)`, so a
`ch:trace row=...` sequence that appeared only inside a python test string was graded as a real
marker. A clean diff that merely quoted the contract therefore failed:

```
$ cat /tmp/aug187.diff
diff --git a/tests/test_claim_like_fixture.py b/tests/test_claim_like_fixture.py
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/tests/test_claim_like_fixture.py
@@ -0,0 +1,1 @@
+def test_marker_literal(): assert "ch:trace row=X spec=docs/SPEC-001-graph.md" in doc
```

The one added line is data. The checker still emitted four `trace-missing-field` findings and one
`trace-spec-unresolved` finding, and exited 1 (see `red-proof.txt`).

## Fix

`auger.py:12214` adds `_spec_check_marker_body(text, *, in_board_row=False)`:
a marker now has to occupy marker position — the first content of the added line, optionally behind
a line-comment prefix (`#`, `//`, `--`, `*`). `_spec_check_markers` (`auger.py:12239`) calls it
instead of `SPEC_TRACE_MARKER_RE.search(text)`, so prose followed by a marker and marker text inside
an inline string literal are data, not claims.

The one intentional exception is a board JSONL row (`.coding-hermes/board/*.jsonl`): a task row
carries its claim inside the row's own JSON `reasoning` value, so a board row is searched for its
marker wherever it sits within the row. This preserves the AUG-201 contract proved by
`tests/test_row_approval_binding.py` (the first full-gate run caught that arm before the carve-out
was added; its log is `gate-first-fail.log`).

## Red before the fix

Command and result, verbatim from `evidence/AUG-187/red-proof.txt`:

```
$ .venv/bin/python auger.py spec align --repo-root . --spec-root specs --protocol-version 1 --diff-file /tmp/aug187.diff
{"checker":"auger","counts":{"fail":5,"info":0,"warn":0},"diff":{"added_lines":1,"binary_files":[],"changed_files":["tests/test_claim_like_fixture.py"],"files":1,"removed_lines":0},"findings":[{"code":"trace-missing-field","evidence":"tests/test_claim_like_fixture.py:1","severity":"fail","why":"the marker has no commit= field: absent links must be EXPLICIT (none:<reason>), never omitted (docs/prd/xml-spec-graph.md R10)"},{"code":"trace-missing-field","evidence":"tests/test_claim_like_fixture.py:1","severity":"fail","why":"the marker has no evidence= field: absent links must be EXPLICIT (none:<reason>), never omitted (docs/prd/xml-spec-graph.md R10)"},{"code":"trace-missing-field","evidence":"tests/test_claim_like_fixture.py:1","severity":"fail","why":"the marker has no test= field: absent links must be EXPLICIT (none:<reason>), never omitted (docs/prd/xml-spec-graph.md R10)"},{"code":"trace-missing-field","evidence":"tests/test_claim_like_fixture.py:1","severity":"fail","why":"the marker has no verdict= field: absent links must be EXPLICIT (none:<reason>), never omitted (docs/prd/xml-spec-graph.md R10)"},{"code":"trace-spec-unresolved","evidence":"tests/test_claim_like_fixture.py:1","severity":"fail","why":"spec=docs/SPEC-001-graph.md\" does not resolve: docs/SPEC-001-graph.md\": no such path in this repository"}],"protocol":"1","referenced":{"blocks":[],"paths":["tests/test_claim_like_fixture.py"],"unresolved":["docs/SPEC-001-graph.md\""]},"repo_root":"/home/kara/worktrees/auger-AUG-187","scope":"scoped","spec_root":"/home/kara/worktrees/auger-AUG-187/specs","status":"fail","version":"1.0.0"}
exit_code=1
```

The matching pre-fix pytest arm (`evidence/AUG-187/red-pytest.txt`) is
`1 failed, 1 passed, 29 deselected` — the literal case failed, the bare-marker control passed.

## Green after the fix

Command and result, verbatim from `evidence/AUG-187/green-proof.txt`:

```
$ .venv/bin/python auger.py spec align --repo-root . --spec-root specs --protocol-version 1 --diff-file /tmp/aug187.diff
{"checker":"auger","counts":{"fail":0,"info":0,"warn":1},"diff":{"added_lines":1,"binary_files":[],"changed_files":["tests/test_claim_like_fixture.py"],"files":1,"removed_lines":0},"findings":[{"code":"unscoped-change","evidence":"tests/test_claim_like_fixture.py:1","severity":"warn","why":"no corpus block scopes the changed path(s) and the change cites no spec block (tests/test_claim_like_fixture.py); the result is UNSCOPED, not a pass — the check cannot say this change matches any specification"}],"protocol":"1","referenced":{"blocks":[],"paths":["tests/test_claim_like_fixture.py"],"unresolved":[]},"repo_root":"/home/kara/worktrees/auger-AUG-187","scope":"unscoped","spec_root":"/home/kara/worktrees/auger-AUG-187/specs","status":"warn","version":"1.0.0"}
exit_code=0
```

`fail=0`; the only finding is the honest `unscoped-change` warning (the fixture file is not covered
by a corpus block). There is no `severity=fail` finding and the exit code is 0.

## Non-vacuity: a real bare marker still fails

`evidence/AUG-187/bare-marker-proof.txt` adds exactly one bare marker line (`ch:trace row=AUG-187`)
and runs the same verb:

```
$ .venv/bin/python auger.py spec align --repo-root . --spec-root specs --protocol-version 1 --diff-file /tmp/aug187-bare.diff
{"checker":"auger","counts":{"fail":5,"info":0,"warn":0},... "findings":[{"code":"trace-missing-field","evidence":"tests/test_claim_like_fixture.py:1","severity":"fail","why":"the marker has no commit= field: ..."}, ...],"status":"fail",...}
exit_code=1
```

Five `trace-missing-field` findings (one per absent contract field) and exit 1, so the mandatory
field rule is still at full strength.

## Tests

- `tests/test_spec_alignment_check.py:501` — `test_a_marker_inside_a_test_string_is_data_not_a_claim`:
  an added file whose only marker is inside a test string must produce `fail=0` and no trace
  findings, exit 0. This is the AC2 regression arm; it fails pre-fix (`red-pytest.txt`).
- `tests/test_spec_alignment_check.py:527` — `test_a_bare_marker_line_still_enforces_the_mandatory_fields`:
  a real bare `ch:trace row=AUG-187` line still yields `trace-missing-field` for the missing
  `commit=` and exit 1. This is the AC4 regression arm.
- The file is in the gate pytest arm: `grep -c test_spec_alignment_check tests/gate.sh` = `1`.
- Focused run: `.venv/bin/python -m pytest -q tests/test_spec_alignment_check.py tests/test_row_approval_binding.py`
  → `35 passed in 42.93s`, exit 0.
- `tests/test_xml_task_contract.py` → exit 0.
- `ruff format` / `ruff check` on both changed files → clean.

## Full gate

Final run: `DUCKBRAIN_URL=http://127.0.0.1:3000 AUGER_GATE_PYTEST_BUDGET=3600s bash tests/gate.sh`
(the previous run had failed on the board-row marker arm described above; its output is in
`gate-first-fail.log`).

```
== pytest ==
950 passed, 4 skipped in 992.47s (0:16:32)
pytest lock-attributed skips: 0 (of 4 total; ceiling 10)
== wrapper regression (AUG-081) ==
gate prerequisite preflight: PASS
AUG-116: zombie pid ... classified dead (kill -0 alone would have said alive)
AUG-081 wrapper regression: PASS
AUG-130 skipped-arm policy: PASS
AUG-189 interpreter selection: PASS
AUG-191 explicit docs-over-code range: PASS
AUG-191 merge-base docs-over-code range: PASS
AUG-191 explicit docs-only range: PASS
== openapi-parity (AUG-066) ==
  docs/openapi.yaml matches the generator byte-for-byte
== spec corpus (AUG-136) ==
spec: 4 document(s), 23 block(s), 22 reference(s) ok
...
== docs check ==
LIVE ARMS: ran 2; skipped 0
GATE PASS
exit_code=0
```

The four skips are the pre-declared environment skips (44-domain grid, live upgrade leg, and two
upstream corpus-drift bindings); pytest lock-attributed skips were `0`.

## AC verdict

- AC1 PRE-FIX FALSIFIER — SATISFIED. The exact one-added-line fixture diff exits 1 with
  `trace-missing-field` + `trace-spec-unresolved`; `red-proof.txt`.
- AC2 PREFERRED FIX — SATISFIED. The same diff now exits 0 with `fail=0` and only the honest
  `unscoped-change` warning; `green-proof.txt`.
- AC3 ALTERNATIVE — NOT USED. AC2 was feasible without changing the documented escape convention.
- AC4 NON-VACUITY — SATISFIED. A bare `ch:trace row=AUG-187` line still produces
  `trace-missing-field` and exit 1; `bare-marker-proof.txt` + the regression test.
- AC5 GATE ARM — SATISFIED. The amended test file is named in the `tests/gate.sh` pytest arm
  (`grep -c` = 1).

## Residual limit (disclosed)

The checker is a line-oriented diff reader, not a language parser. A marker that begins a physical
line *inside* a multi-line string literal is indistinguishable from a real bare marker line, so it
is still treated as marker position. The defect's accepted shape — an inline quoted marker such as
`assert "ch:trace row=X ..." in doc` — is data and is now ignored. Board JSONL rows are the one
intentional embedded-marker exception because the row envelope itself is the claim.
