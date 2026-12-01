# AUG-182 — board evidence audit fails closed on failing-verdict citations

Unit of work (this wave): the AUDIT SCRIPT + TEST + RE-JUDGE MANIFEST only. **AC1/AC2's
count-to-zero is the FOREMAN's follow-up in main** — it requires the rejudge batch to actually
run serially in the main tree; this worker ran NO `gitreins judge` (main-tree judges are
foreman-plane; concurrent judges in one checkout corrupt each other).

## Census at base

`DUCKBRAIN_URL=http://127.0.0.1:3000 .venv/bin/python scripts/audit_board_evidence.py --json`
at base b16a496: exit **0** (the defect — the audit reported the class and still printed
RESULT: OK), `.bound_failed_verdict | length == 30`. Saved verbatim (pre-fix shape) as
`census-at-b16a496.json`. The 30 ids match the foreman's dispatched list exactly.

## What changed

1. `scripts/audit_board_evidence.py` — a `status=complete` row bound to a verdict whose
   `passed` is false is now a DEFECT the audit fails on: `ok` becomes false, `RESULT: FAIL`
   prints, every id is named (`FAILVERDICT <row> <run> verdict passed=false` in text;
   `.bound_failed_verdict` unchanged in shape in `--json`), and the process exits 1.
   Honest lesser class kept, reported but never fatal: a NOT-complete row whose own task
   carries a `passed=false` verdict appears as `.open_failed_verdict` in `--json` and
   `OPENFAIL <row> ...` in text (4 such rows on the tracked board at this base: AUG-116,
   AUG-178, AUG-211, AUG-212). Docs-only verdictless rows keep their existing handling.
2. `tests/test_board_evidence_audit.py` — extended (19 tests, all passing):
   - NEW `test_a_complete_row_citing_a_failed_verdict_fails_closed` — synthetic row
     citing `passed=false` → audit names the row, exits 1, `ok=false`; RED-PROVEN against
     the pre-fix script (`red-proof.txt`, see below).
   - NEW `test_an_open_row_with_a_failing_verdict_is_reported_not_fatal` — pins the lesser
     class as reported-not-fatal and absent from `.bound_failed_verdict`.
   - `test_the_committed_board_audits_clean` → replaced with
     `test_the_committed_board_audit_grade_matches_its_bindings`: the tracked board cannot
     audit clean until the foreman's rejudge batch runs, so the live test asserts the
     INVARIANT (audit grade agrees with a hand re-resolution of every binding; ok ⇔ no
     bound-FAILED + no unresolvable/missing/label defects; every named id re-resolves to a
     real verdict artifact for the row reading passed=false) — green both now and after the
     batch lands.

## Exit contract

- `0` — every complete row is bound or carries a true `none:<reason>`, AND every bound
  citation's verdict reads `passed=true`.
- `1` — any missing/unresolvable/label defect, OR a complete row bound to a verdict that
  reads `passed=false` (the AUG-182 fail-closed class; machine-readable in
  `.bound_failed_verdict`).
- `2` — usage or IO error (typed refusal `audit error (<code>)` on stderr).

## Red-proof (AC3)

`red-proof.txt`: `git show 1b54668:scripts/audit_board_evidence.py > /tmp/pre-fix-audit.py`,
the new test run against it via a copy of the test module with only the SCRIPT constant
repointed. Pre-fix result: `assert 0 == 1` — the audit reported `bound_failed_verdict=1` and
still ended `RESULT: OK`, exit 0. Same test passes against the fixed script.

## Rejudge manifest (AC2 groundwork — foreman executes serially in main)

`rejudge-plan.json`: one record per census id (30 total) with
`{row, cited_run_id, verdict_path, verdict_passed, row_status, action, rejudge_command, note}`.

- **rejudge: 29** — every verdict artifact for the row's task reads passed=false; exact
  command `gitreins judge <id>`.
- **rebind: 1** — AUG-172: cited run 004065e3 failed at 3986b187, but a newer verdict
  8798c8b6 (2026-11-26) for the same task reads passed=true at 7b003e42, which is a git
  DESCENDANT of the fail commit (proven `merge-base --is-ancestor`). Rebind the row's
  evidence field to 8798c8b6.
- **supersede: 0** — no row's defect is proven moot under a differently-typed resolution
  found in the artifacts; if the foreman finds one during the batch, supersede inline.

## Verification run

`.venv/bin/python -m pytest tests/test_board_evidence_audit.py -q` → **19 passed** (3.49s)
with the fixed script against the tracked board.

## What this worker could NOT do

- Count `.bound_failed_verdict | length` to 0 — requires the 29 rejudges + 1 rebind to run
  (foreman, main tree). At this commit the tracked census still reads 30 (rc=1, RESULT: FAIL).
- The rebind for AUG-172 edits the row in main; done by the foreman with boardctl.
- gate.sh: run + result recorded in the commit guard log; see the commit for its verdict.
