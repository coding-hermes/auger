# auger readiness — pass 52 (2026-12-10)

Measured by tick `auger-releng-2026-12-10-12-05-31` — auger release-engineering satellite, verify-only.
Window: 2026-12-10T12:06Z–12:2xZ. Decision: **NO CUT** (v0.4.0 MINOR proposal carried).

## Identity and anchors

- Product checkout: `/home/kara/auger`; release remote `origin` = `git@github.com:coding-hermes/auger.git`;
  default branch `main` (`git ls-remote --symref origin HEAD` → `ref: refs/heads/main`).
- Authority tip at measurement: `5a4ab6d156de16ac987662ba39825d8f1c15fd4b` — HEAD == `origin/main`
  (`git fetch origin --tags` exit 0; `git rev-parse HEAD origin/main` returned the same SHA;
  `git rev-list --left-right --count origin/main...HEAD` → `0 0`); working tree clean.
- Predecessor measured tip (pass 51): `c39de54d9d7fc7f2a5cfd600496ef9dd09059f4f`.
- Product anchor (tree certified by passes 22–50): `d53b4a0444c6922f17fa5f7bb59cd060dac4790a`.
- Product-path delta anchor → tip, exclusions `.coding-hermes/`, `.gitreins/`, `evidence/`, `docs/qa`:
  `git diff --name-only d53b4a0 5a4ab6d -- . ':!.coding-hermes' ':!.gitreins' ':!evidence' ':!docs/qa'`
  → **empty, exit 0** (0 paths).

Range since the predecessor's measured tip:

```
5a4ab6d board(auger): releng pass51 readiness — RELEASE-019 refreshed, AUG-225 tally 86
e05af2f evidence(releng): auger readiness pass51 — tip c39de54 red (86-run tally), census 727 carried,
        GitReins absent-at-candidate, dogfood unbound (8 paths)
```

Both are this lane's own bookkeeping carriers (one evidence, one board). The product tree is
byte-identical to the pass-51 candidate, so the product conclusion is carried, not re-decided.

## Sibling fires in this window (attribution, not duplication)

- Tick `auger-releng-2026-12-10-11-53-36` fired after pass 51 and **before** this fire. It left a
  ledger record only (`/project/auger/releases/2026-12-10/auger-releng-2026-12-10-11-53-36`, id
  `8391228b-c85f-4a22-a94e-df61972cf896`, written 2026-12-10T11:59:03.802Z, candidate `5a4ab6d`,
  ci_run `48538125410`, decision NO CUT, no pass attribute). It measured the same tip and the same
  run, and its own body states: "Existing RELEASE-019 and AUG-225 remain pending but were not updated
  this sweep" and "Report delivery pending."
- No board carrier, no artifact carrier, and no delivery key exist for that fire
  (`git log 5a4ab6d..origin/main` is empty; the 11-53-36 key has no `-delivery` sibling).
- Classification: **carrier-less corroborating sibling**, not a prior firing of this tick (tick ids
  differ). This fire is the one that lands the board carrier and the delivery, so the state that
  sibling left unrefreshed is closed here rather than re-measured from scratch. Its two readings
  (tally 87, census 734) are independently re-derived below and agree.

## Semver census

`conventional-commit-census.py /home/kara/auger v0.3.0 5a4ab6d` → non_merge_total **734**;
feat 36, fix 74, chore 124, docs 32, test 16, ci 5, other_conventional 430, non_conventional 17,
recognized_conventional 287 (`sum_check 734` = 734); `breaking_subjects 0`, `breaking_footers 0`;
**`bump_rule=minor`**.

Reconciliation with the carried figure: pass 49 measured **727** at its endpoint `3c54eba`; the seven
commit objects between `3c54eba` and `5a4ab6d` (`4d40267`, `7bb1c34`, `3c54eba`'s successors through
`5a4ab6d`) are all bookkeeping carriers, so 727 → 734 is **endpoint advance, not drift**. The
`other_conventional` bucket is dominated by board/evidence/foreman subjects (`board=314`,
`evidence=37`, `foreman=26`, `lifecycle=19`, `dogfood=13`, `qa=12`), i.e. bookkeeping by subject and
by changed paths. No breaking marker exists in the range, so **no major confirmation is owed**.

Proposal unchanged: **v0.4.0 MINOR**.

## Exact-SHA CI (the blocking gate)

- `gh api repos/coding-hermes/auger/commits/5a4ab6d…/check-runs` → `total_count 1`, check-run
  **`149122795457`**, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, conclusion
  **failure**.
- Workflow run **`48538125410`** (push, created 2026-12-10T11:42:39Z, started 11:42:43Z, completed
  11:45:05Z); failing step `run the gate (tests/gate.sh)`.
- Job counters read from the job log:
  **2 failed, 779 passed, 231 skipped in 122.96s** — byte-identical counter shape to passes 49/50/51
  (2/779/231; 132.47s / 134.04s / 124.60s), i.e. the same failing arm.
- Failing identities unchanged: `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`
  and `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`, both
  `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`.
- Classification: **same failing arm on product-identical bytes → tally extension, not a new product
  finding.** No new row, no re-attribution. The tally moved (86 → 87), so it is restated on its
  owning row `AUG-225` this pass by audit event.

### FLAKY-ARM TALLY 86 → 87 (machine-derived)

Basis: push runs on `main` for workflow `363064806` created strictly after anchor run `47873274444`
(`created_at 2026-12-07T16:59:50Z`, head `d53b4a0`), read from
`gh api 'repos/coding-hermes/auger/actions/runs?branch=main&event=push&per_page=100'` →
**count 87, conclusion bucket: failure 87, success 0**.

The one new run since pass 51 is the pass-51 board carrier itself:

| run | head | created | conclusion |
|---|---|---|---|
| 48538125410 | 5a4ab6d | 2026-12-10T11:42:39Z | failure |

Red of record for this tip: **48538125410** / check-run `149122795457`. Branch-scoped latest-6 read:
6/6 `failure`, all `push` on the single `ci` workflow — zero successes in the window.

## GitReins verdicts

- History store `refs/gitreins/history`, positive control this pass: **355 `verdict.json` paths**
  (`git ls-tree -r --name-only refs/gitreins/history | grep -c`) — store proven non-empty.
- `git grep -l 5a4ab6d156de16ac987662ba39825d8f1c15fd4b refs/gitreins/history` → **rc 1, no hit**:
  measured absence of a candidate-bound verdict (searched store, not an incomplete search).
- Product-anchor leg unchanged: five verdicts graded at `d53b4a0`, all `passed=false`, **carried from
  passes 48–51, not re-read this pass**. BOUND-VIA-TREE, task-scoped, not release-gate evidence.
  Gate OPEN, measured negative.

## Dogfood

Newest product-walk battery remains `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, graded
tree `263cdeb3cdc9cbc70e02116a12d5bbf50bcf56ba`. Re-derived at this tip against the battery allowlist
(`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`) →
**8 divergent paths**, identical to passes 49–51:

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
- Local tag objects are annotated and identical to the forge refs (same object ids). No local/remote
  tag divergence.
- `gh release list --repo coding-hermes/auger --limit 10`: `v0.3.0` (Latest, published
  2026-10-22T22:27:48Z), `auger v0.2.0` (2026-09-30T21:47:14Z). No v0.4.0 Release object.

## Version hygiene

- `AUGER_VERSION = "0.3"` — `auger.py:78`.
- `docs/openapi.yaml:11` `x-auger-cli-version: '0.3'` — agrees with the uncut family (no drift).
- `CHANGELOG.md:19` `## Unreleased` present and non-empty; the driver's changelog precondition is
  satisfiable.

## Repository-owned release tooling (cited, never invoked from this verify-only pass)

Re-confirmed present at this tip (an earlier probe in this pass read them from the wrong CWD and
answered "no such file"; re-probed from the repository root):

- `scripts/release.sh` (20600 bytes) — nine-step driver: 1/9 preflight (every precondition before any
  mutation), 2/9 bump `AUGER_VERSION`, 3/9 promote `## Unreleased` → `## $TAG` and re-open, 4/9
  regenerate `docs/openapi.yaml`, 5/9 pre-release gates (`tests/gate.sh`, forced full), 6/9 build
  sdist + wheel, 7/9 SHA256SUMS, 8/9 commit + annotated tag, 9/9 push + release.
- `docs/RELEASE.md` (7616 bytes) — driver, artifact set, rollback, post-release checks, documented
  offline upgrade cell; `scripts/upgrade-verify.sh` (9242 bytes).
- Driver preflight remains a **carried PASS by tree identity** from pass 39's read-only dry-run at
  `e80770e`: all three files sit inside the 0-path product delta, so re-invocation would execute
  identical bytes. The driver mutates the dist tree and offers no dry-run mode, so a verify-only pass
  cites it and does not invoke it.

## Blockers, in the driver's own gate order

1. **Step 1 preflight — satisfiable.** Clean tree at a tip equal to `origin/main`; `v0.4.0` free local
   and remote; `## Unreleased` non-empty; version surface uncut at 0.3.
2. **Step 5 pre-release gates — THE BLOCKING GATE.** Exact-SHA hosted red (`48538125410`, check-run
   `149122795457`), chronic one-arm tally **87**, zero successes in the window.
3. Step 6 build / install — **UNVERIFIED** (no package build run this pass; step 5 refuses first).
4. Dogfood battery unbound (8 product paths) and no candidate-bound GitReins verdict — both gates
   unmeasured at this tree by construction.
5. PR #3 (`test(auger): salvage QA-AUGER-23 start-test stubs`, head
   `301d52737fe486511486e248c38d9c83208275b2`) remains **OPEN**, `updatedAt` unchanged since
   2026-12-09T07:15:26Z (≈29.0 h), `mergeable` **MERGEABLE** on this read. It can land; it has not.
   PR #2 (AUG-204) also open (`mergeable` UNKNOWN this read); not a release blocker.

## Board census (working board, pre-writes)

`jq -r '.status' tasks.jsonl | sort | uniq -c` → 29 pending, 2 blocked (`AUG-180`, `AUG-185`), 1 review,
314 complete, 4 done = 350 rows, identical to passes 49–51 (cheap-idle comparison: no status, defer or
review-date change since the pass-51 digest). `boardctl validate` → `RESULT: OK` (214 inherited
warnings, same count as pass 51; no new-class warning introduced). Release-relevant rows: `RELEASE-019`
pending (rolling cut-contract), `AUG-225` pending (chronic CI red owner), `QA-AUGER-23` pending
(token-less start tests), `RELEASE-023` pending (carrier-guard mechanism), `RELEASE-022` pending
(TR-251 close-out misfit). Max numeric event id before this pass's writes: **945**.

## Hygiene measured this pass

- **Contention quiet.** `contention-census.sh /home/kara/auger` → no runner (guard, test binary,
  build) names the checkout; the `/home/kara/auger` cwd holders are this probe's own shell plus the
  board's long-running helpers, which the census classifies as the probe TARGET, and the
  `.coding-hermes/board` cwd holders are board helpers, not product runners. Newest wave manifest
  `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no
  worktree.
- No `.git/index.lock`; working tree clean at the authority tip.
- Predecessor carriers all landed and pushed (`c39de54..5a4ab6d`); no stranded staged write at pass
  start.
- `core.hooksPath` unset → repository hook runs; the pre-commit path is the board-lint wrapper that
  chains the GitReins guard, and its bookkeeping-commit cost is recorded under `RELEASE-023`.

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
with the remedy written as PR #3 (MERGEABLE). Merging that PR is product-side work outside this
satellite's boundary, and `RELEASE-023` owns the carrier/guard mechanism. Dispatching a worker would
duplicate a pending row.

## Limits of this measurement (stated, not implied)

- No local full release gate run and no package build/install run (step 5 refuses first).
- No candidate-bound dogfood battery; newest battery is 8 product paths behind the tip.
- No candidate-bound GitReins verdict exists in the searched store; the anchor leg is carried, not
  re-read.
- Carrier CI is a separate claim from candidate CI and is not asserted green here.
- Deployed-binary staleness is UNMEASURED (no installed binary found on PATH; wider scope not probed).
- The sibling fire `11-53-36` was read from its ledger record, not re-executed; its readings agree with
  this pass's independent re-derivations (tally 87, census 734).

## Ledger

Planned at write time: `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-12-05-31` in namespace
`auger` (established family; predecessor keys at the same prefix shape, passes 49–51), plus its
`-delivery` sibling.
