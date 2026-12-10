# auger readiness — pass 50 (2026-12-10)

Measured by tick `auger-releng-2026-12-10-09-39-40` — auger release-engineering satellite, verify-only.
Window: 2026-12-10T09:40Z–09:52Z. Decision: **NO CUT** (v0.4.0 MINOR proposal carried).

## Identity and anchors

- Product checkout: `/home/kara/auger`; release remote `origin` = `git@github.com:coding-hermes/auger.git`;
  default branch `main`.
- Authority tip at measurement: `141c045d8373654aa8289ddb0743ff67a4e84d8d` — HEAD == `origin/main`
  (`git fetch --no-tags origin main` exit 0; `git rev-parse HEAD origin/main` returned the same SHA);
  working tree clean.
- Predecessor measured tip (pass 49): `3c54eba0249b82d9468cc3c51e0dd76958beb5c2`.
- Product anchor (tree certified by passes 22–49): `d53b4a0444c6922f17fa5f7bb59cd060dac4790a`.
- Product-path delta anchor → tip, exclusions `.coding-hermes/`, `.gitreins/`, `evidence/`, `docs/qa`:
  `git diff --name-only d53b4a0 141c045 -- . ':!.coding-hermes' ':!.gitreins' ':!evidence' ':!docs/qa'`
  → **empty, 0 paths**.
- `cheap-idle-digest.py /home/kara/auger 3c54eba 141c045`: **product_paths 0**, 3 commits in range, all
  three classified BOOKKEEPING; rows 350 → 350; no added/removed rows; no status or defer change; no
  expired review dates; events 939 → 941 lines. **CLASS=CARRIER-ONLY.**

Range since the predecessor's measured tip:

```
141c045 board(auger): rebind RELEASE-019 structured detail to pass 49 (note-only write left it at pass 47)
2b6d048 board(auger): releng pass49 readiness — RELEASE-019 refreshed, AUG-225 tally 81
518eabd evidence(releng): auger readiness pass49 — tip 3c54eba red (81-run tally), census 727/minor, GitReins absent-at-candidate, dogfood unbound (8 named paths)
```

All three are this lane's own bookkeeping carriers (two board, one evidence). The product tree is
byte-identical to the pass-49 candidate, so the semver census is carried, not re-decided:

## Semver census (carried — bound to its original endpoint)

`conventional-commit-census.py /home/kara/auger v0.3.0 3c54eba` measured at pass 49 (tip 3c54eba):
non_merge_total **727**; feat 36, fix 74, chore 124, docs 32, test 16, ci 5, other_conventional 423,
non_conventional 17, recognized_conventional 287 (sum_check 727 = 727); breaking_subjects 0,
breaking_footers 0; `bump_rule=minor`. **Not re-run this pass** — product paths are unchanged, and the
range endpoint is the pass-49 SHA, not this tip; a current-tip recount would differ only by the three
bookkeeping carriers above. Proposal unchanged: **v0.4.0 MINOR**, no major confirmation required.

## Exact-SHA CI (the blocking gate)

- `gh api repos/coding-hermes/auger/commits/141c045…/check-runs` → `total_count 1`, check-run
  **`149041848205`**, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, conclusion
  **failure**, annotations 2.
- Workflow run **`48514762208`** (push, created 2026-12-10T09:27:44Z), failing step
  `run the gate (tests/gate.sh)`.
- Job counters read from `gh api repos/coding-hermes/auger/actions/jobs/149041848205/logs`:
  **2 failed, 779 passed, 231 skipped in 134.04s** — byte-identical counter shape to pass 49's run
  (2/779/231, 132.47s).
- Failing identities, identical to the two QA-AUGER-23 token-less start tests already owned by that row:
  `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint` and
  `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`, both
  `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`.
- Classification: **same failing arm on product-identical bytes → tally extension, not a new product
  finding.** No new row, no re-attribution.

### FLAKY-ARM TALLY 81 → 84 (machine-derived)

Basis: push runs on `main` for workflow `363064806` created strictly after anchor run `47873274444`
(`created_at 2026-12-07T16:59:50Z`), read from
`gh api 'repos/coding-hermes/auger/actions/runs?branch=main&event=push&per_page=100'` →
**count 84, conclusion bucket: failure 84, success 0**.

The three new runs since pass 49 are one per bookkeeping carrier in the range:

| run | head | created |
|---|---|---|
| 48512994754 | 518eabd | 2026-12-10T09:17:23Z |
| 48513766886 | 2b6d048 | 2026-12-10T09:21:54Z |
| 48514762208 | 141c045 | 2026-12-10T09:27:44Z |

Red of record for this tip: **48514762208**. Latest-12 read on the repo: 12/12 `failure`, all `push` on
the single `ci` workflow — zero successes in the window.

## GitReins verdicts

- History store `refs/gitreins/history` (355 verdict.json paths at pass 49, proven non-empty).
- `git -C /home/kara/auger grep -l 141c045d8373654aa8289ddb0743ff67a4e84d8d refs/gitreins/history` →
  **rc 1, no hit**: measured absence of a candidate-bound verdict (searched store, not an incomplete
  search).
- Product-anchor leg unchanged: five verdicts graded at `d53b4a0`, all `passed=false`, **carried from
  passes 48–49, not re-read this pass**. BOUND-VIA-TREE, task-scoped, not release-gate evidence. Gate
  OPEN, measured negative.

## Dogfood

Newest product-walk battery remains `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, graded
tree `263cdeb`. Re-derived at this tip against the battery allowlist (`auger.py tests/ scripts/
pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`) → **8 divergent paths**,
identical to pass 49:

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

Candidate coverage **UNVERIFIED** (executable product code in the delta, not docs-only).

## Release surface

- `git ls-remote --tags origin`: `v0.2.0` (`11e9661a…` → peel `f8ab77cd…`), `v0.3.0` (`74d9c54c…` →
  peel `a0e17ab2…`). **No `v0.4.0`** — tag free local and remote.
- `gh release list --repo coding-hermes/auger --limit 10`: `v0.3.0` (Latest, published
  2026-10-22T22:27:48Z), `auger v0.2.0` (2026-09-30T21:47:14Z). No v0.4.0 Release object.

## Version hygiene

- `AUGER_VERSION = "0.3"` — `auger.py:78`.
- `docs/openapi.yaml:11` `x-auger-cli-version: '0.3'` — agrees with the uncut family (no drift).
- `CHANGELOG.md:19` `## Unreleased` present with content below it (AUG-204 entries at 21–27); the driver's
  changelog precondition is satisfiable.

## Repository-owned release tooling (cited, never invoked from this verify-only pass)

- `scripts/release.sh` — nine-step driver: 1/9 preflight (every precondition before any mutation),
  2/9 bump `AUGER_VERSION`, 3/9 promote `## Unreleased` → `## $TAG`, 4/9 regenerate `docs/openapi.yaml`,
  5/9 pre-release gates (`tests/gate.sh`, forced full), 6/9 build sdist + wheel, 7/9 SHA256SUMS,
  8/9 commit + annotated tag, 9/9 push + release.
- `docs/RELEASE.md` — driver, artifact set (`dist/auger-X.Y.Z.tar.gz`, wheel, SHA256SUMS), rollback,
  post-release checks, documented offline upgrade cell (`scripts/upgrade-verify.sh`).
- Driver preflight remains a **carried PASS by tree identity** from pass 39's read-only dry-run at
  `e80770e`; both files sit inside the 0-path product delta, so re-invocation would execute identical
  bytes. Not re-run.

## Blockers, in the driver's own gate order

1. **Step 1 preflight — satisfiable.** Clean tree at a tip equal to `origin/main`; `v0.4.0` free local
   and remote; `## Unreleased` non-empty; version surface uncut at 0.3.
2. **Step 5 pre-release gates — THE BLOCKING GATE.** Exact-SHA hosted red (`48514762208`, check-run
   `149041848205`), chronic one-arm tally **84**, zero successes in the window.
3. Step 6 build / install — **UNVERIFIED** (no package build run this pass; step 5 refuses first).
4. Dogfood battery unbound (8 product paths) and no candidate-bound GitReins verdict — both gates
   unmeasured at this tree by construction.
5. PR #3 (`test(auger): salvage QA-AUGER-23 start-test stubs`, head
   `301d52737fe486511486e248c38d9c83208275b2`) remains **open**, `updatedAt` unchanged since
   2026-12-09T07:15:26Z → open ≈26.4 h, `mergeable` = `UNKNOWN` (GitHub lazy compute, not a conflict
   signal). PR #2 (AUG-204) also open; not a release blocker.

## Board census (working board, pre-writes)

`jq -r '.status' tasks.jsonl | sort | uniq -c` → 29 pending, 2 blocked (`AUG-180`, `AUG-185`), 1 review,
314 complete, 4 done = 350 rows, identical to pass 49. Release-relevant rows: `RELEASE-019` pending
(rolling cut-contract), `AUG-225` pending (chronic CI red owner), `QA-AUGER-23` pending (token-less start
tests), `RELEASE-023` pending (carrier-guard mechanism), `RELEASE-022` pending (TR-251 close-out misfit).

## Hygiene measured this pass

- **Contention quiet.** `contention-census.sh /home/kara/auger` → no cwd owner inside the checkout, no
  runner naming it; newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json`
  names no worktree.
- No `.git/index.lock`; working tree clean at the authority tip.
- Predecessor carriers all landed and pushed (`3c54eba..141c045`), no stranded staged write at pass start.
- Observation only (not re-measured as a finding): `RELEASE-023` describes a pre-commit guard running the
  full gate; the repository hook at `.git/hooks/pre-commit` is currently an 88-line board-lint hook with
  a 30 s boardctl timeout. The row's premise may be stale; owner keeps the decision.

## Deployment / credential scope

- `command -v auger` → exit 1; `pip show auger` → no output. **Not on PATH and not installed for this
  interpreter**; this probe does not establish whether an installation exists elsewhere (other
  interpreters, containers, fleet boxes) → **UNVERIFIED**, neither proven deployed nor proven absent.
- `gh secret list --repo coding-hermes/auger` → 0 repository secrets (pass 49 read, unchanged scope
  carried); organization and environment scopes were **not inspected** → absence there UNVERIFIED.

## Decision

**NO CUT.** No tag, no release object, no version bump, no build, no product change. The verdict is
carried, not re-decided: product paths are 0 since the certified anchor, so nothing about the cut
changed except the tip's bookkeeping and the tally. Every mechanical precondition the driver checks first
is satisfiable; the cut is held by the pre-release gate (step 5) plus two unbound evidence gates
(dogfood battery, candidate-bound verdict). This lane does not cut on red, and no owner override exists.

## Wave budget

**0 of 2 spent.** The only attributable red is the token-less start tests, owned by pending `QA-AUGER-23`
with a proposed remedy in PR #3; merging that PR is product-side work outside this satellite's boundary,
and `RELEASE-023` owns the carrier/guard mechanism. Dispatching a worker would duplicate a pending row.

## Limits of this measurement (stated, not implied)

- Semver census carried from pass 49 at endpoint `3c54eba`, not recounted at this tip (product unchanged).
- No local full release gate run and no package build/install run (step 5 refuses first).
- No candidate-bound dogfood battery; newest battery is 8 product paths behind the tip.
- No candidate-bound GitReins verdict exists in the searched store; the anchor leg is carried, not re-read.
- Carrier CI is a separate claim from candidate CI and is not asserted green here.

## Ledger

Planned at write time: `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-09-39-40` in namespace
`auger` (established family; predecessor key at the same prefix shape, pass 49).
