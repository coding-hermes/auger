# Verdict: AUG-219

**Task:** AUG-219: MID-RUN partial child summary classifies as a named skip; close on the landed implementation
**Evaluated:** 2026-12-07T17:57:02.042867
**Result:** ✗ FAIL

## Criteria

- — **PROOF: evidence/AUG-219/red-proof.txt shows the pre-fix exact-shape failure on a simulated MID-RUN partial child summary; tests/test_auger.py adds the partial-summary classification and a parametrized case (mid-run-partial-summary). FAILIF: the red proof is missing, or the MID-RUN partial shape still fails the exact-shape assertion.**
  - evidence/AUG-219/red-proof.txt:1-27 (pre-fix AssertionError on '1 failed, 3 skipped'); tests/test_auger.py:6776 (id="mid-run-partial-summary")
- — **PROOF: tests/test_auger.py focused set passes and tests/gate.sh names the file in its pytest arm. FAILIF: the focused set is red, or the gate arm drops the file.**
  - /home/kara/auger/.venv/bin/python -m pytest ... -k "...mid-run-partial-summary..." exit_code=0 ("1 passed"); tests/gate.sh:273 lists tests/test_auger.py

## Could NOT verify — needs human review

- **PROOF: evidence/AUG-219/red-proof.txt shows the pre-fix exact-shape failure on a simulated MID-RUN partial child summary; tests/test_auger.py adds the partial-summary classification and a parametrized case (mid-run-partial-summary). FAILIF: the red proof is missing, or the MID-RUN partial shape still fails the exact-shape assertion.** — evidence/AUG-219/red-proof.txt:1-27 (pre-fix AssertionError on '1 failed, 3 skipped'); tests/test_auger.py:6776 (id="mid-run-partial-summary")
  - What would settle it: not named
- **PROOF: tests/test_auger.py focused set passes and tests/gate.sh names the file in its pytest arm. FAILIF: the focused set is red, or the gate arm drops the file.** — /home/kara/auger/.venv/bin/python -m pytest ... -k "...mid-run-partial-summary..." exit_code=0 ("1 passed"); tests/gate.sh:273 lists tests/test_auger.py
  - What would settle it: not named

## Pipeline Stages

- ✗ **tier1**
  -   ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✗ tests: scanners: nice=nice -n 10
- ✗ **tier2**
  - COMPLETE
  — PROOF: evidence/AUG-219/red-proof.txt shows the pre-fix exact-shape failure on a simulated MID-RUN partial child summary; tests/test_auger.py adds the partial-summary classification and a parametrized case (mid-run-partial-summary). FAILIF: the red proof is missing, or the MID-RUN partial shape still fails the exact-shape assertion. [band: pass]: evidence/AUG-219/red-proof.txt:1-27 (pre-fix AssertionError on '1 failed, 3 skipped'); tests/test_auger.py:6776 (id="mid-run-partial-summary")
  — PROOF: tests/test_auger.py focused set passes and tests/gate.sh names the file in its pytest arm. FAILIF: the focused set is red, or the gate arm drops the file. [band: pass]: /home/kara/auger/.venv/bin/python -m pytest ... -k "...mid-run-partial-summary..." exit_code=0 ("1 passed"); tests/gate.sh:273 lists tests/test_auger.py
  ✗ Coverage FAILED — not verifiable — needs human review: PROOF: evidence/AUG-219/red-proof.txt shows the pre-fix exact-shape failure on a simulated MID-RUN partial child summary; tests/test_auger.py adds the partial-summary classification and a parametrized case (mid-run-partial-summary). FAILIF: the red proof is missing, or the MID-RUN partial shape still fails the exact-shape assertion.; PROOF: tests/test_auger.py focused set passes and tests/gate.sh names the file in its pytest arm. FAILIF: the focused set is red, or the gate arm drops the file.
Both criteria satisfied with direct file and command evidence.
- ✓ **fix_verification**
  - fix_verification: 2 finding(s) verified
  ✗ tier2:item_0 [unclassified] not_fixed: flagged line content could not be resolved to verify evidence/AUG-219/red-proof.txt; reported unhandled (fail-closed)
  ✗ tier2:item_1 [unclassified] not_fixed: flagged line content could not be resolved to verify tests/test_auger.py; reported unhandled (fail-closed)
  ⚠ verdict capped at needs_review by 2 unhandled finding(s)

## Summary

Stage tier1: FAIL
    ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✗ tests: scanners: nice=nice -n 10

Stage tier2: FAIL
  COMPLETE
  — PROOF: evidence/AUG-219/red-proof.txt shows the pre-fix exact-shape failure on a simulated MID-RUN partial child summary; tests/test_auger.py adds the partial-summary classification and a parametrized case (mid-run-partial-summary). FAILIF: the red proof is missing, or the MID-RUN partial shape still fails the exact-shape assertion. [band: pass]: evidence/AUG-219/red-proof.txt:1-27 (pre-fix AssertionError on '1 failed, 3 skipped'); tests/test_auger.py:6776 (id="mid-run-partial-summary")
  — PROOF: tests/test_auger.py focused set passes and tests/gate.sh names the file in its pytest arm. FAILIF: the focused set is red, or the gate arm drops the file. [band: pass]: /home/kara/auger/.venv/bin/python -m pytest ... -k "...mid-run-partial-summary..." exit_code=0 ("1 passed"); tests/gate.sh:273 lists tests/test_auger.py
  ✗ Coverage FAILED — not verifiable — needs human review: PROOF: evidence/AUG-219/red-proof.txt shows the pre-fix exact-shape failure on a simulated MID-RUN partial child summary; tests/test_auger.py adds the partial-summary classification and a parametrized case (mid-run-partial-summary). FAILIF: the red proof is missing, or the MID-RUN partial shape still fails the exact-shape assertion.; PROOF: tests/test_auger.py focused set passes and tests/gate.sh names the file in its pytest arm. FAILIF: the focused set is red, or the gate arm drops the file.
Both criteria satisfied with direct file and command evidence.

Stage fix_verification: PASS
  fix_verification: 2 finding(s) verified
  ✗ tier2:item_0 [unclassified] not_fixed: flagged line content could not be resolved to verify evidence/AUG-219/red-proof.txt; reported unhandled (fail-closed)
  ✗ tier2:item_1 [unclassified] not_fixed: flagged line content could not be resolved to verify tests/test_auger.py; reported unhandled (fail-closed)
  ⚠ verdict capped at needs_review by 2 unhandled finding(s)

Review scope: repo-read (whole worktree; criteria source: task)

Overall: FAIL ✗
