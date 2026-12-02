# Verdict: AUG-204

**Task:** Full CHD corpus coverage (goal SG11): all 648 canonical coding-hermes-director markdown files render into auger XML with a committed coverage manifest — dedupe-first, never 490 duplicate handbook renders
**Evaluated:** 2026-12-02T00:25:34.631847
**Result:** ✓ PASS (DEGRADED — skipped checks)

## Pipeline Stages

- ✓ **tier1**
  -   ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10
- ✓ **tier2**
  - INCOMPLETE
  ✗ Coverage FAILED — ungraded: PROOF: at the graded tree `python -m pytest tests/test_chd_full_corpus.py -q` exits 0, and corpora/coding-hermes-director/coverage-manifest.json accounts 648/648 canonical markdown sources with a dedupe classification that records first-class renders and handbook-unique renders and duplicate-of-canonical-or-handbook buckets. FAILIF: any canonical path is unaccounted, the manifest renders handbook duplicates as duplicate documents, or tests/test_chd_full_corpus.py is absent from the gate pytest arm.; PROOF: `bash scripts/auger-chd-battery.sh --check` exits 0 with 12/12 battery targets resolved, and the verdict mode on the full-corpus report in evidence/AUG-204/10-battery-full-corpus-green.txt prints PASS with keyword hits at or above the 7/12 AUG-176 baseline, the hybrid leg recorded, and the dedupe-first marker present; evidence/AUG-204/11-verdict-red-proof.txt shows five negative arms each refusing with exit 1. FAILIF: the script is absent, any battery target is unresolved, reported keyword hits are below 7/12, the hybrid leg is missing, or a negative arm is accepted.; PROOF: `bash tests/gate.sh` on the final tree exits 0 and evidence/AUG-204/14-gate.txt records GATE PASS with GATE_RC=0 and tests/test_chd_full_corpus.py named in the pytest arm. FAILIF: the gate is red, the evidence file is absent, or the CHD test file is not in the arm.
Evaluator error: LLM call failed: LLM request failed after 3 attempts (provider=openai model=neuralwatt/kimi-k3.1-pro url=http://100.99.183.108:20128/v1/chat/completions key=<GITREINS_LLM_API_KEY>) — last error: 503 Server Error: Service Unavailable for url: http://100.99.183.108:20128/v1/chat/completions
- ✓ **fix_verification**
  - fix_verification: 0 finding(s) verified

## Summary

Stage tier1: PASS
    ✓ lint: scanners: nice=nice -n 10
  ✓ secrets: secrets: scanners=gitleaks+builtin cross-check
  ✓ tests: scanners: nice=nice -n 10

Stage tier2: PASS
  INCOMPLETE
  ✗ Coverage FAILED — ungraded: PROOF: at the graded tree `python -m pytest tests/test_chd_full_corpus.py -q` exits 0, and corpora/coding-hermes-director/coverage-manifest.json accounts 648/648 canonical markdown sources with a dedupe classification that records first-class renders and handbook-unique renders and duplicate-of-canonical-or-handbook buckets. FAILIF: any canonical path is unaccounted, the manifest renders handbook duplicates as duplicate documents, or tests/test_chd_full_corpus.py is absent from the gate pytest arm.; PROOF: `bash scripts/auger-chd-battery.sh --check` exits 0 with 12/12 battery targets resolved, and the verdict mode on the full-corpus report in evidence/AUG-204/10-battery-full-corpus-green.txt prints PASS with keyword hits at or above the 7/12 AUG-176 baseline, the hybrid leg recorded, and the dedupe-first marker present; evidence/AUG-204/11-verdict-red-proof.txt shows five negative arms each refusing with exit 1. FAILIF: the script is absent, any battery target is unresolved, reported keyword hits are below 7/12, the hybrid leg is missing, or a negative arm is accepted.; PROOF: `bash tests/gate.sh` on the final tree exits 0 and evidence/AUG-204/14-gate.txt records GATE PASS with GATE_RC=0 and tests/test_chd_full_corpus.py named in the pytest arm. FAILIF: the gate is red, the evidence file is absent, or the CHD test file is not in the arm.
Evaluator error: LLM call failed: LLM request failed after 3 attempts (provider=openai model=neuralwatt/kimi-k3.1-pro url=http://100.99.183.108:20128/v1/chat/completions key=<GITREINS_LLM_API_KEY>) — last error: 503 Server Error: Service Unavailable for url: http://100.99.183.108:20128/v1/chat/completions

Stage fix_verification: PASS
  fix_verification: 0 finding(s) verified

Review scope: repo-read (whole worktree; criteria source: task)

Overall: PASS ✓
