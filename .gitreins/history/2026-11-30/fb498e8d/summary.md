# Verdict: AUG-164

**Task:** Coverage gate elision fix: an interior elided criterion must grade from a PASS item
**Evaluated:** 2026-11-30T21:03:14.790541
**Result:** ✓ PASS (DEGRADED — skipped checks)

## Criteria

- ✓ **PROOF: run the recorded 9c1182c6 verdict through engine.gate.check_coverage and verdict_is_passing with the gitreins pipx python3.14 module path; print three numbers. EXPECT 6 graded, 0 ungraded, True passing. FAILIF: any ungraded criterion or False.**
  - Ran /tmp/aug164_proof.py with /home/kara/.local/share/pipx/venvs/gitreins/bin/python (3.14.4) importing engine.gate from the pipx site-packages path; against /home/kara/auger/.gitreins/history/2026-11-11/9c1182c6/verdict.json with its 6-entry task_criteria, output: 'PROOF1 graded=6 ungraded=0 failing=0 not_verifiable=0 passing=True', exit_code=0.
- ✓ **PROOF: mutate only one copied verdict item status to FAIL and rerun the same two functions. EXPECT failing=1 and passing=False. FAILIF: a mutated FAIL item yields zero failing or True passing.**
  - Same interpreter, deep-copied verdict dict with items[3].status PASS->FAIL (asserted it was PASS first): output 'PROOF2 failing=1 passing=False (mutated item 3 -> FAIL)', exit_code=0.
- ✓ **PROOF: truncate the echoed criterion to its first 30 characters and rerun the matcher. EXPECT ungraded=1 and passing=False. FAILIF: a 30-character truncation grades.**
  - Same interpreter, items[2].criterion set to criterion[:30] = 'AC3 - given an approved plan d': output 'PROOF3 truncated-to-30=... ungraded=1 graded=5 passing=False', exit_code=0 — the truncation stays ungraded.
- ✓ **PROOF: a regression test naming this defect exists in gitreins tests/test_judge.py and is green at current HEAD; the fix commit cdb2c7c1 is an ancestor of HEAD. FAILIF: the named regression test is absent, red, or the fix commit is not an ancestor.**
  - /home/kara/gitreins/tests/test_judge.py:403 test_interior_elision_in_a_nine_of_nine_pass_verdict_is_covered, :441 test_persisted_pipeline_shape_uses_nested_complete_outcome, :474 test_interior_elision_does_not_make_a_fail_or_short_prefix_pass all name AUG-164 in docstrings; pytest via repo .venv ran the 3 nodes -> '3 passed', full tests/test_judge.py -> '92 passed', exit 0; `git merge-base --is-ancestor cdb2c7c1 HEAD` -> ANCESTOR-OK at HEAD eabad315bb3c.
- ✓ **The live gate code the proofs exercise is the HEAD fix (interior-ellipsis matcher present; bare prefix and short echoes still rejected)**
  - `diff engine/gate.py /home/kara/.local/share/pipx/venvs/gitreins/lib/python3.14/site-packages/engine/gate.py` -> pipx module IDENTICAL to HEAD; _matches (gate.py:351-379, _PREFIX_MIN_CHARS=10 at :61) matches only on explicit interior '...', >=2 parts each >=10 chars, retained >=20 chars; all other mismatches stay ungraded.
- ✓ **The gitreins regression tests cover all three proof behaviours (elided PASS covered; FAIL mutation fails; 30-char truncation ungraded)**
  - test_judge.py:435-437 asserts graded==9/ungraded==()/passing True; :474-497 asserts coverage.failing==(criterion,) and verdict_is_passing False for an elided FAIL echo and ungraded==(criterion,) for criterion[:30]; the node ran green in this conversation (3 passed, exit 0).
- ✓ **The recorded verdict's task_criteria is the canonical criteria list and its all-PASS/9-item shape is the historical false-red the fix addresses**
  - verdict.json: task_criteria len 6, items len 9 (6 echoed with interior '...', 3 derived), all 18 criterion-keyed statuses PASS while top-level passed=false and stages.tier2.any_failed=true — the false red the fix reverses; regression test test_judge.py:441 models this exact persisted nested shape.

## Pipeline Stages

- ✓ **tier1**
  -   ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10
- ✓ **tier2**
  - COMPLETE
  ✓ PROOF: run the recorded 9c1182c6 verdict through engine.gate.check_coverage and verdict_is_passing with the gitreins pipx python3.14 module path; print three numbers. EXPECT 6 graded, 0 ungraded, True passing. FAILIF: any ungraded criterion or False.: Ran /tmp/aug164_proof.py with /home/kara/.local/share/pipx/venvs/gitreins/bin/python (3.14.4) importing engine.gate from the pipx site-packages path; against /home/kara/auger/.gitreins/history/2026-11-11/9c1182c6/verdict.json with its 6-entry task_criteria, output: 'PROOF1 graded=6 ungraded=0 failing=0 not_verifiable=0 passing=True', exit_code=0.
  ✓ PROOF: mutate only one copied verdict item status to FAIL and rerun the same two functions. EXPECT failing=1 and passing=False. FAILIF: a mutated FAIL item yields zero failing or True passing.: Same interpreter, deep-copied verdict dict with items[3].status PASS->FAIL (asserted it was PASS first): output 'PROOF2 failing=1 passing=False (mutated item 3 -> FAIL)', exit_code=0.
  ✓ PROOF: truncate the echoed criterion to its first 30 characters and rerun the matcher. EXPECT ungraded=1 and passing=False. FAILIF: a 30-character truncation grades.: Same interpreter, items[2].criterion set to criterion[:30] = 'AC3 - given an approved plan d': output 'PROOF3 truncated-to-30=... ungraded=1 graded=5 passing=False', exit_code=0 — the truncation stays ungraded.
  ✓ PROOF: a regression test naming this defect exists in gitreins tests/test_judge.py and is green at current HEAD; the fix commit cdb2c7c1 is an ancestor of HEAD. FAILIF: the named regression test is absent, red, or the fix commit is not an ancestor.: /home/kara/gitreins/tests/test_judge.py:403 test_interior_elision_in_a_nine_of_nine_pass_verdict_is_covered, :441 test_persisted_pipeline_shape_uses_nested_complete_outcome, :474 test_interior_elision_does_not_make_a_fail_or_short_prefix_pass all name AUG-164 in docstrings; pytest via repo .venv ran the 3 nodes -> '3 passed', full tests/test_judge.py -> '92 passed', exit 0; `git merge-base --is-ancestor cdb2c7c1 HEAD` -> ANCESTOR-OK at HEAD eabad315bb3c.
  ✓ The live gate code the proofs exercise is the HEAD fix (interior-ellipsis matcher present; bare prefix and short echoes still rejected): `diff engine/gate.py /home/kara/.local/share/pipx/venvs/gitreins/lib/python3.14/site-packages/engine/gate.py` -> pipx module IDENTICAL to HEAD; _matches (gate.py:351-379, _PREFIX_MIN_CHARS=10 at :61) matches only on explicit interior '...', >=2 parts each >=10 chars, retained >=20 chars; all other mismatches stay ungraded.
  ✓ The gitreins regression tests cover all three proof behaviours (elided PASS covered; FAIL mutation fails; 30-char truncation ungraded): test_judge.py:435-437 asserts graded==9/ungraded==()/passing True; :474-497 asserts coverage.failing==(criterion,) and verdict_is_passing False for an elided FAIL echo and ungraded==(criterion,) for criterion[:30]; the node ran green in this conversation (3 passed, exit 0).
  ✓ The recorded verdict's task_criteria is the canonical criteria list and its all-PASS/9-item shape is the historical false-red the fix addresses: verdict.json: task_criteria len 6, items len 9 (6 echoed with interior '...', 3 derived), all 18 criterion-keyed statuses PASS while top-level passed=false and stages.tier2.any_failed=true — the false red the fix reverses; regression test test_judge.py:441 models this exact persisted nested shape.
All four proofs reproduce at current state: the pipx python3.14 engine.gate grades the recorded 9c1182c6 verdict 6/0/True, a single FAIL mutation yields failing=1/False, a 30-char truncation stays ungraded, and the AUG-164 regression tests are green with fix commit cdb2c7c1 an ancestor of gitreins HEAD.
- ✓ **fix_verification**
  - fix_verification: 0 finding(s) verified

## Summary

Stage tier1: PASS
    ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10

Stage tier2: PASS
  COMPLETE
  ✓ PROOF: run the recorded 9c1182c6 verdict through engine.gate.check_coverage and verdict_is_passing with the gitreins pipx python3.14 module path; print three numbers. EXPECT 6 graded, 0 ungraded, True passing. FAILIF: any ungraded criterion or False.: Ran /tmp/aug164_proof.py with /home/kara/.local/share/pipx/venvs/gitreins/bin/python (3.14.4) importing engine.gate from the pipx site-packages path; against /home/kara/auger/.gitreins/history/2026-11-11/9c1182c6/verdict.json with its 6-entry task_criteria, output: 'PROOF1 graded=6 ungraded=0 failing=0 not_verifiable=0 passing=True', exit_code=0.
  ✓ PROOF: mutate only one copied verdict item status to FAIL and rerun the same two functions. EXPECT failing=1 and passing=False. FAILIF: a mutated FAIL item yields zero failing or True passing.: Same interpreter, deep-copied verdict dict with items[3].status PASS->FAIL (asserted it was PASS first): output 'PROOF2 failing=1 passing=False (mutated item 3 -> FAIL)', exit_code=0.
  ✓ PROOF: truncate the echoed criterion to its first 30 characters and rerun the matcher. EXPECT ungraded=1 and passing=False. FAILIF: a 30-character truncation grades.: Same interpreter, items[2].criterion set to criterion[:30] = 'AC3 - given an approved plan d': output 'PROOF3 truncated-to-30=... ungraded=1 graded=5 passing=False', exit_code=0 — the truncation stays ungraded.
  ✓ PROOF: a regression test naming this defect exists in gitreins tests/test_judge.py and is green at current HEAD; the fix commit cdb2c7c1 is an ancestor of HEAD. FAILIF: the named regression test is absent, red, or the fix commit is not an ancestor.: /home/kara/gitreins/tests/test_judge.py:403 test_interior_elision_in_a_nine_of_nine_pass_verdict_is_covered, :441 test_persisted_pipeline_shape_uses_nested_complete_outcome, :474 test_interior_elision_does_not_make_a_fail_or_short_prefix_pass all name AUG-164 in docstrings; pytest via repo .venv ran the 3 nodes -> '3 passed', full tests/test_judge.py -> '92 passed', exit 0; `git merge-base --is-ancestor cdb2c7c1 HEAD` -> ANCESTOR-OK at HEAD eabad315bb3c.
  ✓ The live gate code the proofs exercise is the HEAD fix (interior-ellipsis matcher present; bare prefix and short echoes still rejected): `diff engine/gate.py /home/kara/.local/share/pipx/venvs/gitreins/lib/python3.14/site-packages/engine/gate.py` -> pipx module IDENTICAL to HEAD; _matches (gate.py:351-379, _PREFIX_MIN_CHARS=10 at :61) matches only on explicit interior '...', >=2 parts each >=10 chars, retained >=20 chars; all other mismatches stay ungraded.
  ✓ The gitreins regression tests cover all three proof behaviours (elided PASS covered; FAIL mutation fails; 30-char truncation ungraded): test_judge.py:435-437 asserts graded==9/ungraded==()/passing True; :474-497 asserts coverage.failing==(criterion,) and verdict_is_passing False for an elided FAIL echo and ungraded==(criterion,) for criterion[:30]; the node ran green in this conversation (3 passed, exit 0).
  ✓ The recorded verdict's task_criteria is the canonical criteria list and its all-PASS/9-item shape is the historical false-red the fix addresses: verdict.json: task_criteria len 6, items len 9 (6 echoed with interior '...', 3 derived), all 18 criterion-keyed statuses PASS while top-level passed=false and stages.tier2.any_failed=true — the false red the fix reverses; regression test test_judge.py:441 models this exact persisted nested shape.
All four proofs reproduce at current state: the pipx python3.14 engine.gate grades the recorded 9c1182c6 verdict 6/0/True, a single FAIL mutation yields failing=1/False, a 30-char truncation stays ungraded, and the AUG-164 regression tests are green with fix commit cdb2c7c1 an ancestor of gitreins HEAD.

Stage fix_verification: PASS
  fix_verification: 0 finding(s) verified

Overall: PASS ✓
