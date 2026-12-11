# auger — release readiness, pass 67

Measured by tick `auger-releng-2026-12-11-13-25-32` (verify-only satellite; no development).
Measurement clock: 2026-12-11T13:32:55Z. All SHAs resolved with `git rev-parse` at read time.

## Identity

| field | value |
|---|---|
| product root | /home/kara/auger (git root; `git rev-parse --show-toplevel`) |
| authority remote | `coding-hermes/auger` = `git@github.com:coding-hermes/auger.git` (origin, fetch and push) |
| default branch | `main` (`git ls-remote --symref origin HEAD`) |
| fetched tip | `cd5ea5695cc0fd6901bbed80c96f19995dc70a6a` (fetch exit 0) |
| certified product candidate | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` (carried from pass 57 onward) |
| lane stand-in workdir | /home/kara/.hermes/stand-in/releng-lane/auger — `.coding-hermes/board` symlinks to the product board; read through it only |
| delivery target | `telegram:-1003310984808:118900` (read from scheduler `projects.deliver` for `auger-releng`, not from a predecessor record) |

## Decision

**NO CUT.** No tag was created, no Release object was published, no version surface moved, no
product code or test was modified, no artifact was built. The cut is held by evidence gates listed
below in the driver's own gate order; the mechanical preconditions are green.

## Product delta (carry basis)

`git diff --name-only 30cbe04 cd5ea56 -- . ':!releng' ':!.coding-hermes' ':!reports' ':!docs/release-readiness'`
→ **0 paths**, exit 0. The unfiltered delta over the same range is 16 commits and 8 paths, all
bookkeeping: `.coding-hermes/board/{tasks,events}.jsonl` plus six
`.coding-hermes/evidence/releng/2026-12-11-fire*-readiness.md` files.

Compared with pass 66's measured endpoint (`080d110`) the range is 2 further commits — `b97f2a0`
(pass-66 evidence carrier) and `cd5ea56` (pass-66 board carrier) — both bookkeeping, so the product
conclusion is **carried**, not re-decided. The certified candidate SHA therefore stays
`30cbe04bf1932aade70ef89b34acb89a3bccc89a`.

## Semver census (re-derived this pass, not carried)

`scripts/conventional-commit-census.py` from the releng skill, base `a0e17ab25d7f493948a1321c302574ac579a5ce5`
(the peeled v0.3.0 tag commit, proven an ancestor of the tip) to tip `cd5ea56`:

| bucket | count |
|---|---|
| non-merge total | 764 |
| feat | 36 |
| fix | 75 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other conventional | 459 |
| non-conventional | 17 |
| breaking subjects | 0 |
| breaking footers | 0 |
| sum_check | 764/764 |

Bump rule `minor` → proposal **v0.4.0**. No breaking marker survives structural inspection, so no
major confirmation is owed. Feat count is static at 36 across passes 62–67; the growth from pass
66's 762 to 764 is exactly the two bookkeeping carriers above. Census endpoint is the tip actually
measured, named explicitly because bookkeeping commits still move full-history totals.

## CI truth on the exact tip

| field | value |
|---|---|
| workflow run | 48787679636 (push, created 2026-12-11T13:00:07Z, completed) |
| check-run / job | 149992196599 — `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)` |
| conclusion | failure |
| failing step | step 8, `run the gate (tests/gate.sh)` |
| counters | **2 failed / 782 passed / 231 skipped in 133.75s** |
| failing tests | `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`, `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember` |
| failure text | `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token` |
| annotations | 1 warning (Node.js 20 deprecation on `actions/checkout@v4` / `actions/setup-python@v5`), 1 failure (`Process completed with exit code 1.`, `.github` line 386) |

The failing step is the same arm, with a byte-identical summary shape to pass 66's run
(2/782/231), and the same two tests owned by pending **QA-AUGER-23**. This is a **tally extension**
on product-identical bytes, not a new product finding.

Candidate-bound run carried from pass 66: 48715718349 at `30cbe04` (job 149749615389), also
failure on the same arm. The tip run above supersedes it as the red of record at the current tip.

## Chronic one-arm tally

Basis: `gh run list --workflow ci.yml --event push --branch main --limit 300`, runs created after
2026-12-07T16:59:50Z; the window is fully covered (oldest listed 2026-12-07T17:35:58Z, newest
2026-12-11T13:00:07Z).

**113 total / 113 failure / 0 success.** Unchanged since pass 66's ledger record, which already
read 113 including this tip run. The row's structured `tally` field read 112 (pass-66 row-write
time, before its own carrier run existed) — repaired in this pass's row refresh. No audit event is
opened on AUG-225 because the number did not move across this pass.

## GitReins

No verdict graded at the tip: `git grep -l cd5ea5695cc0fd6901bbed80c96f19995dc70a6a refs/gitreins/history`
exits 1 with no output. The search is proven by a positive control on the identical command
(`30cbe04…` → 12 paths across 5 run directories in `2026-12-11/`: 4ea266e3, 7bb445de, 93aa76e0,
a7de83f1, d9367b09), so this is a real absence at the tip, not an unreadable store.

Candidate-bound verdicts exist at `30cbe04` and **all read `passed=false`**. Spot-read this pass:
`.gitreins/history/2026-12-11/a7de83f1/verdict.json` → `{commit: 30cbe04…, passed: false,
pass_class: judged}`. An exact-SHA gate that is absent-and-red does not open a cut.

## Dogfood

UNVERIFIED for the candidate, carried. Newest product-walk battery is
`.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, which declares tree `790f663`; the
row's acceptance allowlist between that tree and the tip still names shipped paths. Not re-run this
pass. A battery from an earlier tree is not candidate coverage.

## Version hygiene (not a blocker)

| surface | value | verdict |
|---|---|---|
| `AUGER_VERSION` (auger.py:78) | `"0.3"` | agrees with the uncut v0.3 family |
| `docs/openapi.yaml` `x-auger-cli-version` (line 11) | `'0.3'` | agrees |
| `docs/openapi.yaml` `info.version` (line 10) | `0.1.0` | separate frozen API contract axis, not CLI drift |
| `CHANGELOG.md` | `## v0.3` section plus a non-empty `## Unreleased` (44 bullets) | correct for NO CUT |

No bump and no changelog promotion landed — landing them without the tag would advertise an
unreleased version on `main` and make the driver fail its own step-1 gate on the next attempt.

## Release surface

| surface | value |
|---|---|
| remote tags | `v0.2.0` = 11e9661a (peels f8ab77cd), `v0.3.0` = 74d9c54c (peels a0e17ab25d) — read fresh this pass |
| Releases | `v0.3.0` Latest, published 2026-10-22T22:27:48Z, not draft, not prerelease, 3 assets: `auger-0.3-py3-none-any.whl` (112909 B), `auger-0.3.tar.gz` (227360 B), `SHA256SUMS` (176 B); `v0.2.0` published 2026-09-30T21:47:14Z |
| `v0.4.0` | absent from both tag refs and Release objects |
| sibling publication | none observed; no v0.4.0 anywhere |

## Release tooling inventory

Tracked and repository-owned: `scripts/release.sh` (nine ordered steps; step 1 preflight, step 5
gates, step 6 build, step 8 commit+tag, step 9 push+release), `docs/RELEASE.md`, `CHANGELOG.md`,
`pyproject.toml`. No `Makefile`, no `.goreleaser.yml`, no `Dockerfile`, and no container channel
declared — so no image build is owed. Distribution channel is the forge Release plus the Python
package artifacts produced by the driver.

### Driver probe (read-only dry run) — FRESH, exit 0

Run this pass at the tip from an isolated linked worktree (detached at `cd5ea56`, scratch branch
`releng/pass67-probe`) with the repository virtualenv first on `PATH` (`build 1.6.1`), because a bare
interpreter at the checkout root resolves the gitignored `build/` directory as a namespace package
(pending RELEASE-024). Output:

- `[1/9] preflight` passed: tree clean at cd5ea56; tag `v0.4.0` free; `AUGER_VERSION 0.3 -> 0.4.0`;
  `CHANGELOG.md` `## Unreleased` (44 bullets) → `## v0.4.0` + a fresh `## Unreleased`.
- steps 2–9 all planned; the driver's own closing line states no file was changed, no gate ran, no
  artifact was built, nothing was committed.
- one WARNING: the probe branch is not `main` (expected for a probe; the real run targets `main`).

The probe worktree was reaped and its scratch branch deleted immediately after the measurement.
Driver step 1 is therefore GREEN; steps 2–9 remain UNVERIFIED for a real cut because no cut is
authorized.

## Deployed-binary staleness

**ABSENT**, not stale — verified four ways this pass: `auger` is not on `PATH`; no entry under
`~/.local/bin`; nothing listening on 127.0.0.1:18214 or :8768; the only auger-named user unit is
`auger-fastbuild.service` in state `loaded inactive dead`. Absence does not prove the unbuilt
artifact installs; installation smoke against a fresh wheel has never been exercised and remains
UNVERIFIED.

## Board census

354 rows at the authority tree: 33 pending / 2 blocked / 1 review / 314 complete / 4 done
(`jq -s` group-by over the committed `tasks.jsonl`). Same shape as pass 66.

Open rows that are release-relevant: RELEASE-019 (this rolling row), RELEASE-022, RELEASE-023,
RELEASE-024, AUG-225, AUG-226, QA-AUGER-23, QA-AUGER-24, QA-AUGER-25, QA-AUGER-26, QA-AUGER-27,
INT-AUG-CORPUS-001 (P1), AUG-178 (P1), REVIEW-AUGER-007/008.

## Contention preflight

`contention-census.sh /home/kara/auger` — quiet: no process holds cwd inside the checkout, no runner
names it. Newest wave manifest is `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07
17:08:09) and names no worktree. No measurement in this pass was launched into contention.

## Shared-checkout state (preserved, not published)

The canonical checkout is `ahead 2, behind 7` against the fetched tip, with the board staged:

- `1665abe` — board carrier closing REVIEW-AUGER-010 and filing INT-AUG-CORPUS-001 (bookkeeping).
- `70996cd` — `fix(tier): disabled-provider degraded-write remedy gates on ENABLED, not healthy`
  (REVIEW-AUGER-010 rework). This is a **product** commit reachable from no remote ref; the judged
  object `4d83ba8` is product-byte-identical to it and is likewise unreachable from any ref.

A verify-only pass must not push another lane's work, so both commits are left in place and
disclosed. Consequence for release identity: the release candidate `30cbe04` does **not** contain the
REVIEW-AUGER-010 rework; `auger.py` and `tests/test_auger.py` differ from the local HEAD by 3
insertions / 39 deletions in the direction local-HEAD → candidate.

## Blockers, in the driver's own gate order

1. **Step 5/9 — exact-SHA hosted CI red at the tip** (run 48787679636, job 149992196599, 2 failed /
   782 passed / 231 skipped). Owned by pending AUG-225 (tally owner) and QA-AUGER-23 (the two
   tests); remedy is PR #3, which is OPEN at head 301d52737fe486511486e248c38d9c83208275b2, 1 file
   +13/-1, `mergeable` UNKNOWN on this read (lazily computed, not a conflict signal), unchanged
   since 2026-12-09T07:15:26Z. Merging is outside a verify-only satellite's boundary.
2. **The same red blocks the repo-local pre-commit gate for every lane.** RELEASE-023 owns the
   guard-scope half; INT-AUG-CORPUS-001 (P1) owns the foreign-corpus containment leg that refuses
   guarded commits. The exact local attribution was last measured at pass 66 (guard log
   `guard-20261211T125937.719748Z.log`: AUG-081 wrapper-regression arm failing on a probe-interpreter
   shape, lxml absent) and is **carried**, not re-measured this pass.
3. **No candidate-bound PASS GitReins verdict** — five verdicts at `30cbe04`, all `passed=false`.
4. **Dogfood UNVERIFIED** — battery from tree `790f663`.
5. **REVIEW-AUGER-010 rework unpushed** (`70996cd`, local only) — standing disclosure.
6. **RELEASE-022** — TR-251 completion guard has no closing path for readiness rows closed on a
   validator/test measurement.
7. **QA-AUGER-24 / 25 / 26 / 27** — QA harness and battery-launch defects; no clean-machine battery
   currently supplies a green gate.
8. **AUG-226** — two complete rows stand on `passed=false` verdicts, so the repo's own
   `audit_board_evidence.py` reads FAIL.

## Known-issues material for the eventual release notes

Live, measured, user-visible-or-internal items that must appear in the `## Known issues` section:
the two token-less `start` tests failing on a credential-free runner (QA-AUGER-23 / AUG-225);
retrieval labelling a disabled embedding provider (REVIEW-AUGER-010, fixed in `30cbe04`, rework
unpushed); board-evidence audit reading FAIL on two complete rows (AUG-226); QA battery cannot
launch from an api_server session and its ci-pass cell cannot start a container
(QA-AUGER-26 / QA-AUGER-27); foreign corpus drift refusing guarded commits (INT-AUG-CORPUS-001).

## Rule fired

Carry rule: unchanged product tree (0 shipped paths) with a moved tip, a stale structured binding
and a moving tally basis — the census is re-derived at the measured tip, the gate verdict is
re-carried bound to `30cbe04`, and the rolling row is reconciled rather than re-decided. The
carrier-pointer regress is terminated by a separate pointer-refresh commit, not chased.

## What was not done

No tag, no Release object, no version bump, no changelog promotion, no artifact build, no product or
test edit. The only writes are this artifact, the RELEASE-019 row refresh, its pointer refresh, and
the mission ledger record. WAVE_BUDGET was 2 and 0 workers were composed: the single attributable
red is owned by QA-AUGER-23 with an open PR whose merge is outside this lane's boundary, and a
verify-only lane does not develop.
