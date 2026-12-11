# auger — release readiness, pass 69

Measured by tick `auger-releng-2026-12-11-14-33-17` (verify-only satellite; no development, no cut).
Measurement clock: 2026-12-11T14:41:04Z (`date -u`). Every SHA below was resolved with `git rev-parse` / copied
verbatim from tool output at read time.

## Identity

| field | value |
|---|---|
| product root | `/home/kara/auger` (git root) |
| authority remote | `coding-hermes/auger` = `git@github.com:coding-hermes/auger.git` (origin, fetch+push) |
| default branch | `main` |
| fetched tip (authority) | `13307e7d105ac695dd143f5de7d859bd41fcf2e8` (fetch exit 0) |
| lane stand-in workdir | `/home/kara/.hermes/stand-in/releng-lane/auger` (not a git root; `.coding-hermes/board` symlink resolves to `/home/kara/auger/.coding-hermes/board`, read through `boardctl`) |
| board at authority tip | `.coding-hermes/board/tasks.jsonl`, 354 rows: 33 pending / 2 blocked / 1 review / 314 complete / 4 done |

## Decision

**NO CUT.** v0.4.0 stays proposed: not tagged, no Release object, no version surface moved.

- exact-SHA hosted gate at the tip is RED (run `48802359744`), on the same arm already owned by QA-AUGER-23 / AUG-225.
- no candidate-bound GitReins PASS exists (all five verdicts read `passed=false`; four grade the candidate, one grades the 4d83ba8 rework object).
- dogfood coverage of the candidate is UNVERIFIED (carried).
- this lane is verify-only: it could not cut even with authorization, and no authorization is recorded.

## Product delta — carried candidate

| probe | result |
|---|---|
| candidate (last certified product tree) | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` |
| current tip | `13307e7d105ac695dd143f5de7d859bd41fcf2e8` |
| commits `30cbe04..13307e7` | **23** |
| changed paths `30cbe04..13307e7` | 10, every one under `.coding-hermes/` (board `tasks.jsonl` + `events.jsonl`, evidence `releng/2026-12-11-fire{59,60,61,62,64,66,67,68}-readiness.md`) |
| product-path delta (exclusions `.coding-hermes`, `.gitreins`, `releng`, `reports`, `docs/release-readiness`) | **0 paths**, exit 0, empty output |

Product tree at the tip is byte-identical to the certified candidate over the excluded set, so the pass-67
product conclusions are **carried**, bound to their original endpoint. Scope statement: this is zero delta
*under the named exclusions*; it is not proof that every shipped path is identical, and no shipped-path
re-inspection was reopened because no path inside a build input moved.

## Census (re-derived at the tip)

Range `a0e17ab25d7f493948a1321c302574ac579a5ce5` (peeled `v0.3.0`, proven ancestor) .. `13307e7…`,
non-merge, produced by the lane's own census helper (exit 0):

| bucket | count |
|---|---|
| non-merge total | **771** |
| feat | 36 |
| fix | 75 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other conventional (board/evidence/foreman/lifecycle/dogfood/qa/wip/housekeeping) | 466 |
| non-conventional | 17 |
| recognized_conventional (subtotal, not a separate bucket) | 288 |
| breaking subjects / footers | 0 / 0 |
| sum_check | 771 / 771 |

`bump_rule=minor` → **v0.4.0** stands. `feat` is unchanged at 36; the +4 over pass 68's 767 lands entirely in
`other_conventional` (462 → 466), which are the four bookkeeping carriers landed since that measurement.
Absence of breaking markers is not an API-compatibility proof; no structural breaking review was reopened
because product paths did not move.

## Exact-SHA hosted CI

| field | value |
|---|---|
| tip run | `48802359744` (event push, `main`, created 2026-12-11T14:26:29Z, completed, conclusion failure) |
| job / check-run | `150043484445` — `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)` |
| failing step | `run the gate (tests/gate.sh)` |
| counters | **2 failed / 782 passed / 231 skipped** in 131.00s |
| named failures | `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`, `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember` — both `SystemExit: no DuckBrain token` |
| annotations | one `warning` (Node 20 → Node 24 deprecation) and one `failure` (`Process completed with exit code 1.`); neither names a test |

The counters are the same shape as passes 63–68 (`2 / 782 / 231`); only wall time moves (119.54s → 131.00s).
Same failing step name, same two tests, product-identical bytes → tally extension, not a new product finding,
so no event is opened on AUG-225 and no new row is filed. `gh run view --log-failed` returned an empty body
(known trap); the counters and failing-test names were read from the job-log endpoint
`actions/jobs/150043484445/logs`.

### Chronic push-run tally

Basis: `gh run list --workflow ci.yml --event push --branch main --limit 300` (exit 0), pushed runs created
at or after the last product commit's run boundary `2026-12-07T16:59:50Z`; window fully covered.

| metric | value |
|---|---|
| runs in window | **120** |
| failure | 120 |
| success | 0 |
| other (cancelled/queued) | 0 |
| oldest / newest | 2026-12-07T17:35:58Z / 2026-12-11T14:26:29Z |

Reconciliation against pass 68's 116: the four new runs are `531e3d7` (48802133199), `b2a3c20` (48802266559),
`8284bb4` (48802290238) and the tip `13307e7` (48802359744) — exactly +4, no unexplained drift.

## GitReins

| store / probe | result |
|---|---|
| verdict graded at the tip `13307e7…` | **ABSENT** — `git grep -l <sha> refs/gitreins/history` exit 1, no output |
| positive control (`30cbe04…`, identical command) | 12 paths, exit 0 → the store is readable, so the absence at the tip is real and not an unreadable-store artifact |
| `4ea266e3` | commit `30cbe04…`, `passed=false`, `pass_class=degraded` |
| `7bb445de` | commit `30cbe04…`, `passed=false`, `pass_class=degraded` |
| `93aa76e0` | commit `30cbe04…`, `passed=false`, `pass_class=degraded` |
| `a7de83f1` | commit `30cbe04…`, `passed=false`, `pass_class=judged` |
| `d9367b09` | commit `4d83ba8a74a95d3a0aae1d2d1e8bfc6f9dce6cf1`, `passed=false`, `pass_class=judged` |

No candidate-bound PASS. **Correction to the record:** the rolling row's pass-68 phrasing that all five verdicts
are candidate-bound is wrong — four grade `30cbe04`, the fifth grades `4d83ba8`, which is reachable from no
remote ref. Gate state is unchanged: measured negative at the candidate, absent at the tip.

## Release surface

| probe | result |
|---|---|
| remote tags | `v0.2.0` (`11e9661a…`, peels `f8ab77cd…`), `v0.3.0` (`74d9c54c…`, peels `a0e17ab25d…`) |
| Release objects | `v0.3.0` (published 2026-10-22T22:27:48Z, not draft, not prerelease, targetCommitish `main`, assets: `auger-0.3-py3-none-any.whl` 112909 B, `auger-0.3.tar.gz` 227360 B, `SHA256SUMS` 176 B) and `v0.2.0` (2026-09-30T21:47:14Z) |
| `v0.4.0` | absent from both remote tag refs and Release objects (0 matches each) |
| version surface | `AUGER_VERSION = "0.3"` (auger.py:78); `pyproject.toml` reads it via the setuptools attr directive; `docs/openapi.yaml` `x-auger-cli-version: 0.3` is a separate frozen API-contract axis |
| changelog | `## v0.3` section plus a non-empty `## Unreleased` |

No bump and no changelog promotion landed: with no tag, either would advertise an unreleased version on `main`.

## Release tooling (inventoried, not invoked)

`scripts/release.sh` — nine ordered steps (1 preflight, 2 version bump, 3 changelog promotion, 4 OpenAPI
regeneration, 5 pre-release gates running the full `tests/gate.sh`, 6 build sdist+wheel, 7 SHA256SUMS,
8 release commit + annotated tag, 9 push + GitHub release). Documented in `docs/RELEASE.md`, which names the
same nine steps and its own dry-run mode. `CHANGELOG.md` and `pyproject.toml` are the other release inputs.
No `Makefile`, no GoReleaser config, no `Dockerfile` and no declared container channel, so no image build is owed.
The driver is cited by path and gate inventory only; it was not invoked this pass.

**Driver preflight — CARRIED.** Pass 68 measured the read-only dry run GREEN (exit 0) at `6bc4e89…` in an
isolated worktree. `6bc4e89` lies inside the now-measured `30cbe04..13307e7` range whose product-path delta is
0, so the dry run was measured on a tree product-identical to this tip and re-running it would re-measure
nothing. Steps 2–9 remain UNVERIFIED for a real cut because no cut is authorized; a dry run is a plan, not a build.

## Deployed binary

**ABSENT**, re-proven this pass: `auger` is not on PATH (`which` exit 1), there is no `~/.local/bin/auger`
(ENOENT), no listener is bound on 18214 or 8768 (`ss -ltnp`, no match), and `auger-fastbuild.service` is
inactive in the user scope. Absence is not staleness, and it does not prove the unbuilt artifact installs;
an installation smoke against a fresh wheel remains UNVERIFIED.

## Dogfood / QA

| probe | result |
|---|---|
| dogfood product-walk | **UNVERIFIED for the candidate** (carried): the newest battery `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05` declares `tree: 790f663f57225b2b39218e61056e0cc9ecbed469` in its `00-identity.txt`, several product generations behind the candidate. A battery from an earlier tree is not candidate coverage. |
| QA batteries | clean-machine batteries exist but are not a product walk; they do not upgrade this gate. |

## Open release-relevant rows (authority board, fetched tip)

| id | status | note |
|---|---|---|
| QA-AUGER-23 | pending P2 | owns the red arm: the two token-less start tests; remedy is PR **#3**, OPEN at head `301d52737fe486511486e248c38d9c83208275b2`, `mergeable` UNKNOWN (lazily computed field, not a conflict signal), `updatedAt` unchanged at 2026-12-09T07:15:26Z |
| AUG-225 | pending P2 | CI-red owner row for the same `tests/gate.sh` step (row carries red-of-record 48041470025) |
| AUG-226 | pending P2 | two complete rows stand on verdicts that read `passed=false` (audit_board_evidence.py FAIL) |
| REVIEW-AUGER-010 | pending P2 | retrieval claims semantic/embedded while the provider is disabled; authority tree still carries the pre-fix `30cbe04` |
| RELEASE-022 | pending P3 | TR-251 completion guard has no closing path for `RELEASE-*` readiness rows |
| RELEASE-023 | pending P2 | pre-commit guard runs the full gate on bookkeeping-only commits; the same red refuses guarded carriers locally |
| RELEASE-024 | pending P3 | driver tool probe not shadowing-robust (mitigated in practice by the repository virtualenv) |
| RELEASE-019 | pending P1 | this rolling row |

## Shared checkout — preserved, not published

The canonical checkout is **ahead 2 / behind 14** against the fetched tip, with a staged copy of
`tasks.jsonl` (a stale `RELEASE-024` line that origin already carries) and untracked `.gitreins/history/`
residue. It carries `70996cd742086b82fe13c5e0ab752da496d291a0` (`fix(tier)`: REVIEW-AUGER-010 rework touching
`auger.py` and `tests/test_auger.py`) plus board carrier `1665abe`, and `git branch -r --contains 70996cd`
returns nothing — the product commit reaches **no remote ref**. A verify-only pass does not push another
lane's work, so both stayed in place and untouched.

Consequence for release identity: a cut at the authority tip would ship `30cbe04` **without** the
REVIEW-AUGER-010 remedy-gating correction.

## Ordered blockers, in the driver's own gate order

1. **mechanical build/gate** — step 5 runs the full `tests/gate.sh`, red on the QA-AUGER-23 / AUG-225 arm.
2. **mechanical CI** — 120 of 120 push runs failure; no green exact-SHA run at candidate or tip.
3. **mechanical verdict** — no candidate-bound PASS GitReins verdict.
4. **mechanical content** — the REVIEW-AUGER-010 rework is unpushed; corpus drift refuses guarded commits.
5. **authorization** — none recorded, and a verify-only lane could not cut even with it.

## Wave budget

0 of 2 spent. Nothing measured is dispatchable work for this lane: the single attributable red is owned by
QA-AUGER-23 with an open PR whose merge is outside a verify-only satellite's boundary, and the remaining
items are owned by existing `RELEASE-*` / `AUG-*` rows. No new `RELEASE-*` row was filed.

## Corrections carried into this pass

1. Pass 68's carrier and the rolling row said the `30cbe04..6bc4e89` range is "13 bookkeeping commits"; it is
   **19** (`git rev-list --count`). The range to this tip is **23**.
2. "All five verdicts are candidate-bound" is wrong: four grade `30cbe04`, one grades `4d83ba8`.
3. The 116/116 tally was a bounded snapshot through `6bc4e89`; the current bounded snapshot is 120/120 through
   `13307e7`.

## Scope of negative claims

"No verdict at the tip" covers `refs/gitreins/history` only, with a proved positive control.
"Binary absent" covers PATH, `~/.local/bin`, the two documented ports (18214, 8768) and the
`auger-fastbuild` unit.
"Dogfood unverified" covers the product-walk battery store; QA battery evidence was not re-graded here.
"Census breaking = 0" covers subject markers and footers in the range; it is not an API-compatibility proof.
"Product delta 0" covers the named exclusion set and does not extend to excluded docs/assets.
