# auger release readiness — pass 66 (verify-only)

- **Tick:** auger-releng-2026-12-11-12-45-47
- **Measured by tick:** auger-releng-2026-12-11-12-45-47
- **Window:** 2026-12-11T12:49Z – 2026-12-11T12:58Z (host zone -05:00)
- **Lane:** auger releng satellite — VERIFY ONLY. No tag, no Release object, no version bump, no product edit, no wave worker dispatched.
- **Decision:** **NO CUT** (v0.4.0 proposed, uncut). Mechanical driver preflight is GREEN; the cut is held by evidence gates (red exact-SHA CI, no candidate-bound PASS verdict, stale dogfood).

## Identity

| Field | Value |
|---|---|
| Product checkout | `/home/kara/auger` (git root confirmed, exit 0) |
| Release authority remote | `origin git@github.com:coding-hermes/auger.git` |
| Forge repo | `coding-hermes/auger` (from remote, not folder name) |
| Board | `/home/kara/.hermes/stand-in/releng-lane/auger/.coding-hermes/board` → `/home/kara/auger/.coding-hermes/board` (symlink confirmed) |
| Delivery target | `telegram:-1003310984808:118900` (scheduler `projects.deliver` for `auger-releng`) |

## Freeze

| Binding | SHA |
|---|---|
| Authority tip (`origin/main`) | `080d1104dc0d3ab912c2828020e4e535ed3dc3bd` |
| Product candidate (unchanged) | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` |
| Last release tag (annotated → commit) | `v0.3.0` object `74d9c54c` → `a0e17ab25d7f493948a1321c302574ac579a5ce5` |
| Previous release tag | `v0.2.0` object `11e9661a` → `f8ab77cd0cb51549d4b7dcda2346c07f178906ee` |

`git fetch origin --tags --prune` exit 0 at 12:49Z. Local tag objects and forge refs agree (`ls-remote --tags origin`: v0.2.0/v0.3.0 only, both with peeled `^{}` entries) — no tag divergence.

## Decision basis — carry fire, product tree unchanged

`git diff --name-only 30cbe04 080d110 -- . ':!.coding-hermes' ':!.gitreins' ':!evidence' ':!reports'` → **empty** (exit 0, no output). The 14 commits between the candidate and the tip are releng board/evidence bookkeeping only. Candidate conclusions therefore carry BOUND-VIA-ANCESTOR to their original endpoint `30cbe04`.

## Semver census (fresh at tip)

`conventional-commit-census.py` over `a0e17ab..080d110` (v0.3.0 peeled tag → tip): **762 non-merge commits**, sum_check 762/762 — feat 36, fix 75, chore 124, docs 32, test 16, ci 5, other_conventional 457 (board 333, evidence 45, foreman 26, lifecycle 19, dogfood 13, qa 12, wip 2, housekeeping 1), non_conventional 17. **breaking_subjects 0, breaking_footers 0** → `bump_rule=minor` → **v0.4.0** proposed, no major owed, no major confirmation needed. feat is static at 36 across passes 59–66, so the proposal is unchanged.

## Exact-SHA CI truth

| SHA | Run | Check-run/job | Step | Counters |
|---|---|---|---|---|
| `080d110` (tip) | 48759153292 | 149894289170 | 8 `run the gate (tests/gate.sh)` | **2 failed / 782 passed / 231 skipped** in 145.70s |
| `30cbe04` (candidate) | carried | 149749615389 | 8 same arm | 2 failed / 782 passed / 231 skipped (pass-59/64 readings) |

**CORRECTION OF RECORD — the hosted failure log is NOT empty.** Passes 62 and 64 and the 12-17-52 ledger record state that the failure log was empty and the precise cause unverified. Re-probed this pass: `gh api repos/coding-hermes/auger/actions/jobs/149894289170/logs` returns **122,592 bytes**, and its short test summary names both failures verbatim:

- `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint` — `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`
- `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember` — same `SystemExit` at `auger.py:562`

The exact-tip red is therefore **attributed**, not unattributed: it is the chronic token-less-runner arm owned by QA-AUGER-23 / AUG-225, identical in shape and counters to the candidate. Check-run annotations alone expose only a Node-20 deprecation warning plus "Process completed with exit code 1"; the job-log route is what names the tests. docs-check and the two live DuckBrain/JEV arms were **skipped** in this run and remain UNVERIFIED at this SHA.

## Chronic push-arm tally

Basis (unchanged from passes 56–64): `ci.yml` **push** runs on main created after `2026-12-07T16:59:50Z`, `--limit 200` fully covers the window (oldest in window 2026-12-07T17:35:58Z, newest 2026-12-11T09:58:24Z).

- **112 push runs / 112 failure / 0 success / 0 other.** Prior count 109 → **+3**.
- No new failing arm and no flaky→deterministic flip: the three added runs sit on product-identical trees and fail the same step-8 arm. Owned by AUG-225; remedy is open PR #3. Tally extension, not a new finding.
- Red of record for the tip: run 48759153292.

## Release surface (live)

- `gh release list` → v0.3.0 (Latest, published 2026-10-22T22:27:48Z) and v0.2.0 (2026-09-30T21:47:14Z). No drafts.
- v0.3.0 assets: `auger-0.3-py3-none-any.whl`, `auger-0.3.tar.gz`, `SHA256SUMS` — the 3-asset contract holds.
- **v0.4.0 absent from both surfaces**: `gh release view v0.4.0` → "release not found"; remote tags list has no v0.4.0. No sibling publication.

## Version hygiene

All surfaces still name the uncut version — correct for NO CUT:

- `auger.py:78` → `AUGER_VERSION = "0.3"`
- `docs/openapi.yaml:11` → `x-auger-cli-version: '0.3'` (info.version 0.1.0 is the separate frozen API-contract axis, not CLI drift)
- `CHANGELOG.md` → `## v0.3` (tagged 2026-10-22) plus a non-empty `## Unreleased` (44 bullets)

## Release driver preflight — RE-MEASURED GREEN

Repository tooling exists and is tracked (RELEASE-016): `scripts/release.sh` (nine ordered steps) with a documented read-only dry-run mode in `docs/RELEASE.md`. Probe this pass: isolated linked worktree `/home/kara/.hermes/cache/scratch/auger-p66-probe` on scratch branch `releng/pass66-probe` at `080d110`, repository venv first on PATH, **exit 0**. Preflight reported: tree clean at `080d110`; tag v0.4.0 free; `AUGER_VERSION 0.3 -> 0.4.0`; `## Unreleased` 44 bullets → `## v0.4.0` + fresh Unreleased; steps 2–9 planned; nothing mutated. This independently confirms the pass-64 finding that the earlier "step 1/9 refused" blocker was probe-shape (a bare interpreter resolving the gitignored `build/` dir as a namespace package), not a repository fault — RELEASE-024 stays open for the hardening it asks for and is **not** a cut blocker.

Steps 2–9 were not executed: unauthorized and the gate step would run the same red `tests/gate.sh` arm.

## GitReins

Working-tree store `.gitreins/history/2026-12-11/` holds five verdict dirs, all `passed=false`:

| Run dir | pass_class | Graded commit |
|---|---|---|
| 4ea266e3 | degraded | `30cbe04` |
| 7bb445de | degraded | `30cbe04` |
| 93aa76e0 | degraded | `30cbe04` |
| a7de83f1 | judged | `30cbe04` |
| d9367b09 | judged | `4d83ba8` (orphaned rework object) |

**No candidate-bound PASS verdict.** Absence at the tip proven against the persisted ref: `git grep -l 080d1104dc… refs/gitreins/history` → **exit 1, no output**; positive control `git grep -l 30cbe04bf1… refs/gitreins/history` → 6 paths, **exit 0**. The absence is a measurement, not a missing ref.

## Dogfood

Newest product-walk battery is `auger-dogfood-2026-12-02-16-14-05`, whose own `00-identity.txt` declares `tree: 790f663f57225b2b39218e61056e0cc9ecbed469`. Under the row's acceptance allowlist (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`), `790f663..080d110` moves **12 shipped paths** (auger.py, docs/VERBS.md, docs/openapi.yaml, scripts/bind_row_evidence.py, scripts/gen_openapi.py, skills/auger-usage/SKILL.md + 1 reference, tests/gate.sh, tests/test_auger.py, tests/test_openapi_parity.py, tests/test_row_evidence_binding.py, tests/test_start_project_ids.py). Dogfood for this candidate is **UNVERIFIED** — ancestor-bound with coverage unverified, not coverage.

## Deployed binary

**ABSENT**, verified four ways (no positive control available): not on `PATH`; no `/home/kara/.local/bin/auger`; `systemctl --user list-units 'auger*'` → 0 units; no `auger.py` process and no listener on :18214 (the pass-56-era orphan is gone). Absence of a deployment is not staleness, and it is not evidence the shipped artifact works.

## Board

Authority-tree census at `080d110`: **354 rows** — 33 pending / 2 blocked / 1 review / 314 complete / 4 done. Release-relevant open rows: **RELEASE-019** (P1, this rolling row), **RELEASE-022** (P3 chore, TR-251 completion path), **RELEASE-023** (P2 bug, guard red on bookkeeping-only carriers), **RELEASE-024** (P3 bug, driver probe shadowing).

## Pull request

**PR #3** (QA-AUGER-23 fix): open, head `301d52737fe486511486e248c38d9c83208275b2`, 1 file +13/−1, updated 2026-12-09T07:15:26Z, **mergeable now `true`** (previous passes recorded UNKNOWN — this is a fresh reading). Base `dff194aa` is far behind main; its own pull_request run 48250467987 was green on that older base, so a rebase plus fresh exact-SHA CI is still owed. Merging is outside a verify-only satellite.

## Standing disclosures (unchanged unless noted)

- Canonical checkout `/home/kara/auger` is at `1665abe`, **2 ahead / 5 behind** `origin/main`. Unpushed product commit `70996cd742086b82fe13c5e0ab752da496d291a0` (`fix(tier)` REVIEW-AUGER-010 rework: auger.py +18/−3, tests/test_auger.py +24) sits on no remote branch, so a cut at `origin/main` would ship the candidate **without** that remedy-gating correction. Unpushed board commit `1665abe` closes REVIEW-AUGER-010 and files INT-AUG-CORPUS-001 (P1 corpus drift). This verify-only pass pushed neither.
- The checkout's index carries a **staged stale copy of RELEASE-024** (1 line, `tasks.jsonl`) that origin already has at `080d110`; it was preserved untouched and not staged into this pass's carrier.
- **Stranded sibling carrier:** branch `releng/pass65` / worktree `/home/kara/auger-wt-releng65` at `146835e` (2026-12-11T12:33:52Z) is **unpushed**. Its own minting fire (tick 12-17-52) declared it must not be published without correction — it overclaims the hosted log, deployed-binary absence and authorization status, and its hook bypass used a historical guard receipt. It was neither published nor adopted here. Pass 65 ordinal is attributed to that fire; this pass takes **66**.
- Judge-lane `.gitreins/history/2026-12-11/` is untracked residue in the canonical checkout (counts as dirt for the guard).

## Ordered blockers (driver gate order)

1. **Mechanical build/gate** — step 5 of the driver runs `tests/gate.sh`; red on the AUG-225 arm (two token-less start tests). Remedy carried by open PR #3.
2. **Mechanical CI** — no green exact-SHA hosted run at candidate or tip; 112/112 push runs failure in the measured window.
3. **Mechanical verdict** — no candidate-bound PASS GitReins verdict (4 verdicts at the candidate, all false).
4. **Mechanical content** — REVIEW-AUGER-010 rework unpushed; corpus drift refuses guarded commits.
5. **Authorization** — none given, and a verify-only lane could not cut even with it.

## Rule-fired

The lane's always-on rules fired as follows: product-delta carry instead of re-census of changed trees (zero product paths → the census was still re-derived fresh and agreed); exact-SHA CI per SHA rather than latest-main; chronic-arm tally recounted rather than inherited; verdict absence proven against the persisted ref with a positive control; carried vs measured evidence labelled (candidate CI carried, driver preflight measured, dogfood carried-and-stale); no tag, no carrier in a verify-only pass beyond the readiness/board carrier.

## Wave budget

**0 of 2 spent.** Nothing measured this pass is new dispatchable work for a verify-only satellite: the red is owned by AUG-225 / QA-AUGER-23 (with an open PR), the corpus drift by the unpushed INT-AUG-CORPUS-001 row filed by the foreman lane, the driver hardening by RELEASE-024, and the carrier-landing failure by RELEASE-023. No new `RELEASE-*` row was filed; the one correction this pass owes (the falsified "hosted log empty" claim) is an audit event on the owning rows, not a new work item.

## Unblock path

Merge PR #3 (or land an equivalent token-less-runner fix), land `70996cd`, clear the corpus drift, then take a fresh exact-SHA green run at the resulting product tip plus a candidate-bound PASS verdict and a fresh dogfood battery; after that one authorized `scripts/release.sh` run completes the v0.4.0 cut. Every mechanical precondition is otherwise green.
