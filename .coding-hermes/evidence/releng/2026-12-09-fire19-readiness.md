# auger releng readiness — pass 19 (tick auger-releng-2026-12-09-10-18-41)

Measured by tick auger-releng-2026-12-09-10-18-41 (releng satellite, verify-only).
Host clock reading at measurement start: 2026-12-09T10:2xZ.

## Verdict

**NO CUT.** Candidate is still blocked on the exact-SHA hosted gate, which remains red at the
current tip. The mechanical unblock (a test-only fixture fix) exists as a green, mergeable
pull request; landing it belongs to the owning QA row, not to this lane.

Proposal carried unchanged: **v0.4.0 (MINOR)** from v0.3.0. No breaking marker was found, so no
owner confirmation for a major bump is required. No tag, release object, version bump, or
product change was written by this pass.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (derived from `git remote -v`, not the folder name) |
| Default branch | `main` |
| Candidate / tip | `8cb69bd7741ecd3eba4992b1000ce21d685f3f8f` == `origin/main` (both sides `rev-parse`d this pass; local ahead 0 / behind 0) |
| Last certified product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| Product-path delta anchor→tip | **0 paths** (`git diff --name-only` with `.coding-hermes`, `.gitreins`, `releng`, `reports`, `evidence` excluded) |
| Product-path delta fire15 tip→tip | **0 paths** (`de77d79898ca16baa2ae2ab409a5e37565978717` → tip) |
| Release surface | origin tags `v0.2.0` (peel `f8ab77cd`), `v0.3.0` (annotated object `74d9c54` → peel `a0e17ab`) only; forge releases `v0.3.0` Latest (2026-10-22T22:27:48Z, assets `auger-0.3-py3-none-any.whl`, `auger-0.3.tar.gz`, `SHA256SUMS`) and `v0.2.0`. No `v0.4.0` tag or release anywhere; no sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (auger.py:78 at the tip) and `x-auger-cli-version: '0.3'` (docs/openapi.yaml:11) — consistent with the v0.3.0 family. `info.version 0.1.0` is the separate API contract axis. |
| Release tooling | `scripts/release.sh` + `docs/RELEASE.md` tracked at the tip (repository-owned path; no Makefile or goreleaser target) |

Because the product-path delta from the last certified anchor is empty, the census and gate
readings below are carried at a byte-identical product tree rather than treated as new work.

## Gate readings (each bound to the exact SHA)

1. **Exact-SHA hosted CI — RED.** `gh api repos/coding-hermes/auger/commits/8cb69bd…/check-runs`
   returns exactly one check-run: id `148151958744`, name `gate (tests/gate.sh — live
   DuckBrain/JEV arms skipped)`, conclusion `failure`, completed 2026-12-09T08:24:55Z, workflow
   run `48260232272` (push, 2026-12-09T08:22:28Z).
   Job step table read this pass: every setup step success, the step **"run the gate
   (tests/gate.sh)"** FAILED, docs-check/live-arms skipped. Job log summary line:
   `2 failed, 779 passed, 231 skipped in 121.69s`. Failing nodes named in the same log:
   `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint` and
   `::test_start_with_empty_seed_never_calls_remember`, both
   `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`.
   The lint arm in the same job printed `All checks passed!`.
   **Classification: same known arm, not a new product finding** (identical step name plus
   byte-identical counters to the prior passing passes' reading of this arm).

2. **FLAKY-ARM TALLY — MOVED (escalation-grade).** Recounted this pass from
   `gh run list --branch main --limit 45`: **24 consecutive failed runs** after the last success
   `47806059951` (`2730289`, 2026-12-07T11:02:26Z). Prior passes recorded 22; the run id of record
   is now `48260232272` at the current tip. Every one of these runs covers a product-identical
   tree, so this is one arm, measured 24 times, not 24 findings.

3. **Local fail-first / fixed pair — FRESH THIS PASS at the tip** (hermetic `HOME` with no token
   file, `DUCKBRAIN_API_KEY` unset, scratch detached worktree at `8cb69bd`, `PYTHONPATH` pinned
   to that worktree, repository `.venv` python 3.11.15):
   - pre-patch: `2 failed` — `SystemExit: no DuckBrain token …` raised at `auger.py:562`;
   - post-patch (the pull-request branch's `tests/test_auger.py` version checked out into the
     scratch worktree only): `2 passed`.
   This reproduces the hosted mechanism locally and proves the fix clears it. It is the reason
   the red is attributed to the fixture (a stub that no longer matches the production seam)
   rather than to product behaviour.

4. **Pull request carrying the fix — OPEN, green, mergeable.** `coding-hermes/auger#3`,
   head `releng/qa-auger-23-salvage` @ `301d52737fe486511486e248c38d9c83208275b2`, base `main`,
   `mergeable: MERGEABLE`, `mergedAt: null`, one commit, +13/−1 in `tests/test_auger.py`.
   Branch-head gate `48250467987` / check-run `148119291939` = success. **A green branch run is
   not green main**; main at the tip is red until this lands and a post-merge run succeeds.
   This lane does not merge (satellite boundary); the merge plus post-merge green run is the
   remaining acceptance on the owning row.

5. **GitReins verdicts — no passing candidate-bound verdict.** `refs/gitreins/history` holds 355
   `verdict.json` paths; `git grep` for the full 40-character candidate SHA returns **no hit**.
   The newest verdicts remain the 2026-12-07 set graded at `d53b4a0`; the release-relevant one
   (AUG-223, run `ade0b42e`) reads `passed=false` with the disclosed review-state contamination
   and a needs-review cap, so it is not a passing release verdict. With a zero product-path
   delta the class stays BOUND-VIA-ANCESTOR DEGRADED — carried, not upgraded.

6. **Dogfood battery — STALE, named standing gap.** Newest product-walk battery anchor
   `263cdeb`; the acceptance-allowlist diff `263cdeb..8cb69bd` over `auger.py tests/ scripts/
   pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/` returns 8 shipped
   paths (`auger.py`, `scripts/bind_row_evidence.py`, `skills/auger-usage/SKILL.md`,
   `skills/auger-usage/references/dogfood-spec-context-2026-12-05.md`, `tests/gate.sh`,
   `tests/test_auger.py`, `tests/test_row_evidence_binding.py`,
   `tests/test_start_project_ids.py`). A clean-machine install battery is a different class and
   does not upgrade a product walk.

7. **Publisher preflight — carried green, not re-run.** Fire15's read-only dry run at `de77d79`
   with the repository's own `.venv` on PATH passed all nine preflight checks (tag free, version
   bump 0.3 → 0.4.0, changelog promotable, gh authenticated). The product-path delta
   `de77d79..tip` is **0**, so the reading stands at this tree; it was deliberately not re-run
   from a verify-only pass (the dry run rewrites the dist tree).

8. **Semver census — re-run fresh this pass** with the packaged helper over
   `v0.3.0` peel `a0e17ab..8cb69bd`: 665 non-merge commits, `feat` 36, `fix` 74, `test` 16,
   `ci` 5, `docs` 28, `chore` ~124 plus the fleet bookkeeping subjects, `other_conventional` 366,
   `non_conventional` 16; `breaking_subjects=0`, `breaking_footers=0`; sum_check 665/665.
   **bump_rule=minor → v0.4.0.**

9. **Deployed-binary staleness.** No `auger` console script on PATH in this pass's environment;
   no process holds an auger checkout cwd (`ls -l /proc/*/cwd` filtered on the repo root and
   `<repo>-wt-` siblings returned nothing) and no live gate/pytest/judge runner matched. No
   deployed release artifact exists to compare against, so deployment freshness is
   **UNVERIFIED** rather than stale-or-current.

10. **Checkout contention.** CWD sweep and runner `pgrep` (filtered to this checkout) are empty.
    Newest wave manifest under `.coding-hermes/waves/` has mtime 2026-12-07T17:08 — aged, no live
    wave. No competing guard, judge, or battery owns this checkout.

## Ordered blockers (driver gate order, from `scripts/release.sh`'s preflight sequence)

1. Clean-tree precondition — **not met** for a cut from this shared checkout: one inherited staged
   row edit (see below). It is bookkeeping, not product, and the cut's own prep work would need a
   clean product tree anyway.
2. Exact-SHA gate green — **not met** (blocker 1 above; one merge away).
3. Passing candidate-bound GitReins verdict — **not met** (blocker 5 above).
4. Current dogfood product-walk battery — **not met** (blocker 6 above).
5. Authorization — unchanged; the minor bump is the recorded proposal and does not need new
   owner confirmation, but a cut cannot proceed while 2–4 are open.

## What this lane did not do, and why

- Did not merge PR #3: satellite boundary; the QA row owns the transition and the post-merge
  re-run.
- Did not bump `AUGER_VERSION` or promote the changelog: landing them alone would make every
  build from the default branch advertise an unreleased version while the cut is blocked.
- Did not re-run the publisher dry run or the full suite: product tree byte-identical to the
  trees those readings were taken on, and the hosted exact-SHA job is the authority for the red.
- Wave budget 2 unspent: the only attributable red is already owned by a pending row at the same
  file; dispatching a worker there would be a duplicate dispatch.

## Lane-hygiene observation (recorded, not a product finding)

Five ledger keys of the `/project/auger/releases/` family for ticks after `08-11-18`
(`08-30-38`, `09-06-57`, `09-21-07`, `09-35-25`, `09-48-19`) exist with **no board carrier
commit** — the last board commit on this repo is tick `08-11-18`'s `8cb69bd`. Those fires
carried the same NO CUT reading without landing it. This pass lands the owed carrier, including
the row write that tick `08-50-01` left staged and unattributed.
