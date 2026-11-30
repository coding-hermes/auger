# AUG-177 — worker notes

Scope decision: the row names "hermes-canopy SPEC-* specs" (33 files at baseline; the set
already grew) and leaves ARCHITECTURE.md/AGENTS.md to convert-or-exclude. Every .md in the
source root converts (43 files total): 33 SPEC-* + ARCHITECTURE.md + AGENTS.md + 8 T1.x
research notes — zero files excluded, zero skipped sections.

Blocks-header edges: canopy reads "**Blocks:** X" as "X depends on this file" (confirmed
against each file own Hilo Impact tables). The corpus edge is emitted INVERTED: target
preamble carries depends-on=<blocking-file preamble>. 19 resolved edges, 104 task/phase
tokens (BE-05, FE-02, Phase 3, TEST-02...) recorded as unresolved with named reasons.
Graph is a DAG (cyclic declared graph refuses before emission; tested).

Substrate caveat (AC3): the auger namespace outgrew the substrate defaults — the keyword
FTS sidecar refused auto-rebuild above 5000 rows (manual rebuild run: 12,841 rows), and
the semantic candidate pool is a recency window of min(limit*10,1000) namespace rows, so
blocks registered earlier than the last ~1000 sit outside every rank window. The battery
report names the measured hit rate (8/14) and each miss cause with searchDebug numbers.

AC5 note (AUG-177, 2026-11-30): the smoke leg needs the canonical DUCKBRAIN_URL=http://127.0.0.1:3000 — the brief's literal localhost spelling makes 'auger init' refuse namespace creation INSIDE smoke (isolated-substrate refusal), so smoke failed 17/21 while the pytest arm stayed green. Solo smoke re-run at the canonical URL: passed 21, failed 0 (SMOKE_RC=0). One auger-smoke-probe throwaway namespace remains undeleted while a foreign full-fleet sync push (pid 3696633) holds its 409 push lock — named residual.
