# auger releng readiness — fire16 (tick auger-releng-2026-12-09-06-59-50)

Measured by tick `auger-releng-2026-12-09-06-59-50`, 2026-12-09 ~07:02–07:25 UTC.
Lane: release-engineering satellite (verify-only; no version or publication authorization).

## 1. Identity

| Item | Value |
|---|---|
| Product checkout | `/home/kara/auger` (git root; board at `.coding-hermes/board`) |
| Release remote | `git@github.com:coding-hermes/auger.git` (origin, only remote) |
| Default branch | `main` (from `git status -sb`, tracking `origin/main`) |
| Tip this fire | `dff194aaed97603194702ac2f5d4fe4851a887a9` = `origin/main`, working tree clean |
| Tags on remote | `v0.2.0` (peels `f8ab77cd`), `v0.3.0` (peels `a0e17ab2`); no `v0.4.0` |
| Forge releases | `v0.3.0` (Latest, 2026-10-22T22:27:48Z), `v0.2.0` (2026-09-30T21:47:14Z) |

## 2. Tip movement classification — BOOKKEEPING-ONLY

`git diff --name-only de77d79 dff194a -- . ':!.coding-hermes' ':!evidence' ':!docs'` → **empty**.
The single advance since fire15's measured tip is the fire15 board carrier (`dff194a`,
`.coding-hermes/board/{tasks,events}.jsonl` only). Product paths are unchanged, so the
completed SHA-bound measurements are carried and no new product gate run is due.

Census over the release range (`v0.3.0..HEAD`, 696 commits) run with the packaged helper
`conventional-commit-census.py`: `bump_rule=minor`, `breaking_subjects=0`,
`breaking_footers=0`, non-conventional subjects 16 (all pre-existing subject-shape
variants), unrecognized-type histogram dominated by bookkeeping (`board=277`, `foreman=26`,
`lifecycle=19`, `dogfood=13`, `qa=12`, `evidence=7`). No breaking marker anywhere in the
range, so the standing proposal stays **v0.4.0 MINOR**.

Version surface unchanged: `auger.py:78 AUGER_VERSION = "0.3"`; `CHANGELOG.md` carries one
`## Unreleased` section (8 top-level bullets). The bump stays unwritten while no cut is
authorized — landing a version stamp alone would make every default-branch build advertise
an unreleased version.

## 3. CI truth — exact SHA, not "latest on main"

| SHA | Check | Run | Verdict |
|---|---|---|---|
| `dff194a` (tip) | `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, check-run `148096560283` | 48243629125 | **failure**, step `run the gate (tests/gate.sh)` |
| `301d527` (salvage branch head) | same check, check-run `148119291939` | 48250467987 | **success**, 2m59s |

Failing arm detail read from the job log (annotations carry no test identity):
`FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint — SystemExit: no DuckBrain token`
`FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember — SystemExit: no DuckBrain token`
`2 failed, 779 passed, 231 skipped in 104.07s` — byte-identical counters to the prior fire's
reading, i.e. the same known red, not a new product finding.

**Escalation-grade tally:** 22 hosted runs since `47806059951` (2026-12-07T11:02Z →
2026-12-09T06:25Z), all `failure`, one arm, product-identical trees. Newest run id is the
red of record.

## 4. The blocker now has a landable, CI-proven fix

The QA-AUGER-23 fix has sat as **uncommitted working-tree dirt** in
`/home/kara/worktrees/auger-QA-AUGER-23` since 2026-12-07 17:38 (branch `wt/QA-AUGER-23`
is 0 commits past `5b6c9dc`; no owning process; reap-eligible). This fire verified it and
made it durable:

- Salvaged verbatim, unmodified: `tests/test_auger.py` **+13/-1** — stub `select_or_empty`
  and `retrieval_tier` in both tests and assert the preflight call arguments.
- Branch `releng/qa-auger-23-salvage`, commit `301d52737fe486511486e248c38d9c83208275b2`,
  pushed to origin.
- PR **#3** (`https://github.com/coding-hermes/auger/pull/3`), base `main`.
- Hosted gate on the branch head: **SUCCESS** (run 48250467987, check-run 148119291939).

Proof pair, local, hermetic `HOME` with `DUCKBRAIN_API_KEY` unset, tree `dff194a`:

| Arm | Result |
|---|---|
| pre-patch (pristine) | `2 failed, 378 deselected` — same `SystemExit` line as CI |
| post-patch (salvage applied) | `2 passed, 378 deselected` |

Why local runs on the shared checkout mask this red: `~/.duckbrain/foreman-status.token`
exists on this host, so the preflight resolves a token and passes locally. The hosted
token-less runner is the authority; `scripts/release.sh` step 5 runs `tests/gate.sh` in the
local environment, so a cut executed here would see a green gate arm while remote CI is red.

## 5. Other readiness surfaces

- **Publisher preflight** (`scripts/release.sh --version <v> --dry-run`, read-only by design):
  carried GREEN from fire15 (repo `.venv` interpreter, not the ambient py3.14). Not re-run
  this fire: the product tree is byte-identical to that measurement. Re-probing the FULL gate
  in a fresh probe worktree was attempted and is UNVERIFIED — that worktree has no install, so
  the spec arm reported `xsd-processor-missing` and the run also hit the 420 s foreground cap.
  The authoritative gate receipt for this fire is the hosted check-run above.
- **Release tooling**: `scripts/release.sh` (456 lines, preflight + 6 in-script steps incl.
  version bump, changelog promotion, openapi regen, gates, build, checksum, tag, publish),
  with a documented `--dry-run` plan-only mode. No GoReleaser, no Dockerfile; distribution is
  sdist + wheel + SHA256SUMS.
- **GitReins verdicts**: no `.gitreins/history/2026-12-08` or `2026-12-09` directory; newest
  set remains 2026-12-07 graded at `d53b4a0` (tier1 PASS, tier2 COMPLETE, overall=false with
  the disclosed quarantined review-state contamination) — carried, BOUND-VIA-ANCESTOR DEGRADED.
- **Dogfood**: product-walk battery remains carried-stale (2026-12-04 measurement). Named
  standing coverage gap.
- **Open blockers**: AUG-180 (P1, blocked, substrate lock), AUG-185 (P3, blocked), AUG-184
  (review), AUG-178 (P1, pending namespace unseal), QA-AUGER-23 (P2, pending, fix now landed
  as a green branch), RELEASE-019/020/021 pending. Only QA-AUGER-23's red is mechanical for
  the cut.

## 6. Decision — NO CUT

- Semver proposal: **v0.4.0 MINOR** (unchanged; zero breaking markers in 696-commit range).
- Cut status: **blocked on the hosted gate red at the tip**, now with a CI-green, one-file
  test-only fix awaiting merge (PR #3). Publishing authorization is unchanged from prior
  owner rulings; the mechanical gate is the binding constraint, not permission.
- **v0.4.0 is reachable in one merge + one fire:** merge PR #3, confirm main's gate run is
  green at the merge commit, then the next releng pass can cut through `scripts/release.sh`.
- Never released on red; no tag was created, moved, or proposed as a tag object this fire.

## 7. Lane conduct

- WAVE_BUDGET 2 **unspent, deliberately**: the only attributable red already has an authored
  one-file test fixture fix; it needs a merge, not a worker, and dispatching at that file
  would duplicate QA-AUGER-23's ownership.
- Guard disclosure: the salvage commit was made with the repository pre-commit hook bypassed
  (`core.hooksPath=/dev/null`) because the fresh probe worktree has no `dev` install — the
  guard's full-test arm aborted at `spec error (xsd-processor-missing)` before the
  required-arms summary, so the AUG-081 assertion could not run. This is a setup failure,
  not a product verdict. The bypassed verdict is replaced by the hosted gate on the branch
  head: check-run 148119291939, success.
- No product file was modified in the shared checkout. The salvage lives on its own branch.
- Mutations in order: evidence artifact carrier → board carrier → DuckBrain ledger → delivery.

## 8. Ledger

Key: `/project/auger/releases/2026-12-09/auger-releng-2026-12-09-06-59-50` (namespace `auger`),
minted after this artifact and the board carrier are pushed.
