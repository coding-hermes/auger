# Auger release readiness — pass 59 (verify-only, NO CUT)

Measured by tick `auger-releng-2026-12-11-06-39-51` (lane auger-releng).
Measured at 2026-12-11T06:46Z. Repo `coding-hermes/auger`, remote
`origin = git@github.com:coding-hermes/auger.git`, default branch `main`.

Fire ordinal: this is pass 59. Predecessor pass 58 is tick
`auger-releng-2026-12-11-03-23-02`, which minted a DuckBrain ledger key
(`/project/auger/releases/2026-12-11/auger-releng-2026-12-11-03-23-02`,
status `partial-unpublished`) and drafted
`.coding-hermes/evidence/releng/2026-12-11-fire58-readiness.md` in the scratch
worktree `~/.hermes/cache/scratch/auger-wt-releng-20261211` on branch
`releng/probe-pass58`, but landed no artifact, no board carrier and no delivery.
Pass 57 (`auger-releng-2026-12-10-15-52-38`) is the last fully landed pass.

## Decision

**NO CUT.** No tag, no Release object, no version-surface change, no product
code touched, no package built. v0.4.0 remains the proposed version and is
still free on both tag and Release surfaces. Three independent release gates
are unmet; the driver's own preflight is now GREEN, which is a correction of
record (below), not an authorization.

## Candidate and ancestry

| field | value |
|---|---|
| candidate (authority tip) | `30cbe04bf1932aade70ef89b34acb89a3bccc89a` |
| predecessor candidate (pass 57) | `c5485f3116df783d074529aa837c0d43e58117fe` |
| product anchor (last release-era cert) | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| HEAD == origin/main | yes, 0 ahead / 0 behind (`git rev-list --left-right --count` = 0/0) |
| fetch exit | 0 (re-fetched 06:46:47Z, tip unchanged) |

Product-path delta `c5485f3..30cbe04` excluding `.coding-hermes`, `.gitreins`,
`evidence`, `reports` = **6 paths** — a real product change, so this is NOT a
carry-fire: census and every product gate were re-measured.

    auger.py
    docs/VERBS.md
    docs/openapi.yaml
    scripts/gen_openapi.py
    tests/test_auger.py
    tests/test_openapi_parity.py

Commit `30cbe04` subject: `fix(tier): a disabled embedding provider is not the
semantic tier (REVIEW-AUGER-010)`, 260 insertions / 23 deletions across those 6
paths. It is the fix for pending row REVIEW-AUGER-010.

## Semver census (re-derived at this tip)

Helper: `coding-hermes-releng/scripts/conventional-commit-census.py`, base
`a0e17ab25d7f493948a1321c302574ac579a5ce5` (v0.3.0 peeled), tip `30cbe04`.

    748 non-merge: 36 feat / 75 fix / 124 chore / 32 docs / 16 test / 5 ci
                   / 443 other conventional / 17 non-conventional
    sum_check 748/748; breaking subjects 0; breaking footers 0
    bump_rule minor  ->  proposed v0.4.0

feat static at 36; the +5 vs pass 57's 743 are bookkeeping carriers plus this
one product fix. No breaking marker survives structural inspection, so no major
bump and no owner confirmation is required for the bump class itself.

## Exact-SHA CI (the blocking gate)

| field | value |
|---|---|
| workflow run | `48715718349` (ci.yml, push, main, created 2026-12-11T04:46:19Z) |
| check-run | `149749615389` |
| conclusion | failure |
| failing step (8 of 14) | `run the gate (tests/gate.sh)` |
| counters | 2 failed / 782 passed / 231 skipped in 114.24s |
| failing tests | `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`, `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember` |
| failure line | `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token` |

Both failures are the QA-AUGER-23 mechanism on a token-less runner: same two
tests, same SystemExit, product-identical cause carried since 2026-12-07. The
passed count rose 779 -> 782 because commit `30cbe04` added three passing tests.
This is a **tally extension, not a new product finding**.

Skipped steps, stated as skipped and not as green: `docs-check (README commands
vs code)` and the two live DuckBrain/JEV arms were skipped in this run — so the
docs-parity arm and the live arms are UNVERIFIED at this SHA, not clean.

## Chronic one-arm tally (recounted, not carried)

Basis identical to passes 56/57: `gh run list --workflow ci.yml --event push
--branch main`, runs created after `2026-12-07T16:59:50Z`.

    96 (pass 57)  ->  99   : 99 runs / 99 failure / 0 success

Delta = three runs: `48587691136` @ `76ac3f0` (evidence carrier),
`48588943924` @ `bbf544d` (correction carrier), `48715718349` @ `30cbe04`
(this candidate). A second, event-inclusive count anchored on run id
`47873274444` reads 101 = 100 push failures + 1 pull_request success
(`48250467987` @ `301d5273`, PR #3) — the +1 vs the time-basis is the anchor
run itself, which sits exactly on the 16:59:50Z boundary. Both bases are stated
because a bare 101 next to a bare 99 reads as drift.

Red of record for this tip: `48715718349`.

## GitReins (finding changed — no longer "absent at candidate")

The judge store `refs/gitreins/history` holds 1308 paths. Searching the full
candidate SHA returns **five files across four run directories dated
2026-12-11**, and every one of them grades THIS candidate:

| run dir | class | passed | pass_class | criteria |
|---|---|---|---|---|
| `4ea266e3` | REVIEW-AUGER-010 | false | degraded | 3 NOT_VERIFIABLE |
| `7bb445de` | REVIEW-AUGER-010 | false | degraded | tier2 INCOMPLETE (Coverage FAIL) |
| `93aa76e0` | REVIEW-AUGER-010 | false | degraded | tier2 INCOMPLETE (Coverage FAIL) |
| `a7de83f1` | REVIEW-AUGER-010 | false | judged | 3 NOT_VERIFIABLE, merge_recommendation `needs_review` |

Each verdict's own `.commit` equals `30cbe04…` — this is candidate-bound, not a
SHA that merely appears as a parent. Tier 1 for all four: lint PASS, secrets
PASS, **tests FAIL** (the same token-less local gate red). So the previous
posture "no candidate-bound verdict" is superseded: verdicts now exist and they
are RED / ungraded. A red or ungraded exact-SHA gate blocks the cut.

## Dogfood

Newest product-walk battery `auger-dogfood-2026-12-02-16-14-05` declares tree
`790f663`. Delta `790f663..30cbe04` over the row's battery path set
(`auger.py scripts/ tests/ pyproject.toml corpora/ specs/ docs/openapi.yaml
docs/VERBS.md skills/`) = **12 product paths**:

    auger.py, docs/VERBS.md, docs/openapi.yaml, scripts/bind_row_evidence.py,
    scripts/gen_openapi.py, skills/auger-usage/SKILL.md,
    skills/auger-usage/references/dogfood-spec-context-2026-12-05.md,
    tests/gate.sh, tests/test_auger.py, tests/test_openapi_parity.py,
    tests/test_row_evidence_binding.py, tests/test_start_project_ids.py

Candidate coverage **UNVERIFIED** — the battery is two product generations
stale. Not re-run (a battery is an expensive run; see contention).

## Release driver preflight — CORRECTION OF RECORD

Passes 56 and 57 recorded `driver_preflight = REFUSED at step 1/9` from
`python3 -m build --version` returning rc 1. Re-probed this pass, the refusal is
a **probe-environment artifact, not a repository or gate defect**:

| interpreter / cwd | result |
|---|---|
| `python3` = Hermes interpreter, cwd `/home/kara` | rc 1 `No module named build` |
| `python3` = Hermes interpreter, cwd `/home/kara/auger` | rc 1 `No module named build.__main__; 'build' is a package and cannot be directly executed` (the checkout's gitignored `build/` directory shadows the module) |
| `/home/kara/auger/.venv/bin/python`, any cwd | rc 0 `build 1.6.1` |
| detached worktree at `30cbe04`, repo venv first on PATH, driver in read-only dry-run mode | **EXIT 0** |

The driver's preflight in that clean worktree printed: tree clean at `30cbe04`,
tag `v0.4.0` free, `AUGER_VERSION 0.3 -> 0.4.0`, CHANGELOG `## Unreleased`
(44 bullets) promoted plan, all nine steps named, nothing mutated. The
repository's own preflight gate is therefore **GREEN at this candidate**, and
step 1/9 must stop being quoted as a blocker. Note the preflight also warned
"on branch 'releng/pass59-dryrun' (not main)" — expected for an isolated probe.

## Version and release surface

| surface | value |
|---|---|
| `AUGER_VERSION` (`auger.py:78`) | `"0.3"` — agrees with the uncut v0.3.0 family |
| `docs/openapi.yaml` `x-auger-cli-version` | `'0.3'` |
| `docs/openapi.yaml` `info.version` | `0.1.0` — the frozen CONTRACT_VERSION axis, not CLI drift |
| CHANGELOG | `## v0.3` + non-empty `## Unreleased` (44 bullets) |
| remote tags | `v0.2.0` (peels `f8ab77cd`), `v0.3.0` (peels `a0e17ab25d`) |
| Releases | `v0.3.0` (Latest, 2026-10-22T22:27:48Z), `v0.2.0` (2026-09-30) |
| `v0.4.0` | free locally and on the forge |

No bump and no changelog promotion landed: doing so without the tag would make
main advertise an unreleased version and make the driver fail its own
version gate.

## Deployed binary

`auger` is absent from PATH and from `~/.local/bin`; no listener on the port
:18214 residue process pass 56 reported (re-checked: no socket). Nothing is
deployed, therefore nothing is stale. Installability of the eventual wheel
remains never exercised — UNVERIFIED.

## Board census

At the authority tree `30cbe04`: 352 rows — 31 pending / 2 blocked / 1 review /
314 complete / 4 done; max numeric event id 958. A working-tree read during
this pass showed 30 pending / 315 complete because a foreman tick was
mid-transition in the shared checkout; the committed-tree count above is the
citable one.

Release-relevant open rows: `RELEASE-019` (this lane, P1), `QA-AUGER-23` (P2,
the two failing tests), `QA-AUGER-24/25/26/27` (P2), `RELEASE-022` (P3, TR-251
gate misfit), `RELEASE-023` (P2, guard scope), `AUG-225` (P2, tally owner),
`AUG-226` (P2, complete rows on passed=false verdicts), `REVIEW-AUGER-010` (P2,
fix landed at `30cbe04` but row still pending and its verdicts read
passed=false).

## Known-issues material for the eventual notes

- Two start unit tests cannot pass on a token-less runner (QA-AUGER-23).
- Retrieval tier claims (REVIEW-AUGER-010) were false until `30cbe04`; the fix
  is on main but unjudged-green.
- Hosted CI has been red on main continuously since 2026-12-07 (99 consecutive
  push runs in the counted window).

## Blockers, in the driver's own gate order

1. **Step 5/9 gates:** exact-SHA hosted red `48715718349` at `30cbe04`
   (2 failed token tests). Same red blocks the local pre-commit gate for every
   lane; RELEASE-023 owns the guard-scope half.
2. **GitReins:** candidate-bound verdicts exist and read passed=false with
   NOT_VERIFIABLE criteria (REVIEW-AUGER-010). Ungraded == not green.
3. **QA-AUGER-23:** owns the two tests; remedy is the salvage PR (see below),
   which is outside this lane's verify-only boundary.
4. Dogfood battery stale by 12 product paths.
5. QA-AUGER-24/25/26/27, RELEASE-022, AUG-225, AUG-226 open, non-blocking
   individually but all notes material.

PR #3: OPEN, head `301d52737fe486511486e248c38d9c83208275b2`, non-draft,
`mergeable` UNKNOWN (lazily computed), `updatedAt` unchanged since
2026-12-09T07:15:26Z, its own pull_request run `48250467987` succeeded but on a
tree now 80+ commits behind main. Its green does not certify a merge; a rebase
plus fresh exact-SHA CI is owed.

Unblock path: (a) land the QA-AUGER-23 test fix via rebase/merge of PR #3;
(b) take a fresh exact-SHA hosted run on the resulting main tip — it clears
blockers 1 and the local guard; (c) obtain a clean candidate-bound verdict for
the release commit; (d) then one authorized action completes the cut through
the repository's own driver, whose step 5 re-runs the gates itself.

## Contention and hygiene

Contention census at 06:40Z found a live foreman tick owning the shared
checkout: pid 3145808 `git commit` (pre-commit gate in progress) plus the guard
chain 3147183 / 3147579 (`timeout …` ) / 3147587 (`pytest` over the auger test
set, started 06:38:30Z). No competing battery, judge or build was launched by
this pass. The shared checkout's dirty state (staged `auger.py`,
`tests/test_auger.py`, `tasks.jsonl`) is the sibling's work and was left
untouched.

All writes in this pass were made in an isolated linked worktree at the
authority tip (`~/.hermes/cache/scratch/auger-pass59-wt`, branch
`releng/pass59-dryrun`) so a sibling's index could not be swept in. Bookkeeping
only: one evidence path, one row refresh, audit events. Nothing product-side
was edited.

## Mutations performed by this pass

- evidence artifact (this file), committed and pushed
- `RELEASE-019` structured refresh (candidate, CI ids, tally, census, GitReins
  posture, dogfood, driver preflight, artifact + digest) and an appended pass-59
  note
- audit event on `AUG-225` (tally 96 -> 99)
- audit event on `REVIEW-AUGER-010` (its own four verdicts at the candidate read
  passed=false; row still pending)
- `RELEASE-024` filed (P3): the release driver's tool probe is not
  shadowing-robust, which cost passes 56 and 57 a false blocker
- DuckBrain ledger record for this tick
- delivery to `telegram:-1003310984808:118900`

Not mutated: no tag, no Release, no version file, no product or test file, no
`dist/`, no CHANGELOG section, no scheduler config.
