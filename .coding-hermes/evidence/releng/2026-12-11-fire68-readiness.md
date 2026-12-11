# auger — release readiness, pass 68

Measured by tick `auger-releng-2026-12-11-14-18-17` (verify-only satellite; no development, no cut).
Measurement clock: 2026-12-11T14:23:07Z (`date -u`). All SHAs resolved with `git rev-parse` at read time.

## Identity

| field | value |
|---|---|
| product root | /home/kara/auger (git root) |
| authority remote | `coding-hermes/auger` = `git@github.com:coding-hermes/auger.git` (origin, fetch and push) |
| default branch | `main` |
| fetched tip (authority) | `6bc4e8912188ad119cd2df31691a6f573d6c4f2b` (fetch exit 0) |
| board | `.coding-hermes/board/tasks.jsonl` at the authority tip, 354 rows: 33 pending / 2 blocked / 1 review / 314 complete / 4 done |
| lane stand-in workdir | /home/kara/.hermes/stand-in/releng-lane/auger (not a git root; all git/gs work done with `-C /home/kara/auger` or in a linked worktree) |

## Decision

**NO CUT.** v0.4.0 stays proposed, not tagged and not released.

- The exact-SHA hosted gate is RED at the tip (run `48794785097`), failing on the same arm already owned by
  QA-AUGER-23 / AUG-225.
- No candidate-bound GitReins PASS exists (5 verdicts at the product candidate, all `passed=false`).
- Dogfood coverage of the candidate is UNVERIFIED (carried).
- This lane is verify-only: it could not cut even with authorization, and no authorization is recorded.

## Product delta — carried candidate

| probe | result |
|---|---|
| candidate (last certified product tree) | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` |
| product anchor (`d53b4a0…` lineage) | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| product-path delta `30cbe04..6bc4e89` | **0 paths**, exit 0, empty output (exclusions `.coding-hermes`, `.gitreins`, `releng`, `reports`, `docs/release-readiness`) |
| full delta | 13 bookkeeping commits (releng evidence + board carriers) |

The product tree at the tip is byte-identical to the certified candidate over the excluded set, so the
pass-67 verdict is **carried**, bound to its original endpoint. This is a carry fire: no re-decision on
semver, no new finding, and the red below is a tally extension, not a new defect class.

## Census (re-derived at the tip)

Range `v0.3.0^{}` (`a0e17ab25d7f493948a1321c302574ac579a5ce5`) .. `6bc4e89…`, non-merge commits,
produced by the lane's conventional-commit census script (exit 0):

| bucket | count |
|---|---|
| non-merge total | **767** |
| feat | 36 |
| fix | 75 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other conventional (board/evidence/foreman/lifecycle/dogfood/qa/wip/housekeeping) | 462 |
| non-conventional | 17 |
| recognized_conventional (subtotal) | 288 |
| breaking subjects | 0 |
| breaking footers | 0 |
| sum_check | 767 / 767 |

`bump_rule=minor` → **v0.4.0** stands (unchanged since pass 63). The +3 non-merge over pass 67's 764 are
exactly the three bookkeeping carriers landed since that measurement (run tally +3, see below).
Absence of breaking markers is not proof of API compatibility; no structural breaking review was reopened
because the product paths did not move.

## Exact-SHA hosted CI

| field | value |
|---|---|
| tip run | `48794785097` (event push, `main`, created 2026-12-11T13:43:04Z, conclusion failure) |
| job | `150016951784` — `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)` |
| failing step | step 8, `run the gate (tests/gate.sh)` |
| counters | 2 failed / 782 passed / 231 skipped in 119.54s |
| named failures | `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint` and `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`, both `SystemExit: no DuckBrain token` |

The step counters are byte-identical to passes 63–67 (`2 / 782 / 231`); only wall time moves. This is the
**same failing arm on product-identical bytes**, so it folds into the chronic one-arm tally.

Prior receipt at the previous tip, for continuity: run `48787679636` / job `149992196599` at `cd5ea56…`.

### Chronic push-run tally

`gh run list --repo coding-hermes/auger --workflow ci.yml --branch main --limit 300` (exit 0), pushed runs
created after 2026-12-07T16:59:50Z:

| metric | value |
|---|---|
| runs in window | **116** |
| failure | 116 |
| success | 0 |
| other (cancelled/queued) | 0 |
| oldest / newest | 2026-12-07T17:35:58Z / 2026-12-11T13:43:04Z |

Moves 113 → 116; the three new runs are the pass-66 evidence carrier (`7a881c4`), its pointer refresh
(`fb2269f`) and the current tip (`6bc4e89`), all on bookkeeping-only trees.

## GitReins

| store / probe | result |
|---|---|
| verdict at the tip `6bc4e89…` | **ABSENT** — `git grep -l <sha> refs/gitreins/history` exit 1, no output |
| positive control `30cbe04…` | 12 paths across 5 runs (`git grep -l`, exit 0) → the store is readable, absence at the tip is real |
| `4ea266e3` | commit `30cbe04`, `passed=false`, `pass_class=degraded` |
| `7bb445de` | commit `30cbe04`, `passed=false`, `pass_class=degraded` |
| `93aa76e0` | commit `30cbe04`, `passed=false`, `pass_class=degraded` |
| `a7de83f1` | commit `30cbe04`, `passed=false`, `pass_class=judged` |
| `d9367b09` | commit `4d83ba8a74a95d3a0aae1d2d1e8bfc6f9dce6cf1`, `passed=false`, `pass_class=judged` |

No candidate-bound PASS. A degraded verdict is not a clean pass and a red is not a green; the
review-state-contamination explanation of record was not reopened this pass because no verdict changed.

## Release surface

| probe | result |
|---|---|
| remote tags | `v0.2.0` (`11e9661a…`, peels `f8ab77cd…`), `v0.3.0` (`74d9c54c…`, peels `a0e17ab25d…`) |
| `v0.4.0` | free on tags and on Releases |
| Releases | `v0.3.0` Latest, published 2026-10-22T22:27:48Z, not draft, not prerelease; `v0.2.0` older |
| version surface | `AUGER_VERSION = "0.3"` in `auger.py`; `pyproject.toml` reads it via setuptools attr |
| release tooling | `scripts/release.sh` (nine-step driver) and `docs/RELEASE.md` present |

## Driver preflight (read-only)

The repository's own driver was run in its documented read-only mode from an isolated linked worktree at
the tip `6bc4e89…` (detached, scratch branch `releng/pass68-probe`, repository virtualenv first on PATH,
`build` 1.6.1): **exit 0**. It printed the nine-step plan and confirmed `v0.4.0` free, `AUGER_VERSION`
0.3 → 0.4.0, and 44 Unreleased changelog bullets. Nothing was mutated; the worktree was reaped and the
scratch branch deleted after measurement. Steps 2–9 remain UNVERIFIED for a real cut because no cut is
authorized; the dry run is a plan, not a build.

## Deployed binary

**ABSENT**, re-proven four ways: no `auger` on PATH, no `~/.local/bin/auger`, no listener on
127.0.0.1:18214 or :8768, and no `auger-fastbuild` unit (`systemctl is-enabled` → not-found, user scope
inactive). Absence is not staleness, and it does not prove the unbuilt artifact installs.

## Dogfood / QA

| probe | result |
|---|---|
| dogfood product-walk | **UNVERIFIED for the candidate** (carried): newest product-walk battery `auger-dogfood-2026-12-02-16-14-05` declares tree `790f663`, several product generations behind the candidate |
| QA batteries | clean-machine QA batteries exist but are not a product-walk; they do not upgrade this gate |

## Open release-relevant blockers (authority board)

| id | status | note |
|---|---|---|
| QA-AUGER-23 | pending | owns the red arm: two start tests demand a live token on the token-less runner; PR #3 open at `301d52737fe486511486e248c38d9c83208275b2`, mergeable UNKNOWN (lazy field, not a conflict signal), unchanged since 2026-12-09T07:15:26Z |
| AUG-225 | pending | CI-red owner row for the same `tests/gate.sh` step |
| RELEASE-023 | pending | pre-commit guard runs the full gate on bookkeeping-only commits; the same red refuses guarded carriers locally |
| RELEASE-024 | pending | driver tool probe not shadowing-robust (mitigated in practice by the repository virtualenv, which is what this pass used) |
| RELEASE-022 | pending | TR-251 completion guard has no closing path for RELEASE-* readiness rows |
| AUG-226 | pending | two complete rows stand on verdicts that read `passed=false` |
| AUG-178 | pending | substrate-side namespace latency (not product) |
| INT-AUG-CORPUS-001 | stated only in the unpushed local board commit | corpus drift, P1, not on the authority board |
| REVIEW-AUGER-010 | pending on the authority board | the remedy exists only as the unpushed local product commit below |

Unpushed product commit disclosed: `70996cd742086b82fe13c5e0ab752da496d291a0` (`REVIEW-AUGER-010` rework)
is reachable from **no remote ref**. A cut at the authority tip would ship the candidate without it. This
verify-only pass preserved it untouched and did not push another lane's work; the shared checkout is
2 ahead / 10 behind `origin/main` with a stale staged copy of the `RELEASE-024` row line that origin
already carries (preserved, not staged by this pass) plus untracked `.gitreins/history/` residue.

## Ordered blockers in the driver's own gate order

1. mechanical build/gate — the driver's gate step runs the red `tests/gate.sh` arm owned by QA-AUGER-23 / AUG-225.
2. mechanical CI — 116 of 116 push runs failure; no green exact-SHA run at candidate or tip.
3. mechanical verdict — no candidate-bound PASS.
4. mechanical content — the `REVIEW-AUGER-010` rework is unpushed; corpus drift refuses guarded commits.
5. authorization — none recorded, and a verify-only lane could not cut even with it.

## Wave budget

0 of 2 spent. Nothing measured is dispatchable work for a verify-only satellite: every open item is owned
by an existing row (QA-AUGER-23 with an open PR, RELEASE-023/024 for carrier and driver hardening,
AUG-226, RELEASE-022). No new RELEASE-* row was filed this pass.

## Scope of negative claims

"No verdict at the tip" covers `refs/gitreins/history` only, with a proved positive control.
"Binary absent" covers PATH, `~/.local/bin`, the two documented ports and the `auger-fastbuild` unit.
"Dogfood unverified" covers the product-walk battery store; QA battery evidence was not re-graded here.
"Census breaking = 0" covers subject markers and footers in the range; it is not an API-compatibility proof.
