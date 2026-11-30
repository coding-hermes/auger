# Verdict: AUG-188

**Task:** Committed-board evidence audit reds the suite on main
**Evaluated:** 2026-11-30T07:52:24.130865
**Result:** ✗ FAIL (DEGRADED — skipped checks)

## Pipeline Stages

- ✓ **tier1**
  -   ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10
- ✗ **tier2**
  - INCOMPLETE
  ✗ Coverage FAILED — ungraded: AC: scripts/audit_board_evidence.py exits 0 printing RESULT: OK at the graded tip AND tests/test_board_evidence_audit.py::test_the_committed_board_audits_clean passes (17 passed). Pre-fix trees red on both.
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
  ✗ Coverage FAILED — ungraded: AC: scripts/audit_board_evidence.py exits 0 printing RESULT: OK at the graded tip AND tests/test_board_evidence_audit.py::test_the_committed_board_audits_clean passes (17 passed). Pre-fix trees red on both.
Evaluator error: LLM call failed: LLM request failed after 3 attempts (provider=openai model=neuralwatt/kimi-k3.1-pro url=http://100.99.183.108:20128/v1/chat/completions key=<GITREINS_LLM_API_KEY>) — last error: 503 Server Error: Service Unavailable for url: http://100.99.183.108:20128/v1/chat/completions

Stage fix_verification: PASS
  fix_verification: 0 finding(s) verified

Overall: FAIL ✗
