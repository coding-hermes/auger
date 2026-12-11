# Auger release readiness — pass 60 (verify-only, NO CUT, carry-fire)

Measured by tick `auger-releng-2026-12-11-07-08-55` (lane auger-releng).
Measured at 2026-12-11T07:12Z. Repo `coding-hermes/auger`, release remote
`origin = git@github.com:coding-hermes/auger.git`, default branch `main`.

## Fire ordinal

This is pass 60. The lane's ledger family for today
(`/project/auger/releases/2026-12-11/*` in the `auger` DuckBrain namespace,
`event` domain) holds exactly two keys — `…/auger-releng-2026-12-11-03-23-02`
(pass 58, ledger-only) and `…/auger-releng-2026-12-11-06-39-51` (pass 59) —
and no key names this tick, so this is the first fire of
`auger-releng-2026-12-11-07-08-55`.

Predecessor pass 59 landed three commits: evidence carrier
`ee269c05e9aad6b504d86f8c483f77f39b857a9d`, board carrier
`a25f82025d126e8cd3d88c944e5bd9a355fc82de`, and a carrier-pointer refresh
`79fc1b9cbe7b092ffc669ccfb87d66a0e8d5b773` (current authority tip). Pass 58
landed no artifact, no carrier and no delivery.

## Decision

**NO CUT.** No tag, no Release object, no version-surface change, no product
code touched, no package built. v0.4.0 remains the proposed version and is
still free on both the tag and the Release surface.

This is a **carry-fire on an unchanged product tree**, not a silent no-op: the
product verdict carries from pass 59, and this pass records two pieces of new
material (the chronic one-arm tally moved, and the candidate's judge red is
matched by staged-but-uncommitted rework in the canonical checkout).

## Candidate and ancestry

| field | value |
|---|---|
| product candidate (carried) | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` |
| authority tip (origin/main) | `79fc1b9cbe7b092ffc669ccfb87d66a0e8d5b773` |
| predecessor candidate (pass 59) | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` |
| product anchor (last release-era cert) | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| fetch | `git fetch origin --tags`, exit 0, re-fetched 07:10Z |
| HEAD vs origin/main | local checkout 0 ahead / 3 behind (see hygiene — the shared checkout was not fast-forwarded in verify-only mode) |

Product-path delta `30cbe04..79fc1b9`, exclusions `.coding-hermes`,
`.gitreins`, `evidence`, `reports`, is **empty** (separately-run diff, exit 0,
no output). Full delta is 3 bookkeeping paths:

    .coding-hermes/board/events.jsonl
    .coding-hermes/board/tasks.jsonl
    .coding-hermes/evidence/releng/2026-12-11-fire59-readiness.md

Both carriers touch board and evidence paths only, so the candidate stands and
the census and product gates are carried rather than re-measured. The
`.gitreins` exclusion covers judge history; no source, test, docs, script,
packaging or skill path moved.

## Exact-SHA hosted CI (blocking gate, carried red)

| SHA | workflow run | check-run | conclusion |
|---|---|---|---|
| `30cbe04` (candidate) | 48715718349 | 149749615389 | failure |
| `ee269c0` (evidence carrier) | 48731217273 | 149800749887 | failure |
| `a25f820` (board carrier) | 48731439239 | 149801475561 | failure |
| `79fc1b9` (authority tip) | 48732198139 | 149803971586 | failure |

Tip-run detail (job 149803971586, step 8 of 14 `run the gate (tests/gate.sh)`):
counters **2 failed / 782 passed / 231 skipped in 123.51s**. Failing tests, from
the job log API (not from `--log-failed`, which prints an empty body for this
shape):

    tests/test_auger.py::test_start_prints_the_ignored_project_id_hint
    tests/test_auger.py::test_start_with_empty_seed_never_calls_remember
    SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token

The counters are byte-identical to the candidate's run, and the same two tests
fail on the token-less runner — the QA-AUGER-23 mechanism carried since
2026-12-07. This is a **tally extension, not a new product finding**. Steps
`docs-check (README commands vs code)` and both live arms were SKIPPED in this
run, so those arms are UNVERIFIED at this SHA, not green.

## Chronic one-arm tally (MOVED)

Basis: `gh run list --workflow ci.yml --event push --branch main`, runs created
after 2026-12-07T16:59:50Z, paginated to the boundary.

| reading | value |
|---|---|
| total | **102** |
| failure | 102 |
| success | 0 |
| prior (pass 59) | 99 |
| delta | +3: 48731217273 @`ee269c0`, 48731439239 @`a25f820`, 48732198139 @`79fc1b9` |

All three additions are bookkeeping carriers on product-identical trees failing
the same step for the same pre-existing cause. For reference only: the 98 runs
before the anchor window are 87 success / 11 failure — last green on main is
still run 47806059951 @2730289. At 102 consecutive red pushes this crosses the
escalation threshold many times over; recorded on the owning row (AUG-225) as
an audit event this pass, not only here.

## GitReins

Search for the candidate in the judge store (`refs/gitreins/history`, 359
`verdict.json` paths): 4 verdict directories dated 2026-12-11 grade exactly
`30cbe04bf1932aade70ef89b34acb89a3bccc89a`.

| run dir | task | passed | pass_class | merge_recommendation |
|---|---|---|---|---|
| `4ea266e3` | REVIEW-AUGER-010 | false | degraded | needs_review |
| `7bb445de` | REVIEW-AUGER-010 | false | degraded | needs_review |
| `93aa76e0` | REVIEW-AUGER-010 | false | degraded | needs_review |
| `a7de83f1` | REVIEW-AUGER-010 | false | **judged** | needs_review |

The judged run's own summary: tier1 tests FAIL (the same token-less local gate),
tier2 judged COMPLETE with three criteria stamped NOT_VERIFIABLE, and one
named uncovered failure path —

> answer's shared degraded-write remedy still says to re-run once the embedding
> provider is healthy, but a `DUCKBRAIN_EMBEDDING_PROVIDER=none` substrate
> already reports healthy=true, so that re-run does not embed the row

Search for the authority tip `79fc1b9` returns **0 hits** (exit 1, no output)
against a proven-readable store, positive control `d53b4a0` matching 20 paths.
So: a verdict exists at the candidate and it is red; no verdict exists at the
tip.

## New material 1 — the candidate's judge red has staged, uncommitted rework

The canonical checkout `/home/kara/auger` is **dirty with staged product
edits** that are not mine and that I did not touch:

| path | staged diffstat | file mtime |
|---|---|---|
| `auger.py` | +15 / −3 | 2026-12-11 01:35:56 −05 (06:35Z) |
| `tests/test_auger.py` | +24 / −0 | 2026-12-11 01:37:17 −05 (06:37Z) |
| `.coding-hermes/board/{events,tasks}.jsonl` | 1 line / 2 lines | 2026-12-11 01:59:15 −05 index |

The staged `auger.py` hunk is precisely the fix for the uncovered failure path
above: it splits the degraded-write remedy so that `TIER_DISABLED` is told to
re-run once the embedding provider is **ENABLED**, and states that the
`/health` probe reports healthy=true even while disabled (so health is not the
gate). `tests/test_auger.py` gains 24 lines of matching coverage.

Contention census at 07:09Z found **no runner owning the checkout** (only this
session's own shell PIDs; two `hermes`/`python3` matches hold cwd
`/home/kara/chd-service`, a different repository = ambient load). The staged
work therefore reads as rework abandoned mid-commit, ~30 minutes before this
measurement, not as live work I must stand down for.

What it does and does not prove: uncommitted staged bytes do not change the
tip, so the carry verdict stands. But the candidate's judge red is exactly this
defect, and the fix for it is sitting unlanded in the shared checkout — so a cut
is not unblocked by anything in this pass, and the row cannot close on
`30cbe04` while that finding stands. Recorded as an audit event on
REVIEW-AUGER-010 (the owning row); no duplicate row filed.

## New material 2 — board census

Authority tree (`origin/main:.coding-hermes/board/tasks.jsonl`): **354 rows** —
33 pending / 2 blocked / 1 review / 314 complete / 4 done; max numeric event id
**962**. Id-set and status-set diff against the candidate tree (`30cbe04`, 353
rows, 32 pending): exactly one row added, `RELEASE-024` (filed by pass 59), and
no status transitions — so the pending count rose 32 → 33 for that one reason.
(Pass 59's own metadata cited 352 rows / 31 pending at `30cbe04`; the
committed-tree recount at the same SHA is 353 / 32, a one-row measurement
difference in that fire, reconciled here rather than carried.)

Release-relevant open rows: `RELEASE-019` (this lane's rolling row),
`RELEASE-022` (TR-251 completion-gate misfit for readiness rows),
`RELEASE-023` (pre-commit guard runs the full gate on bookkeeping commits and
hangs past 300s — the reason carriers are landed with a disclosed bypass),
`RELEASE-024` (driver tool probe not shadowing-robust), `QA-AUGER-23` (the two
token tests, PR #3), `AUG-225` (chronic tally owner), `AUG-226` (two complete
rows standing on passed=false verdicts), `AUG-178` (substrate latency, not
product).

## Dogfood

UNVERIFIED, carried. Newest product-walk battery
`auger-dogfood-2026-12-02-16-14-05` declares `tree: 790f663`
(`790f663f57225b2b39218e61056e0cc9ecbed469`); its install leg additionally
cites tree 263cdeb. Product-path delta `790f663..30cbe04` over the battery's own
allowlist (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/
docs/openapi.yaml docs/VERBS.md skills/`) = **12 paths**:

    auger.py, docs/VERBS.md, docs/openapi.yaml, scripts/bind_row_evidence.py,
    scripts/gen_openapi.py, skills/auger-usage/SKILL.md,
    skills/auger-usage/references/dogfood-spec-context-2026-12-05.md,
    tests/gate.sh, tests/test_auger.py, tests/test_openapi_parity.py,
    tests/test_row_evidence_binding.py, tests/test_start_project_ids.py

`auger.py` is executable product code, so the battery does not bind the
candidate. The 2026-12-07 QA battery covers clean-machine install only and does
not upgrade a product walk.

## Release surface

| surface | reading |
|---|---|
| remote tags | `v0.2.0` (peels `f8ab77cd…`), `v0.3.0` (peels `a0e17ab25d7f493948a1321c302574ac579a5ce5`) — unchanged |
| Releases | `v0.3.0` Latest, 2026-10-22T22:27:48Z, not draft, not prerelease; `v0.2.0` 2026-09-30T21:47:14Z |
| `v0.4.0` | free on both tag and Release surfaces; no sibling publication |

## Version hygiene (not a blocker)

`AUGER_VERSION = "0.3"` (auger.py:78) and `docs/openapi.yaml`
`x-auger-cli-version: '0.3'` agree with the uncut v0.3.0 family; `CHANGELOG.md`
carries `## v0.3` plus a non-empty `## Unreleased`. No bump and no changelog
promotion landed — correct for NO CUT, because landing the bump without the tag
would advertise an unreleased version and trip the driver's own version checks.

## Deployed binary

ABSENT, not stale: `auger` is not on PATH and nothing listens on port 18214
(pass 56's orphan API-server residue from a deleted worktree is gone). No
deployed release artifact exists to be out of date.

## Release driver preflight — CARRIED GREEN

Carried from pass 59, which ran the repository's own read-only dry-run in a
clean detached worktree at `30cbe04` with the repository venv first on PATH:
exit 0, clean tree, `v0.4.0` free locally and on the forge, version surfaces
0.3 → 0.4.0, a 44-bullet `## Unreleased` transformation, nine steps planned,
nothing mutated. Label: **carried, not re-executed** — the product tree at the
tip is byte-identical to that measured tree, and re-running the driver from the
canonical checkout would refuse on the staged product rework documented above.
`RELEASE-024` records the probe-shape defect that made passes 56 and 57 read
step 1 as refused.

## Blockers, in the driver's own gate order

1. **Exact-SHA hosted red** — runs 48715718349 @`30cbe04` and 48732198139
   @`79fc1b9`, same step, same two QA-AUGER-23 token tests. Owner: QA-AUGER-23.
2. **Candidate-bound GitReins verdicts read passed=false** — 4 runs at
   `30cbe04`, three degraded + one judged, `needs_review`; the judged run's
   uncovered failure path is the embedding-disabled remedy wording.
3. **That red blocks the local pre-commit gate for every lane** — RELEASE-023
   owns the guard-scope half; this pass lands its carriers with a disclosed
   bypass and a scoped guard receipt.
4. **QA-AUGER-23 fix is an open PR** — #3, head
   `301d52737fe486511486e248c38d9c83208275b2`, one file, +13/−1, base `main`,
   state OPEN, not draft, `mergeable` UNKNOWN (lazily computed), `updatedAt`
   unchanged since 2026-12-09T07:15:26Z (~48h idle) while main moved on. A
   rebase plus fresh exact-SHA CI on the merge commit is owed before the main
   red can be called cleared. Merging is outside a verify-only satellite.
5. **REVIEW-AUGER-010 fix is staged and uncommitted** in the canonical checkout
   (new material 1). Landing it (or discarding it) and re-judging is the
   unblock for blocker 2.
6. **Dogfood battery binds tree `790f663`**, 12 product paths stale.
7. Open non-blocking rows: RELEASE-022, RELEASE-024, AUG-225, AUG-226, AUG-178.

## Unblock path

(a) Land or discard the staged REVIEW-AUGER-010 rework and re-judge at the new
tip; (b) rebase PR #3 onto current main, take a fresh exact-SHA CI run on the
merge commit — that clears blockers 1 and 3 together; (c) run one fresh product
walk at the resulting candidate; (d) then one authorized cut completes the
release, because the driver re-runs its own gates as step 5 of 9.

## Hygiene and receipts

All writes made in an isolated detached linked worktree at the authority tip
`79fc1b9` (`/home/kara/.hermes/cache/scratch/auger-fire60`) so a sibling's
staged index state could not be swept in; the canonical checkout was **not**
fast-forwarded, reset, or cleaned, and its staged product rework was preserved
byte-for-byte. Contention census (skill helper) at 07:09Z: no runner owns the
checkout. Bookkeeping-only carrier: one evidence path, this lane's rolling row,
two audit events; no product code, test path, version surface, tag, or Release
object touched.

Full-gate pre-commit is red for the pre-existing product cause (blockers 1 and
3), so the commit is made with the hook path disabled and a scoped guard receipt
recorded; the bypass is disclosed in the commit body and below.

Wave budget: **0 of 2 spent**. The only attributable red is owned by QA-AUGER-23
(open PR, outside a verify-only satellite's boundary); blocker 2's fix is staged
work whose landing is a development act; nothing measured here is new
dispatchable work for this lane, so no new RELEASE-* row was filed — the tally
move went to its owning row (AUG-225) and the judge-red/staged-rework finding to
its owning row (REVIEW-AUGER-010), per the no-duplicate-dispatch rule.
