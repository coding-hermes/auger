AUG-168 — report: a selection-scoped refusal names the skipped unreadable document
===================================================================================
Worktree: /home/kara/worktrees/auger-AUG-168 (branch wt/AUG-168, base baabf5a)
Commit:   2d56ee7e5d0f4e5d155696d745061b7f817bd63d
          "fix(spec): a selection refusal names the unreadable document it skipped (AUG-168)"
          — landed through the GitReins pre-commit guard: all 4 arms PASS
          (.gitreins/logs/guard-20261201T052746.418999Z.log: secrets PASS, lint PASS,
          tests(full) PASS, spec_alignment PASS; the embedded gate run ended `GATE PASS`,
          744 passed / 216 pytest-side AUGER_BLOCKED_BY sentinel skips / 0 required-arm
          skips — the full-fleet s3 sync push cron was holding the substrate lock).

WHAT CHANGED
------------
auger.py (one site — `_spec_validate_blocks`, called by both loaders):
  * new helper `_spec_skipped_edge_note(skipped)`: renders the selection's
    unreadable-document list as "; N unreadable document(s) skipped by this selection
    could hold it: <file> [<code>], ..." — paths and codes only (a symlink-outside-root
    refusal must never carry a byte of its target).
  * `_spec_validate_blocks(blocks, skipped=None)`: in the `unresolved-reference` branch,
    the detail keeps its exact prefix and appends the note.
  * Both loaders (`load_spec_corpus` and `load_spec_corpus_indexed`) now pass their
    `unreadable` list. The corpus-wide verbs never skip (they refuse at read time), so
    AC2's `spec validate` behavior is byte-unchanged (the AC2 command output is in
    red-proof.txt §3).

Fixture (new): tests/fixtures/xml/selection-skip/
  * aa-selection.xml — well-formed; W-REQ-1 declares depends-on="W-REQ-2"
  * zz-broken.xml    — malformed on purpose (unclosed <requirement>); W-REQ-2 is authored
                       here as text only, so the selection loader skips it as invalid-xml.
  Registered in tests/test_spec_validators_agree.py's EXPECTED table as
  "selection-skip": "invalid-xml" (the corpus-coverage gate refuses a fixture corpus with
  no expected verdict; both corpus-wide verbs are graded against this verdict each run).

Tests (new, tests/test_xml_specs.py, AUG-168 section):
  * test_a_selection_refusal_names_the_skipped_document_that_could_hold_the_edge —
    direction 1: selection refuses (exit 2, same typed code) naming zz-broken.xml +
    "unreadable" + "[invalid-xml]", and pins the real CLI process exit/stderr; also pins
    the corpus-wide `validate` refusal on the same corpus (AC2).
  * test_an_unresolved_edge_with_nothing_skipped_keeps_the_plain_refusal — direction 2:
    with nothing skipped the message is byte-identical to the old behaviour (no
    "unreadable"/"could hold it"), and a corpus that skips a file nothing references
    stays quiet about edges.
Gate coverage (AC3): `grep -c "tests/test_xml_specs.py" tests/gate.sh` = 2 (pytest arm
line 273 + doc comment line 208).

AC COMMAND OUTPUTS (post-fix)
-----------------------------
AC1: $ PATH=$PWD/.venv/bin:$PATH python3 auger.py spec list tests/fixtures/xml/selection-skip --id W-REQ-1
     spec error (unresolved-reference): W-REQ-1 depends-on=W-REQ-2 (no block with that id); 1 unreadable document skipped by this selection could hold it: zz-broken.xml [invalid-xml]
     exit=2
AC2: $ PATH=$PWD/.venv/bin:$PATH python3 auger.py spec validate tests/fixtures/xml/selection-skip
     spec error (invalid-xml): zz-broken.xml: mismatched tag: line 12, column 2
     exit=2
Red proof (base behaviour + red test run): evidence/AUG-168/red-proof.txt

PYTEST (repo venv, both files, direct)
--------------------------------------
$ python3 -m pytest tests/test_xml_specs.py -q
  63 passed in 6.48s
$ python3 -m pytest tests/test_xml_specs.py tests/test_spec_validators_agree.py -q
  91 passed in 25.79s
(also green: tests/test_spec_validators_agree.py alone 28 passed; tests/test_xsd_conformance.py
 12 passed — it walks every fixture corpus.)

GATE (AC4)
----------
$ PATH=$PWD/.venv/bin:$PATH DUCKBRAIN_URL=http://127.0.0.1:3000 bash tests/gate.sh
Recorded: evidence/AUG-168/gate.log — this run ended:
  956 passed, 4 skipped in 916.40s (0:15:16)     (pytest arm full battery)
  pytest lock-attributed skips: 0 (of 4 total; ceiling 10)
  == end-to-end smoke == namespace: auger-smoke-...
  LIVE ARMS: ran 2; skipped 0
  GATE PASS
  GATE_RC=0
No required arm skipped; the 4 pytest skips are the named environmental ones
(44-domain grid not on this host, upgrade live leg opt-in, two ingest-corpus drift binds).

DISCLOSURES
-----------
* ruff format reformatted tests/test_xml_specs.py beyond my hunks: one PRE-EXISTING
  signature from base (test_the_documented_migration..., test_a_mutual_verifies_pair... wrap)
  — the guard's whole-file `ruff format --check` forces it on any staged edit of that file;
  the wrap is semantics-preserving and the file now passes `ruff format --check` clean.
* The commit hook's own gate run (at commit 2d56ee7) had 216 pytest-side live-arm sentinel
  skips (full-fleet duckbrain `s3 sync all push` processes holding the substrate at that
  moment). Per tests/gate.sh AUG-130 accounting these are not required-arm skips: the
  pytest arm RAN (744 passed) and the gate's live arms ran (LIVE ARMS: ran 2; skipped 0).
  The dedicated post-commit run recorded in evidence/AUG-168/gate.log has 4 skips total
  (all environmental, none lock-attributed) and is the canonical AC4 evidence.
* ch:trace marker added to the auger.py change (row=AUG-168, spec=SPEC-VERBS-SELECTION-V1,
  evidence=evidence/AUG-168/red-proof.txt) — the guard's spec_alignment arm refuses any
  scoped staged change without one. `auger spec align --diff-stdin` on the staged diff:
  status pass, fail 0 / warn 0.
