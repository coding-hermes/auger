# auger — release readiness, pass 70

Measured by tick `auger-releng-2026-12-11-15-02-07` (verify-only satellite; no development, no cut).
Measurement clock: 2026-12-11T15:08:54Z (`date -u`). Every SHA below was resolved with `git rev-parse` or
copied verbatim from tool output at read time.

## Identity

| field | value |
|---|---|
| product root | `/home/kara/auger` (git root) |
| authority remote | `coding-hermes/auger` = `git@github.com:coding-hermes/auger.git` (origin, fetch+push) |
| default branch | `main` |
| fetched tip (authority) | `4c9893f185aa1109468dde97b9f52e9c544fc355` (fetch exit 0) |
| lane stand-in workdir | `/home/kara/.hermes/stand-in/releng-lane/auger` (not a git root; `.coding-hermes/board` symlink resolves to `/home/kara/auger/.coding-hermes/board`) |
| scheduler deliver target | `telegram:-1003310984808:118900` (read from `scheduler projects.deliver` for `auger-releng`, not inherited from a predecessor record) |
| board at authority tip | `.coding-hermes/board/tasks.jsonl`, 354 rows: 33 pending / 2 blocked / 1 review / 314 complete / 4 done |
| fire ordinal | pass **70** — the lane's ledgers for 2026-12-11 hold 19 records (through tick `14-33-17` = pass 69) and no record, commit or board write exists for tick `15-02-07`: this is not a re-fire |

## Decision

**NO CUT.** v0.4.0 stays proposed: not tagged, no Release object, no version surface moved.

- exact-SHA hosted gate at the tip is RED (run `48806331875`), on the same arm already owned by QA-AUGER-23 / AUG-225.
- no candidate-bound GitReins PASS exists (all five verdicts read `passed=false`).
- dogfood coverage of the candidate is UNVERIFIED (carried).
- the REVIEW-AUGER-010 remedy-gating fix is still unpushed, so a cut at the authority tip would ship without it.
- this lane is verify-only: it could not cut even with authorization, and no authorization is recorded.

## Product delta — carried candidate

| probe | result |
|---|---|
| candidate (last certified product tree) | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` |
| current tip | `4c9893f185aa1109468dde97b9f52e9c544fc355` |
| commits `30cbe04..4c9893f` | **26** |
| delta since pass 69 (`13307e7..4c9893f`) | 3 commits, all under `.coding-hermes/` (evidence artifact `releng/2026-12-11-fire69-readiness.md`, board carrier `459a222`, pointer refresh `4c9893f`) |
| product-path delta (exclusions `.coding-hermes`, `.gitreins`, `releng`, `reports`, `docs/release-readiness`) | **0 paths**, exit 0, empty output |

Product tree at the tip is byte-identical to the certified candidate over the excluded set, so the pass-67
product conclusions are **carried**, bound to their original endpoint. Scope statement: this is zero delta
*under the named exclusions*; it is not proof that every shipped path is identical, and no shipped-path
re-inspection was reopened because no path inside a build input moved. `CHANGELOG.md` sits inside the
non-excluded set and is therefore covered by the zero-delta result, which is what lets the carried
driver-preflight count below stay bound to this tip.

## Census (carried, not re-derived)

Range `a0e17ab25d7f493948a1321c302574ac579a5ce5` (peeled `v0.3.0`) .. `13307e7…` was re-derived fresh by
pass 69 with the lane's own census helper (exit 0): 771 non-merge — feat 36 / fix 75 / chore 124 / docs 32 /
test 16 / ci 5 / other conventional 466 / non-conventional 17, sum 771/771, 0 breaking subjects, 0 breaking
footers, `bump_rule=minor` → **v0.4.0**. This pass adds three bookkeeping commits and re-runs no census: the
product-path delta to the current tip is 0 paths, so `feat` cannot have moved. `bump_rule=minor` is the
mechanical default; the product-path evidence is what makes it a real minor. Absence of breaking markers is
not an API-compatibility proof.

## Exact-SHA hosted CI

| field | value |
|---|---|
| tip run | `48806331875` (event push, `main`, created 2026-12-11T14:48:18Z, completed, conclusion failure) |
| job / check-run | `150057576398` — `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)` |
| failing step | `run the gate (tests/gate.sh)` |
| counters | **2 failed / 782 passed / 231 skipped** in 133.04s |
| named failures | `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`, `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember` — both `SystemExit: no DuckBrain token` |
| check-runs on the tip SHA | `total=1`, that one run, conclusion failure |

The counters are the same shape as passes 63–69 (`2 / 782 / 231`); only wall time moves (131.00s → 133.04s).
Same failing step name, same two tests, product-identical bytes → tally extension, not a new product finding,
so no event is opened on AUG-225 and no new row is filed.

### Chronic push-run tally

Basis: `gh run list --workflow ci.yml --event push --branch main --limit 300` (exit 0), pushed runs created
at or after the last product commit's run boundary `2026-12-07T16:59:50Z`; window fully covered (300 > 123).

| metric | value |
|---|---|
| runs in window | **123** |
| failure | 123 |
| success | 0 |
| other (cancelled/queued) | 0 |
| oldest / newest | 2026-12-07T17:35:58Z / 2026-12-11T14:48:18Z |

Reconciliation against pass 69's 120: the three new runs are `369678d` (48805435024), `459a222`
(48806103228) and the tip `4c9893f` (48806331875) — exactly +3, no unexplained drift. A `pull_request`
run on PR #3 is excluded by this push-only basis, as in prior passes.

## GitReins

| store / probe | result |
|---|---|
| verdict graded at the tip `4c9893f…` | **ABSENT** — `git grep -l <sha> refs/gitreins/history` exit **1**, no output (exit captured unpiped) |
| positive control (`30cbe04…`, identical command) | 12 paths, exit 0 → the store is readable, so the absence at the tip is real |
| `4ea266e3` / `7bb445de` / `93aa76e0` | commit `30cbe04…`, `passed=false`, `pass_class=degraded` |
| `a7de83f1` | commit `30cbe04…`, `passed=false`, `pass_class=judged` |
| `d9367b09` | commit `4d83ba8a74a95d3a0aae1d2d1e8bfc6f9dce6cf1`, `passed=false`, `pass_class=judged` |

No candidate-bound PASS. Three of the five are degraded tiers, so even a `passed=true` on them would not
have been a clean tier-two pass; they read false. `4d83ba8` is reachable from no remote ref.

## Release surface

| probe | result |
|---|---|
| remote tags | `v0.2.0` (`11e9661a…`, peels `f8ab77cd…`), `v0.3.0` (`74d9c54c…`, peels `a0e17ab25d…`) |
| Release objects | `v0.3.0` (published 2026-10-22T22:27:48Z, `draft=false`, `prerelease=false`, 3 assets: `auger-0.3-py3-none-any.whl` 112909 B, `auger-0.3.tar.gz` 227360 B, `SHA256SUMS` 176 B) and `v0.2.0` (2026-09-30T21:47:14Z) |
| `v0.4.0` | absent from the remote tag refs (`ls-remote refs/tags/v0.4*` → no output, exit 0) and from Release objects |
| version surface | `AUGER_VERSION = "0.3"` (auger.py:78); `pyproject.toml` reads it via the setuptools attr directive; `docs/openapi.yaml` `x-auger-cli-version: '0.3'` tracks the CLI axis while `info.version: 0.1.0` is the separate frozen API-contract axis |
| changelog | `## v0.3` section plus a non-empty `## Unreleased` (8 top-level bullets / **44** non-empty lines by the driver's own counting definition — `release.sh` counts non-empty lines, not `- ` markers) |

No bump and no changelog promotion landed: with no tag, either would advertise an unreleased version on
`main`.

## Release tooling (inventoried, cited, not invoked)

`scripts/release.sh` — nine ordered steps (1 preflight, 2 version bump, 3 changelog promotion, 4 OpenAPI
regeneration, 5 pre-release gates running the full `tests/gate.sh`, 6 build sdist+wheel, 7 SHA256SUMS,
8 release commit + annotated tag, 9 push + GitHub release), documented in `docs/RELEASE.md`, which names the
same nine steps and its own dry-run mode. `CHANGELOG.md` and `pyproject.toml` are the other release inputs.
No `Makefile`, no GoReleaser config, no `Dockerfile` and no declared container channel, so no image build is
owed.

**Driver preflight — CARRIED.** Pass 68 measured the read-only dry run GREEN (exit 0) at `6bc4e89…` in an
isolated worktree, printing the full 9-step plan with `v0.4.0` free, `AUGER_VERSION` 0.3 → 0.4.0 and 44
Unreleased lines. `6bc4e89` lies inside the now-measured `30cbe04..4c9893f` range whose product-path delta is
0 — including `CHANGELOG.md`, which is not excluded — so the dry run was measured on a tree product-identical
to this tip and re-running it would re-measure nothing. Steps 2–9 remain UNVERIFIED for a real cut because no
cut is authorized; a dry run is a plan, not a build.

## Deployed binary

**ABSENT**, re-proven this pass: `auger` is not on PATH (`command -v` empty), there is no `~/.local/bin/auger`
(ENOENT), no listener is bound on 8768 or 18214 (`ss -ltnp`, no match), and `auger-fastbuild.service` is
inactive in the user scope. The only `127.0.0.1:18xxx` listener on the host is port 18765, which belongs to
`tatara_listener_service.py` and has no relation to auger. Absence is not staleness, and it does not prove
the unbuilt artifact installs; an installation smoke against a fresh wheel remains UNVERIFIED.

## Dogfood / QA

| probe | result |
|---|---|
| dogfood product-walk | **UNVERIFIED for the candidate** (carried): the newest battery `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05` declares `tree: 790f663f57225b2b39218e61056e0cc9ecbed469` in its `00-identity.txt`, several product generations behind the candidate. A battery from an earlier tree is not candidate coverage. |
| QA batteries | newest `qa-20261207T172026Z` (26 rows) is a clean-machine battery, not a product walk; it does not upgrade this gate. |

## Open release-relevant rows (authority board, fetched tip)

| id | status | note |
|---|---|---|
| QA-AUGER-23 | pending P2 | owns the red arm: the two token-less start tests; remedy is PR **#3**, OPEN at head `301d52737fe486511486e248c38d9c83208275b2`, `mergeable` UNKNOWN (lazily computed field, not a conflict signal), `updatedAt` unchanged at 2026-12-09T07:15:26Z (~32h) |
| AUG-225 | pending P2 | CI-red owner row for the same `tests/gate.sh` step (row carries red-of-record 48041470025) |
| AUG-226 | pending P2 | two complete rows stand on verdicts that read `passed=false` |
| REVIEW-AUGER-010 | pending P2 | retrieval claims semantic/embedded while the provider is disabled; authority tree still carries the pre-fix `30cbe04`; the fix exists only as unpushed local commit `70996cd` |
| RELEASE-022 | pending P3 | TR-251 completion guard has no closing path for `RELEASE-*` readiness rows |
| RELEASE-023 | pending P2 | pre-commit guard runs the full gate on bookkeeping-only commits; the same red refuses guarded carriers locally |
| RELEASE-024 | pending P3 | driver tool probe not shadowing-robust (mitigated in practice by the repository virtualenv) |
| RELEASE-019 | pending P1 | this rolling row |

## Shared checkout — preserved, not published

The canonical checkout `/home/kara/auger` is **behind 17 / ahead 2** against the fetched tip, with a staged copy
of `tasks.jsonl` and untracked `.gitreins/history/` residue. It carries
`70996cd742086b82fe13c5e0ab752da496d291a0` (`fix(tier)`: REVIEW-AUGER-010 rework touching `auger.py` and
`tests/test_auger.py`) plus board carrier `1665abe`, and `git branch -r --contains 70996cd` returns nothing —
the product commit reaches **no remote ref**. A verify-only pass does not push another lane's work, so both
stayed in place and untouched.

Consequence for release identity: a cut at the authority tip would ship `30cbe04` **without** the
REVIEW-AUGER-010 remedy-gating correction, and `REVIEW-AUGER-010` would still read pending on the authority
board even though the local checkout closes it.

## Ordered blockers, in the driver's own gate order

1. **mechanical build/gate** — step 5 runs the full `tests/gate.sh`, red on the QA-AUGER-23 / AUG-225 arm.
2. **mechanical CI** — 123 of 123 push runs failure; no green exact-SHA run at candidate or tip.
3. **mechanical verdict** — no candidate-bound PASS GitReins verdict.
4. **mechanical content** — the REVIEW-AUGER-010 rework is unpushed; the authority board carries the
   pre-fix row state.
5. **authorization** — none recorded, and a verify-only lane could not cut even with it.

## Wave budget

0 of 2 spent. Nothing measured is dispatchable work for this lane: the single attributable red is owned by
QA-AUGER-23 with an open PR whose merge is outside a verify-only satellite's boundary, and every other item is
already owned by an existing `RELEASE-*` / `AUG-*` / `QA-AUGER-*` row. No new `RELEASE-*` row was filed.

## Corrections carried into this pass

1. Pass 69's own metadata said `30cbe04..13307e7` is "23 commits"; to this tip the range is **26** (three
   bookkeeping carriers landed after that measurement).
2. The 120/120 tally was a bounded snapshot through `13307e7`; the current bounded snapshot is 123/123
   through `4c9893f`.
3. No new correction to pass 68/69's substantive claims was found this pass.

## Scope of negative claims

"No verdict at the tip" covers `refs/gitreins/history` only, with a proved positive control.
"Binary absent" covers PATH, `~/.local/bin`, the two documented ports (18214, 8768) and the `auger-fastbuild`
unit.
"Dogfood unverified" covers the product-walk battery store; QA battery evidence was not re-graded here.
"Census breaking = 0" covers subject markers and footers in the pass-69 range; it is not an
API-compatibility proof.
"Product delta 0" covers the named exclusion set and does not extend to excluded docs/assets.
"Driver preflight GREEN" is a carried measurement at `6bc4e89`, sound only because the product tree is
identical; steps 2–9 are unverified.
