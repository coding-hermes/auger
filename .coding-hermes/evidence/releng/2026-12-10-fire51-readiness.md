# auger readiness — pass 51 (2026-12-10)

Measured by tick `auger-releng-2026-12-10-11-05-47` — auger release-engineering satellite, verify-only.
Window: 2026-12-10T11:05Z–11:18Z. Decision: **NO CUT** (v0.4.0 MINOR proposal carried).

## Identity and anchors

- Product checkout: `/home/kara/auger`; release remote `origin` = `git@github.com:coding-hermes/auger.git`;
  default branch `main` (`git ls-remote --symref origin HEAD` → `ref: refs/heads/main`).
- Authority tip at measurement: `c39de54d9d7fc7f2a5cfd600496ef9dd09059f4f` — HEAD == `origin/main`
  (`git fetch --no-tags origin main` exit 0; `git rev-parse HEAD origin/main FETCH_HEAD` returned the
  same SHA three times); working tree clean.
- Predecessor measured tip (pass 50): `141c045d8373654aa8289ddb0743ff67a4e84d8d`.
- Product anchor (tree certified by passes 22–50): `d53b4a0444c6922f17fa5f7bb59cd060dac4790a`.
- Product-path delta anchor → tip, exclusions `.coding-hermes/`, `.gitreins/`, `evidence/`, `docs/qa`:
  `git diff --name-only d53b4a0 c39de54 -- . ':!.coding-hermes' ':!.gitreins' ':!evidence' ':!docs/qa'`
  → **empty, exit 0** (0 paths).

Range since the predecessor's measured tip:

```
c39de54 board(auger): releng pass50 readiness — RELEASE-019 refreshed, AUG-225 tally 84
6c0f478 evidence(releng): auger readiness pass50 — tip 141c045 red (84-run tally), census 727 carried,
        GitReins absent-at-candidate, dogfood unbound (8 paths)
```

Both are this lane's own bookkeeping carriers (one board, one evidence). The product tree is
byte-identical to the pass-50 candidate, so the semver census is carried, not re-decided.

## Semver census (carried — bound to its original endpoint)

`conventional-commit-census.py /home/kara/auger v0.3.0 3c54eba` measured at pass 49 (tip `3c54eba`):
non_merge_total **727**; feat 36, fix 74, chore 124, docs 32, test 16, ci 5, other_conventional 423,
non_conventional 17, recognized_conventional 287 (sum_check 727 = 727); breaking_subjects 0,
breaking_footers 0; `bump_rule=minor`. **Not re-run this pass** — product paths are unchanged, and the
range endpoint is the pass-49 SHA, not this tip. Proposal unchanged: **v0.4.0 MINOR**; no breaking
marker exists in the range, so no major confirmation is owed.

## Exact-SHA CI (the blocking gate)

- `gh api repos/coding-hermes/auger/commits/c39de54…/check-runs` → `total_count 1`, check-run
  **`149078426212`**, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, conclusion
  **failure**, annotations 2.
- Workflow run **`48525323725`** (push, created 2026-12-10T10:28:20Z), failing step
  `run the gate (tests/gate.sh)`.
- Job counters read from `gh api repos/coding-hermes/auger/actions/jobs/149078426212/logs`:
  **2 failed, 779 passed, 231 skipped in 124.60s** — byte-identical counter shape to passes 49 and 50
  (2/779/231; 132.47s / 134.04s).
- Failing identities, identical to the two QA-AUGER-23 token-less start tests already owned by that row:
  `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint` and
  `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`, both
  `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`.
- Classification: **same failing arm on product-identical bytes → tally extension, not a new product
  finding.** No new row, no re-attribution. The tally was restated on its owning row AUG-225 this pass
  because it MOVED (audit event appended).

### FLAKY-ARM TALLY 84 → 86 (machine-derived)

Basis: push runs on `main` for workflow `363064806` created strictly after anchor run `47873274444`
(`created_at 2026-12-07T16:59:50Z`), read from
`gh api 'repos/coding-hermes/auger/actions/runs?branch=main&event=push&per_page=100'` →
**count 86, conclusion bucket: failure 86, success 0**.

The two new runs since pass 50 are one per bookkeeping carrier in the range:

| run | head | created |
|---|---|---|
| 48517965093 | 6c0f478 | 2026-12-10T09:46:07Z |
| 48525323725 | c39de54 | 2026-12-10T10:28:20Z |

Red of record for this tip: **48525323725**. Latest-6 read on the branch: 6/6 `failure`, all `push`
on the single `ci` workflow — zero successes in the window. Note `gh run list --commit 6c0f478` answered
EMPTY while the branch-scoped list carried run 48517965093 for that SHA: a headSha filter read as
absence would have undercounted the tally by one; the branch list is the basis used here.

## GitReins verdicts

- History store `refs/gitreins/history`, positive control this pass: **355 `verdict.json` paths**
  (`git ls-tree -r --name-only refs/gitreins/history | grep -c`) — store proven non-empty.
- `git -C /home/kara/auger grep -l c39de54d9d7fc7f2a5cfd600496ef9dd09059f4f refs/gitreins/history`
  → **rc 1, no hit**: measured absence of a candidate-bound verdict (searched store, not an incomplete
  search). Same result at the pass-50 tip `141c045`.
- Product-anchor leg unchanged: five verdicts graded at `d53b4a0`, all `passed=false`, **carried from
  passes 48–50, not re-read this pass**. BOUND-VIA-TREE, task-scoped, not release-gate evidence. Gate
  OPEN, measured negative.

## Dogfood

Newest product-walk battery remains `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, graded
tree `263cdeb3cdc9cbc70e02116a12d5bbf50bcf56ba`. Re-derived at this tip against the battery allowlist
(`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`) →
**8 divergent paths**, identical to passes 49 and 50:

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
  peel `a0e17ab2…`). **No `v0.4.0`** — tag free local (`git tag -l`) and remote.
- Local tag objects are annotated and identical to the forge refs (same object ids); `git cat-file -t`
  both tags → `tag`. No local/remote tag divergence.
- `gh release list --repo coding-hermes/auger --limit 10`: `v0.3.0` (Latest, published
  2026-10-22T22:27:48Z), `auger v0.2.0` (2026-09-30T21:47:14Z). No v0.4.0 Release object.

## Version hygiene

- `AUGER_VERSION = "0.3"` — `auger.py:78`.
- `docs/openapi.yaml:11` `x-auger-cli-version: '0.3'` — agrees with the uncut family (no drift).
- `CHANGELOG.md:19` `## Unreleased` present; the driver's changelog precondition is satisfiable.

## Repository-owned release tooling (cited, never invoked from this verify-only pass)

- `scripts/release.sh` — nine-step driver: 1/9 preflight (every precondition before any mutation),
  2/9 bump `AUGER_VERSION`, 3/9 promote `## Unreleased` → `## $TAG`, 4/9 regenerate `docs/openapi.yaml`,
  5/9 pre-release gates (`tests/gate.sh`, forced full), 6/9 build sdist + wheel, 7/9 SHA256SUMS,
  8/9 commit + annotated tag, 9/9 push + release.
- `docs/RELEASE.md` — driver, artifact set (`dist/auger-X.Y.Z.tar.gz`, wheel, SHA256SUMS), rollback,
  post-release checks, documented offline upgrade cell (`scripts/upgrade-verify.sh`).
- Driver preflight remains a **carried PASS by tree identity** from pass 39's read-only dry-run at
  `e80770e`; both files sit inside the 0-path product delta, so re-invocation would execute identical
  bytes. Not re-run. The dry-run mutates the dist tree and offers no dry-run mode, so a verify-only
  pass cites it and does not invoke it.

## Blockers, in the driver's own gate order

1. **Step 1 preflight — satisfiable.** Clean tree at a tip equal to `origin/main`; `v0.4.0` free local
   and remote; `## Unreleased` non-empty; version surface uncut at 0.3.
2. **Step 5 pre-release gates — THE BLOCKING GATE.** Exact-SHA hosted red (`48525323725`, check-run
   `149078426212`), chronic one-arm tally **86**, zero successes in the window.
3. Step 6 build / install — **UNVERIFIED** (no package build run this pass; step 5 refuses first).
4. Dogfood battery unbound (8 product paths) and no candidate-bound GitReins verdict — both gates
   unmeasured at this tree by construction.
5. PR #3 (`test(auger): salvage QA-AUGER-23 start-test stubs`, head
   `301d52737fe486511486e248c38d9c83208275b2`) remains **OPEN**; `updatedAt` unchanged since
   2026-12-09T07:15:26Z (≈28.1 h). **`mergeable` moved UNKNOWN → MERGEABLE** since pass 50, so the
   earlier "lazily computed" reading is resolved: the PR is genuinely mergeable and unmerged, not
   conflicting. PR #2 (AUG-204) also open; not a release blocker.

## Board census (working board, pre-writes)

`jq -r '.status' tasks.jsonl | sort | uniq -c` → 29 pending, 2 blocked (`AUG-180`, `AUG-185`), 1 review,
314 complete, 4 done = 350 rows, identical to passes 49 and 50. `boardctl validate` → `RESULT: OK`
(214 inherited warnings, same vintage as pass 50; no new-class warning introduced by this pass).
Release-relevant rows: `RELEASE-019` pending (rolling cut-contract), `AUG-225` pending (chronic CI red
owner), `QA-AUGER-23` pending (token-less start tests), `RELEASE-023` pending (carrier-guard mechanism),
`RELEASE-022` pending (TR-251 close-out misfit). Deferred rows: `AUG-160` and `AUG-192`, both review
date 2026-12-22 — not due.

## Hygiene measured this pass

- **Contention quiet.** `contention-census.sh /home/kara/auger` → no cwd owner inside the checkout, no
  runner naming it; newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json`
  (mtime 2026-12-07 17:08:09) names no worktree.
- No `.git/index.lock`; working tree clean at the authority tip.
- `core.hooksPath` unset → default hooks; `.git/hooks/pre-commit` is the 88-line board-lint hook
  (30 s boardctl timeout), **not** the full-gate guard RELEASE-023 describes. Carriers landed normally
  on this pass; the observation stands as previously recorded (row premise may be stale; owner keeps
  the decision).
- Predecessor carriers all landed and pushed (`141c045..c39de54`), no stranded staged write at pass
  start; pass-50 artifact digest re-verified byte-identical to the row's recorded sha256
  (`9758ea6b…`).

## Deployment / credential scope

- `command -v auger` → exit 1; **not on PATH for this shell**. This probe does not establish whether an
  installation exists elsewhere (other interpreters, containers, fleet boxes) → **UNVERIFIED**, neither
  proven deployed nor proven absent. Deployed-binary staleness therefore **UNMEASURED**.
- `gh secret list --repo coding-hermes/auger` → 0 repository secrets (pass-49 read; unchanged scope
  carried). Organization and environment scopes were **not inspected** → absence there UNVERIFIED.

## Decision

**NO CUT.** No tag, no release object, no version bump, no build, no product change. The verdict is
carried, not re-decided: product paths are 0 since the certified anchor, so nothing about the cut
changed except the tip's bookkeeping and the tally. Every mechanical precondition the driver checks
first is satisfiable; the cut is held by the pre-release gate (step 5) plus two unbound evidence gates
(dogfood battery, candidate-bound verdict). The stored conditional release instruction authorizes a cut
when its gates pass, so permission is not the blocker — the red gate is. This lane does not cut on red,
and no owner override exists.

## Wave budget

**0 of 2 spent.** The only attributable red is the token-less start tests, owned by pending `QA-AUGER-23`
with a proposed remedy in PR #3 (now reported MERGEABLE). Merging that PR is product-side work outside
this satellite's boundary, and `RELEASE-023` owns the carrier/guard mechanism. Dispatching a worker
would duplicate a pending row.

## Limits of this measurement (stated, not implied)

- Semver census carried from pass 49 at endpoint `3c54eba`, not recounted at this tip (product unchanged).
- No local full release gate run and no package build/install run (step 5 refuses first).
- No candidate-bound dogfood battery; newest battery is 8 product paths behind the tip.
- No candidate-bound GitReins verdict exists in the searched store; the anchor leg is carried, not re-read.
- Carrier CI is a separate claim from candidate CI and is not asserted green here.
- Deployed-binary staleness is UNMEASURED (no installed binary found on PATH; wider scope not probed).

## Ledger

Planned at write time: `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-11-05-47` in namespace
`auger` (established family; predecessor keys at the same prefix shape, passes 49–50).
