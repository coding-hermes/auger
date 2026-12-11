# Auger release readiness — pass 61 (carry fire, tally moved)

Measured by tick `auger-releng-2026-12-11-07-57-10` (lane auger-releng).
Measured at 2026-12-11T07:58Z–08:20Z. Repo `coding-hermes/auger`, release remote
`origin = git@github.com:coding-hermes/auger.git`, default branch `main`
(verified with `git ls-remote --symref origin HEAD`).

**Decision: NO CUT.** v0.4.0 remains proposed and unauthorized. The product tree is
byte-identical to the certified candidate; the chronic hosted red is the same arm;
one new material fact (an unpushed product commit) and one predecessor claim needing
correction are recorded below.

## Fire identity

This is pass 61. The lane's ledger family for today
(`/project/auger/releases/2026-12-11/*` in the `auger` DuckBrain namespace, `event`
domain) held exactly three keys before this pass —
`…03-23-02` (pass 58, ledger-only), `…06-39-51` (pass 59) and `…07-08-55` (pass 60).
No key named this tick, and no carrier in `git log` names this tick, so this is the
first fire of `auger-releng-2026-12-11-07-57-10`. The predecessor pass 60 landed
evidence carrier `42e5e9c` and board carrier `677254a`, then pointer refresh `94e654a`.

## Product delta — carry receipt

```
git -C /home/kara/auger fetch origin --tags      # exit 0
git diff --name-only 30cbe04 origin/main -- . ':!releng' ':!.coding-hermes' ':!reports' ':!.gitreins'
# (no output) exit 0
```

Zero product paths between the certified candidate
`30cbe04bf1932aade70ef89b34acb89a3bccc89a` and the measured tip
`94e654a01b6ecc2ad92df04f4cb496ce93e370dd`.

The unfiltered delta is four BOOKKEEPING paths and nothing else:

```
.coding-hermes/board/events.jsonl
.coding-hermes/board/tasks.jsonl
.coding-hermes/evidence/releng/2026-12-11-fire59-readiness.md
.coding-hermes/evidence/releng/2026-12-11-fire60-readiness.md
```

Per the carry rule, an unchanged product tree does not owe a re-census, a re-judge or a
re-run of product gates. This pass therefore CARRIES the candidate's verdicts and gate
results, bound to `30cbe04`, and states which fire measured them:

| gate | binding | value | measured by |
|---|---|---|---|
| product CI at candidate | run 48715718349 @ `30cbe04` | failure (two QA-AUGER-23 token tests) | pass 60 |
| product CI at tip | run 48734716794 @ `94e654a` | failure (same arm) | **this pass** |
| GitReins at candidate | 4 verdicts @ `30cbe04` | all `passed=false` | passes 59/60 + this pass (readback) |
| release driver preflight | `scripts/release` absent; `python3 -m build` probe | REFUSED-STEP-1 (carried) | pass 56/57 |
| dogfood | battery `auger-dogfood-2026-12-02-16-14-05` @ tree `790f663` | UNVERIFIED (6 divergent product paths) | carried |
| deployed binary | no `auger` on PATH; `auger-fastbuild.service` inactive/dead | UNVERIFIED | **this pass** |

## Hosted CI at the measured tip (fresh, this pass)

`gh api repos/coding-hermes/auger/commits/94e654a01b6ecc2ad92df04f4cb496ce93e370dd/check-runs`
returns exactly one check run:

| field | value |
|---|---|
| run | 48734716794 |
| job | 149812228455 |
| step | `run the gate (tests/gate.sh)` |
| conclusion | failure |
| counters | **2 failed, 782 passed, 231 skipped in 123.81s** |
| failing tests | `test_start_prints_the_ignored_project_id_hint`, `test_start_with_empty_seed_never_calls_remember` |
| failure class | `SystemExit: no DuckBrain token` (QA-AUGER-23 token-scope arm) |

The predecessor (pass 60) recorded the same counters on its own tip: **2 failed / 782
passed / 231 skipped** (123.51s). Identical counters and identical failing-test names at
a different commit on a product-identical tree — this is the SAME arm re-firing, i.e. a
tally extension, not a new product finding. `gh run view --log-failed` printed nothing;
the counters above were read from the job log endpoint for job 149812228455.

## Chronic one-arm tally (MOVED 102 → 104)

Basis: `gh run list --repo coding-hermes/auger --workflow ci.yml --event push --branch main
--limit 200`, filtered to runs created after the last PRODUCT commit
(2026-12-07T16:59:50Z), recounted this pass rather than inherited.

| field | value |
|---|---|
| total | **104** |
| failure | 104 |
| success | 0 |
| oldest counted | 47880701717 @ `534d25f`, 2026-12-07T17:35:58Z |
| newest (red of record) | 48734716794 @ `94e654a`, 2026-12-11T07:14:39Z |
| predecessor's figure | 102 (pass 60) |

The +2 is the two bookkeeping carriers landed by pass 60 after it pinned its own number:
`48734640405` @ `677254a` and `48734716794` @ `94e654a`, both on a product-identical
tree (0 product paths). This is the documented carrier-catch-up pattern — a carrier's own
red post-dates the artifact that measured the tally, so the next pass folds it in.

Tally extension only: the owning row (`AUG-225`) already tracks this arm, and no dispatch
changes. No new RELEASE-* row is filed for it.

## GitReins at the candidate — FAIL, and the degraded pass class

Four verdicts graded `30cbe04bf1932aade70ef89b34acb89a3bccc89a` are present under
`.gitreins/history/2026-12-11/`:

| run dir | graded commit | `passed` | `pass_class` |
|---|---|---|---|
| 4ea266e3 | 30cbe04 | false | degraded |
| 7bb445de | 30cbe04 | false | degraded |
| 93aa76e0 | 30cbe04 | false | degraded |
| a7de83f1 | 30cbe04 | false | judged |

On `4ea266e3` the stages read: tier1 FAIL (`tests` arm, `2 failed, 1009 passed, 4 skipped`
in the local FULL gate — a different pair from the hosted token arm), tier2 verdict
`COMPLETE` but its coverage item `NOT_VERIFIABLE` ("Coverage FAILED — not verifiable —
needs human review"), and `fix_verification` capped the verdict at `needs_review` with
2 `not_fixed` + 1 `partially_fixed` disposition on the REVIEW-AUGER-010 findings.

Read as: a red exact-SHA gate at the candidate. An earlier README of this lane's
positions might read the `COMPLETE` tier2 string as a pass — it is not; `passed` is
false and the coverage item is ungraded.

## New material this pass

1. **Tally moved 102 → 104** (above) — carrier catch-up, no new failure class.
2. **An unpushed PRODUCT commit exists outside the authority tree.** The canonical
   checkout `/home/kara/auger` sits at local `main = 4d83ba8a74a95d3a0aae1d2d1e8bfc6f9dce6cf1`
   (`fix(tier): disabled-provider degraded-write remedy gates on ENABLED, not healthy
   (REVIEW-AUGER-010 rework)`), authored 2026-12-11T02:58:00-05:00 = 07:58Z by
   `totalwindupflightsystems <totalwindupflightsystems@gmail.com>`, one commit AHEAD of
   `30cbe04` and six BEHIND `origin/main`. It touches product paths (`auger.py`,
   `tests/test_auger.py`). It is **not in the release candidate**: the candidate remains
   `30cbe04`, and this pass did not push it — a verify-only lane does not push another
   lane's product work. It must be pushed by its owner before it can affect a cut.
   While this pass was measuring, the same tree was observed first with both files
   STAGED (`M` in the index) and then committed, so a live writer owns it — see the
   contention note below.
3. **Predecessor claim corrected.** The pass 60 row title says the judge-red rework is
   "staged-uncommitted". As of 07:58Z it is COMMITTED at `4d83ba8` but UNPUSHED. The row
   is corrected in this pass's carrier rather than left to imply staged work.

## Contention / write-side census

`scripts/contention-census.sh /home/kara/auger` showed no test/guard/build runner owning
the checkout; the only `cwd` owners are this session's shell, one long-lived `python3`
(probe target, not a runner), and an ACTIVE worker scope:
`hermes-worker-proc_bcbbdfbeafdb.scope` running
`…/scratch/auger-fm-20261211-0143/run-complete-xai.sh` — a GitReins task-complete run
against this checkout. No competing gate or battery was launched by this pass; all board
writes were done in an isolated detached worktree at the fetched authority tip
(`.hermes/cache/scratch/auger-releng-p61`), never in the shared checkout.

## Release surface

| field | value |
|---|---|
| remote tags | `v0.2.0` (obj 11e9661 → f8ab77c), `v0.3.0` (obj 74d9c54 → a0e17ab) |
| latest release | `v0.3.0`, published 2026-10-22T22:27:48Z, not draft |
| in-tree version | `AUGER_VERSION = "0.3"` (auger.py:78) — matches the released tag |
| next bump | minor → v0.4.0 (36 feat subjects in the census; none breaking) |
| PR #3 | OPEN, head `301d52737fe486511486e248c38d9c83208275b2`, mergeable UNKNOWN, updated 2026-12-09T07:15:26Z |
| release tooling | none of its own: no `scripts/release*`, no Makefile release target, no `docs/RELEASE-*`. Tracked as completed rows RELEASE-015 (no tag CI trigger) and RELEASE-016 (no release tooling/docs) |

Version hygiene holds (`AUGER_VERSION 0.3` ≡ tag `v0.3.0`), so a v0.4.0 cut still needs a
prep commit bumping the constant — unchanged from pass 57–60.

## Ordered blockers (driver gate order)

1. Exact-SHA hosted CI is RED at `94e654a` (run 48734716794) and RED at the candidate
   `30cbe04` (run 48715718349) — the two QA-AUGER-23 token tests. NO CUT without an
   explicit owner override.
2. Candidate-bound GitReins verdicts FAIL (4/4, 3 degraded, one capped `needs_review` with
   ungraded coverage). NO CUT.
3. The repository has no release driver to probe, and the documented build probe
   (`python3 -m build`) still refuses at STEP 1 — carried from pass 56/57, not re-run here.
4. Explicit cut authorization for v0.4.0 is absent (last authorization covered v0.3.0,
   RELEASE-010/014).

## Rule-fired line

Carry rule fired: product tree identical to the certified candidate over a bookkeeping-only
delta ⇒ no re-census, no re-judge, no artifact-for-verdict; this artifact exists only
because the tally MOVED and a predecessor claim needed correction. Tally-extension rule
fired: same step name and identical counters on a product-identical tree ⇒ tally +2, no new
finding, no new row.

## Carry-forward

Rows left untouched and still owed by their owners: `RELEASE-022` (P3, TR-251 close-path
misfit for readiness rows), `RELEASE-023` (P2, full-gate pre-commit guard on bookkeeping-only
carriers), `AUG-225` (chronic tally owner), `AUG-226` (complete rows on failing verdicts).
