# Verdict: AUG-164

**Task:** Coverage gate elision fix: an interior elided criterion must grade from a PASS item
**Evaluated:** 2026-11-30T20:09:29.524345
**Result:** ✗ FAIL (DEGRADED — skipped checks)

## Pipeline Stages

- ✓ **tier1**
  -   ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10
- ✗ **tier2**
  - INCOMPLETE
  ✗ Coverage FAILED — ungraded: PROOF: run the recorded 9c1182c6 verdict through engine.gate.check_coverage and verdict_is_passing with the gitreins pipx python3.14 module path; print three numbers. EXPECT 6 graded, 0 ungraded, True passing. FAILIF: any ungraded criterion or False.; PROOF: mutate only one copied verdict item status to FAIL and rerun the same two functions. EXPECT failing=1 and passing=False. FAILIF: a mutated FAIL item yields zero failing or True passing.; PROOF: truncate the echoed criterion to its first 30 characters and rerun the matcher. EXPECT ungraded=1 and passing=False. FAILIF: a 30-character truncation grades.; PROOF: a regression test naming this defect exists in gitreins tests/test_judge.py and is green at current HEAD; the fix commit cdb2c7c1 is an ancestor of HEAD. FAILIF: the named regression test is absent, red, or the fix commit is not an ancestor.
Evaluator error: LLM call failed: LLM request failed after 3 attempts (provider=openai model=neuralwatt/kimi-k3.1-pro url=http://100.99.183.108:20128/v1/chat/completions key=<GITREINS_LLM_API_KEY>) — last error: 503 Server Error: Service Unavailable for url: http://100.99.183.108:20128/v1/chat/completions
- ✓ **fix_verification**
  - fix_verification: 0 finding(s) verified

## Summary

Stage tier1: PASS
    ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10

Stage tier2: FAIL
  INCOMPLETE
  ✗ Coverage FAILED — ungraded: PROOF: run the recorded 9c1182c6 verdict through engine.gate.check_coverage and verdict_is_passing with the gitreins pipx python3.14 module path; print three numbers. EXPECT 6 graded, 0 ungraded, True passing. FAILIF: any ungraded criterion or False.; PROOF: mutate only one copied verdict item status to FAIL and rerun the same two functions. EXPECT failing=1 and passing=False. FAILIF: a mutated FAIL item yields zero failing or True passing.; PROOF: truncate the echoed criterion to its first 30 characters and rerun the matcher. EXPECT ungraded=1 and passing=False. FAILIF: a 30-character truncation grades.; PROOF: a regression test naming this defect exists in gitreins tests/test_judge.py and is green at current HEAD; the fix commit cdb2c7c1 is an ancestor of HEAD. FAILIF: the named regression test is absent, red, or the fix commit is not an ancestor.
Evaluator error: LLM call failed: LLM request failed after 3 attempts (provider=openai model=neuralwatt/kimi-k3.1-pro url=http://100.99.183.108:20128/v1/chat/completions key=<GITREINS_LLM_API_KEY>) — last error: 503 Server Error: Service Unavailable for url: http://100.99.183.108:20128/v1/chat/completions

Stage fix_verification: PASS
  fix_verification: 0 finding(s) verified

Overall: FAIL ✗
