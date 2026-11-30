# Verdict: AUG-210

**Task:** tier1 tests arm flips RED on ambient fleet state: broken-verb child inherits AUGER_BLOCKED_BY and parent fails exact-shape assertion
**Evaluated:** 2026-11-30T00:31:28.500847
**Result:** ✗ FAIL (DEGRADED — skipped checks)

## Pipeline Stages

- ✓ **tier1**
  -   ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10
- ✗ **tier2**
  - INCOMPLETE
  ✗ Coverage FAILED — ungraded: When the broken-verb child suite cannot run its live arms because the AUGER_BLOCKED_BY ambient sentinel fires, tests/test_auger.py::test_a_broken_verb_fails_exactly_one_named_test classifies the child result as a NAMED SKIP carrying the blocked-by line instead of failing its exact '1 failed, 3 passed' assertion; a regression test with a simulated sentinel (tests/conftest.py substrate_preflight injected-process-list seam) asserts named skip not FAIL and is red-proven against tests/test_auger.py at f08f0b2 with the proof pasted under evidence/AUG-210/; the uncontended property (exactly one deliberately broken verb, exactly one failure, no cascade) stays exercised in the non-contended arm; bash tests/gate.sh ends GATE PASS on the final tree.
Evaluator error: LLM call failed: LLM request failed after 3 attempts (provider=openai model=glm-5.3-flash url=https://api.z.ai/api/coding/paas/v4/chat/completions key=<GITREINS_LLM_API_KEY>) — last error: 429 Client Error: Too Many Requests for url: https://api.z.ai/api/coding/paas/v4/chat/completions
- ✓ **fix_verification**
  - fix_verification: 0 finding(s) verified

## Summary

Stage tier1: PASS
    ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10

Stage tier2: FAIL
  INCOMPLETE
  ✗ Coverage FAILED — ungraded: When the broken-verb child suite cannot run its live arms because the AUGER_BLOCKED_BY ambient sentinel fires, tests/test_auger.py::test_a_broken_verb_fails_exactly_one_named_test classifies the child result as a NAMED SKIP carrying the blocked-by line instead of failing its exact '1 failed, 3 passed' assertion; a regression test with a simulated sentinel (tests/conftest.py substrate_preflight injected-process-list seam) asserts named skip not FAIL and is red-proven against tests/test_auger.py at f08f0b2 with the proof pasted under evidence/AUG-210/; the uncontended property (exactly one deliberately broken verb, exactly one failure, no cascade) stays exercised in the non-contended arm; bash tests/gate.sh ends GATE PASS on the final tree.
Evaluator error: LLM call failed: LLM request failed after 3 attempts (provider=openai model=glm-5.3-flash url=https://api.z.ai/api/coding/paas/v4/chat/completions key=<GITREINS_LLM_API_KEY>) — last error: 429 Client Error: Too Many Requests for url: https://api.z.ai/api/coding/paas/v4/chat/completions

Stage fix_verification: PASS
  fix_verification: 0 finding(s) verified

Overall: FAIL ✗
