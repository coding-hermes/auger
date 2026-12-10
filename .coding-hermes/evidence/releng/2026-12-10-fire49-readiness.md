# auger readiness — pass 49 (2026-12-10)

Measured by tick `auger-releng-2026-12-10-09-07-38` — auger release-engineering satellite, verify-only.
Window: 2026-12-10T09:09Z–09:15Z. Decision: **NO CUT** (v0.4.0 MINOR proposal carried).

## Identity and anchors

- Product checkout: `/home/kara/auger`, release remote `origin` = `git@github.com:coding-hermes/auger.git`,
  default branch `main` (`git ls-remote --symref origin HEAD` → `refs/heads/main`).
- Measured tip at pass start: `3c54eba0249b82d9468cc3c51e0dd76958beb5c2` — HEAD == `origin/main` == the
  remote tip from `git ls-remote`; working tree clean (0 porcelain lines).
- Predecessor measured tip (pass 48): `9f3549678fe6eb523a8b365af3600fd34ad40249`.
- Product anchor (the tree certified by passes 22–48): `d53b4a0444c6922f17fa5f7bb59cd060dac4790a`.
- Product-path delta, exclusions `.coding-hermes/`, `.gitreins/`, `evidence/`, `docs/qa`:
  - anchor → tip: `git diff --name-only d53b4a0 3c54eba -- . ':!.coding-hermes' ':!.gitreins' ':!evidence' ':!docs/qa'` → **empty (0 paths)**.
  - predecessor → tip (`cheap-idle-digest.py /home/kara/auger 9f35496 3c54eba`): **product_paths 0**,
    4 commits in range, all classified BOOKKEEPING; rows 350 → 350, no added/removed rows, no status or
    defer changes, no expired review dates. CLASS=CARRIER-ONLY.
  - The product tree is byte-identical to the certified candidate; every commit since pass 48 is bookkeeping.

Range since the predecessor's measured tip:

```
3c54eba evidence(releng): correct pass48 mergeability and evidence limits
4d40267 board(auger): releng pass48 readiness — RELEASE-019 refreshed, AUG-225 tally 77, RELEASE-023 carrier evidence
7bb1c34 evidence(releng): auger readiness pass48 — tip 9f35496 red (77-run tally), census 723/minor, GitReins absent-at-candidate, dogfood unbound (8 named paths)
624aa13 board(auger): land releng pass47 readiness carrier (stranded staged write)
```

## Semver census (re-run at this tip, not carried)

`conventional-commit-census.py /home/kara/auger v0.3.0 3c54eba` (tag peel `a0e17ab25d7f493948a1321c302574ac579a5ce5`):

| bucket | count |
|---|---|
| non_merge_total | 727 |
| feat | 36 |
| fix | 74 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other_conventional | 423 |
| non_conventional | 17 |
| recognized_conventional | 287 |
| sum_check | 727 (equals 727) |
| breaking_subjects / breaking_footers | 0 / 0 |

`bump_rule=minor`. Reconciliation vs pass 48's 723: **+4**, exactly the four bookkeeping carriers in the
range above (two `evidence(releng)`, two `board(auger)`; zero product paths). Proposal unchanged:
**v0.4.0 MINOR**, no major confirmation required (0 breaking subjects, 0 breaking footers).

## Exact-SHA CI (the blocking gate)

- `gh api repos/coding-hermes/auger/commits/3c54eba…/check-runs` → `total_count 1`, check-run
  `149025270807`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, conclusion **failure**.
- Workflow run `48509918700` (push, created 2026-12-10T08:59:26Z), job `149025270807`, failing step
  `run the gate (tests/gate.sh)`. `gh run view --log-failed` returned an empty body on this run; the
  counters below come from the job log endpoint.
- Job counters (`gh api repos/coding-hermes/auger/actions/jobs/149025270807/logs`):
  **2 failed, 779 passed, 231 skipped in 132.47s**.
- Failing identities:
  `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint` and
  `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`, both
  `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`.
- Byte-identical shape (failed/passed/skipped counters and both identities) to pass 48's run — this is the
  **same failing arm**, folded into the tally. No new product finding.
- Run-window read: latest 20 runs on the repo = **20 failure / 0 success**, every one `push` on the single
  `ci` workflow.

### FLAKY-ARM TALLY 77 → 81 (machine-derived, not hand-incremented)

Basis: push runs on `main` for workflow `363064806` created strictly after anchor run `47873274444`
(`created_at 2026-12-07T16:59:50Z`, head `d53b4a0`):

`gh api 'repos/coding-hermes/auger/actions/runs?branch=main&event=push&per_page=100'` filtered to
`created_at > 2026-12-07T16:59:50Z` → **count 81, conclusion buckets: failure 81** (0 success).
The four new runs since pass 48 are one per bookkeeping carrier, each a re-run of the same failing step:

| run | head | created |
|---|---|---|
| 48506970836 | 624aa13 | 2026-12-10T08:41:17Z |
| 48507353853 | 7bb1c34 | 2026-12-10T08:43:39Z |
| 48508516029 | 4d40267 | 2026-12-10T08:50:48Z |
| 48509918700 | 3c54eba | 2026-12-10T08:59:26Z |

Red of record for this tip: **48509918700**. This moves AUG-225's escalation evidence; the audit event is
appended to that row below.

## GitReins verdicts

- History store: `refs/gitreins/history` — **355** `verdict.json` paths (proven non-empty).
- `git -C /home/kara/auger grep -l 3c54eba0249b82d9468cc3c51e0dd76958beb5c2 refs/gitreins/history` → **rc 1,
  no hit**: measured absence of a candidate-bound verdict (not an incomplete search).
- Product-anchor leg: five verdicts graded at `d53b4a0` (`ade0b42e`, `2337c3e2`, `39692bf7`, `97437be2`,
  `28cc7853`) — **carried from pass 48, not individually re-read in this pass**; pass 48 recorded all five
  `passed=false`. **BOUND-VIA-TREE, task-scoped, not release-gate evidence.** Gate OPEN, measured negative.

## Dogfood

Newest product-walk battery remains `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, graded tree
`263cdeb`. Re-derived at this tip against the battery allowlist (`auger.py tests/ scripts/ pyproject.toml
corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`) → **8 divergent paths**:

```
auger.py
scripts/bind_row_evidence.py
skills/auger-usage/SKILL.md
skills/auger-usage/references/dogfood-spec-context-2026-12-05.md
tests/gate.sh
tests/test_auger.py
tests/test_row_evidence_binding.py
tests/test_start_project_ids.py
```

Candidate coverage **UNVERIFIED**. `auger.py` is executable product code, so this is not a docs-only delta.

## Release surface

- `git ls-remote --tags origin`: `v0.2.0` (`11e9661` → peel `f8ab77c`), `v0.3.0` (`74d9c54` → peel
  `a0e17ab`). No `v0.4.0` — tag is free.
- `gh release list --repo coding-hermes/auger`: `v0.3.0` (Latest, published 2026-10-22T22:27:48Z),
  `auger v0.2.0` (2026-09-30T21:47:14Z). No v0.4.0 release listed.

## Version hygiene

- `AUGER_VERSION = "0.3"` — `auger.py:78`.
- `docs/openapi.yaml:11` `x-auger-cli-version: '0.3'` — agrees with the uncut family.
- `CHANGELOG.md`: `## Unreleased` present and non-empty below the shipped `## v0.3` block.

## Repository-owned release tooling (cited, never invoked from this verify-only pass)

- `scripts/release.sh` (20600 bytes, mode 0775) — a driver with a nine-step inventory read from the script:
  1/9 preflight (every precondition before any mutation), 2/9 bump `AUGER_VERSION` in `auger.py`,
  3/9 promote `CHANGELOG` `## Unreleased` → `## $TAG` and re-open Unreleased, 4/9 regenerate
  `docs/openapi.yaml`, 5/9 pre-release gates (`tests/gate.sh`, forced full), 6/9 build sdist + wheel,
  7/9 sha256 of artifacts, 8/9 commit the release then tag, 9/9 push + release.
- `docs/RELEASE.md` (7616 bytes) documents driver, artifact set, rollback, post-release checks.
- Driver preflight remains a **carried PASS by tree identity** from pass 39's read-only dry-run at
  `e80770e`; both files sit inside the 0-path product delta, so re-invocation would execute identical
  bytes. Not re-run this pass.

## Blockers, in the driver's own gate order

1. **Step 1 preflight — satisfiable at measurement.** Clean tree at a tip equal to `origin/main`, tag
   `v0.4.0` free local and remote, `## Unreleased` non-empty, version surface uncut at 0.3.
2. **Step 5 pre-release gates — THE BLOCKING GATE.** Exact-SHA hosted red (`48509918700`, check-run
   `149025270807`), chronic one-arm tally **81**, zero successes in the window. PR #3 contains a proposed
   remedy and remains open; GitHub reports mergeability UNKNOWN.
3. Step 6 build / install — **UNVERIFIED** this pass (no package build run); step 5 fails first.
4. Dogfood battery unbound (8 product paths) and no candidate-bound GitReins verdict — both gates
   unmeasured at this tree by construction.

## Pull request carrying the remedy

- PR #3 `test(auger): salvage QA-AUGER-23 start-test stubs — clears the 22-run gate red`, head
  `301d52737fe486511486e248c38d9c83208275b2`, created 2026-12-09T07:15:26Z, `updatedAt` unchanged
  (2026-12-09T07:15:26Z) → **open ≈25.9 h**, `mergeable` = `UNKNOWN` (GitHub lazy compute — not evidence
  of a conflict). Its branch check is pull_request-event evidence, not green candidate CI.
- PR #2 (AUG-204) also open; not a release blocker.

## Board census (read on the working board, pre-writes)

`jq -r '.status' tasks.jsonl | sort | uniq -c` → 29 pending, 2 blocked, 1 review, 314 complete, 4 done
(350 rows, identical to pass 48's read). Max numeric event id before this pass's writes: **939**.

Release-relevant rows: `RELEASE-019` pending (rolling cut-contract), `AUG-225` pending (chronic CI red
owner), `QA-AUGER-23` pending (token-less start tests), `RELEASE-023` pending (carrier guard mechanism),
`RELEASE-022` pending (TR-251 close-out misfit), `RELEASE-021` complete.

## Hygiene measured this pass

- **Contention: quiet.** `contention-census.sh /home/kara/auger` → no cwd owner, no runner naming the
  checkout; newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json` names no
  worktree.
- **No stale lock.** `.git/index.lock` absent; working tree clean at the authority tip.
- Predecessor's carriers are all landed and pushed (`9f35496..3c54eba`), no stranded staged write found
  at pass start.

## Deployment / credential scope

- Deployed binary: `command -v auger` → exit 1, **not on PATH**. This probe does not establish whether an
  installation exists elsewhere → **UNVERIFIED** (neither proven deployed nor proven absent).
- `gh secret list --repo coding-hermes/auger` → 0 repository secrets, matching the token-less gate arm.
  Organization and environment scopes were **not inspected** → absence there UNVERIFIED.

## Decision

**NO CUT.** No tag, no release object, no version bump, no build, no product change. Every mechanical
precondition the driver checks first is satisfiable; the cut is held by the pre-release gate (step 5) and
by two unbound evidence gates (dogfood battery, candidate-bound verdict). The stored conditional release
instruction authorizes a cut when its gates pass — permission is not the blocker; the red gate is. This
lane does not cut on red.

## Wave budget

**0 of 2 spent.** The only attributable red is the token-less start tests, owned by pending `QA-AUGER-23`
with a proposed remedy in PR #3 (mergeability UNKNOWN); the merge is product-side work outside this
satellite's boundary, and `RELEASE-023` owns the carrier/guard mechanism. Dispatching a worker would
duplicate a pending row.

## Limits of this measurement (stated, not implied)

- No local full release gate run and no package build/install run this pass (step 5 refuses first).
- No candidate-bound dogfood battery; the newest battery predates the candidate by 8 product paths.
- No candidate-bound GitReins verdict exists in the searched store; the anchor leg is carried, not re-read.
- Artifact carrier CI is separate from candidate CI and is not claimed green.

## Ledger

Planned at write time: `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-09-07-38` in namespace
`auger` (the established family, mirrors keyed at 02-56-34, 03-32-40, 04-23-49, 06-31-44, 06-46-12,
06-50-18, 08-29-28).
