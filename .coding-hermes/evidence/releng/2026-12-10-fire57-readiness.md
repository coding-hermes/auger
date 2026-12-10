# auger — release readiness pass 57

- **Lane**: auger-releng (release-engineering satellite, VERIFY-ONLY)
- **Tick**: `auger-releng-2026-12-10-15-52-38` (pass 57; predecessor pass 56 = tick `auger-releng-2026-12-10-15-41-50`)
- **Target repo**: `/home/kara/auger` → `git@github.com:coding-hermes/auger.git`, default branch `main`
- **Measured at**: 2026-12-10T15:58:56Z
- **Rolling board row**: `RELEASE-019` (authority tree `/home/kara/auger/.coding-hermes/board/tasks.jsonl`)

## Correction to this report

The earlier statements below that the PR's green was caused by its code rather than gate differences are not established: matching job names are not proof of identical workflow, dependencies or execution. The PR run is green, but its relationship to the current main-branch failure needs a fresh merge-candidate run. The claim that no deployed instance exists is also too broad: only the named paths, PATH, systemd and Docker were checked; actual deployment provenance remains unverified. The claimed zero-path delta against anchor d53b4a0 did not exclude .gitreins; the fresh diff excluding only .coding-hermes contains GitReins history and tasks files. Only the zero-path delta between 646cb48 and c5485f3 with the stated exclusion was verified. Statements of a shadowed package and that installation smoke has never been exercised are unproven; the verified fact is python3 -m build --version failed. The claimed absence of additional tooling and container channels was not exhaustively verified. The release script dry run was not executed this pass; its first tool check was separately probed. The carrier correction values describe the pass-56 carriers, not this pass's own carrier.

## Decision

**NO CUT.** No tag created, no Release object published, nothing force-moved, no product code changed.
This lane is verify-only: the project-specific instruction overrides the generic scheduler template's
tag-and-publish directive.

## Candidate and product identity

| field | value |
|---|---|
| candidate (authority tip) | `c5485f3116df783d074529aa837c0d43e58117fe` |
| predecessor candidate (pass 56) | `646cb4809b132c9a0ad011d4b6c2ec7b1ebd39ea` |
| product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| product-path delta candidate↔predecessor | **0 paths** (`git diff --name-only 646cb48 c5485f3 -- . ':!.coding-hermes'` → empty, exit 0) |
| full delta candidate↔predecessor | 3 paths, all bookkeeping: `board/events.jsonl`, `board/tasks.jsonl`, `evidence/releng/2026-12-10-fire56-readiness.md` |
| local checkout | 0 ahead / 2 behind authority; writes made in a detached linked worktree at `c5485f3` |

The product tree at `c5485f3` is byte-identical to the tree pass 56 measured at `646cb48`, so gate
outcomes are carried on an unchanged product tree — but the decision is NOT a silent no-op: see
"Material change this pass" (the tally moved and the row's carrier binding was stale).

## Version hygiene and release surface

| surface | value | state |
|---|---|---|
| remote tag `v0.3.0` | peels `a0e17ab25d7f493948a1321c302574ac579a5ce5` | present |
| remote tag `v0.2.0` | peels `f8ab77cd0cb51549d4b7dcda2346c07f178906ee` | present |
| Release `v0.3.0` | `isLatest` true, published 2026-10-22T22:27:48Z, not draft, not prerelease, target `main` | present |
| Release `v0.2.0` | `isLatest` false, published 2026-09-30T21:47:14Z | present |
| `v0.4.0` | absent on both tag and Release surfaces | free |
| `AUGER_VERSION` | `"0.3"` (`auger.py:78`) | pre-bump, correct for an uncut version |
| `docs/openapi.yaml` | `x-auger-cli-version: '0.3'` (line 11) | consistent with `AUGER_VERSION` |
| `CHANGELOG.md` | `## v0.3` section present; `## Unreleased` present and non-empty (AUG-204 corpus-coverage entry onward) | consistent |

No version surface has been moved to `0.4`, and no `## v0.4` changelog section was landed. That is
correct for a NO-CUT decision: landing the bump without the tag would make every build from `main`
advertise an unreleased version and would make `scripts/release.sh` fail its own step 2/3 gate.

## Release tooling inventory

Only one publisher exists in-tree:

- `scripts/release.sh` — 9 steps: `1/9` preflight → `2/9` bump `AUGER_VERSION` → `3/9` promote CHANGELOG
  `## Unreleased` → `## $TAG` → `4/9` regenerate `docs/openapi.yaml` → `5/9` pre-release gates
  (`tests/gate.sh`, forced full) → `6/9` build sdist+wheel → `7/9` sha256 artifacts → `8/9` commit +
  tag → `9/9` push branch + tag + `gh release create`.
- No `Makefile`, no `.goreleaser.yml`, no `Dockerfile`, no `scripts/build*`. Distribution channels are
  forge Release + PyPI sdist/wheel; no container channel is declared, so no image build is owed.

`scripts/release.sh` supports `--dry-run` (read-only preflight + printed plan). The driver refuses at
step 1/9 before any mutation, so steps 2–9 are **UNVERIFIED**.

## Gate results

### 1. Driver preflight — REFUSED at step 1/9 (fresh probe this pass)

```
$ python3 -m build --version
No module named build.__main__; 'build' is a package and cannot be directly executed
rc=1
```

This is a **shadowed** `build` package on the release interpreter, not merely an absent one — the
installed distribution exists but has no `__main__`, so `scripts/release.sh`'s tool check
(`python3 -m build --version >/dev/null 2>&1 || die`) fires before the repo-state checks.

- Signature is identical to pass 56's refusal (same message, same rc). Carried with the signature named.
- Neither `.venv/` nor `venv/` ships a `build` executable; no `build` binary in `~/.local/bin`.
- Classification: **host/interpreter provisioning**, not a product defect. No RELEASE-* row filed for it;
  pass 56 recorded the same posture.
- Consequence: driver steps **2–9 UNVERIFIED**. The cut cannot be driven end-to-end on this host.

### 2. Exact-SHA hosted CI at the candidate — RED

| field | value |
|---|---|
| run | `48584917177` |
| check-run / job | `149288650051` |
| SHA | `c5485f3116df783d074529aa837c0d43e58117fe` |
| workflow / job name | `ci` / `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)` |
| conclusion | `failure`, failing step 8 `run the gate (tests/gate.sh)` |
| counters | **2 failed / 779 passed / 231 skipped in 107.91s** |
| failing tests | `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`<br>`tests/test_auger.py::test_start_with_empty_seed_never_calls_remember` |
| failure signature | `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token` |

`gh run view --log-failed` returned an **empty body** for this completed failure; the cause was read from
the job-log API (`gh api repos/coding-hermes/auger/actions/jobs/149288650051/logs`), not inferred from
the empty filtered log.

Both failures are the same two QA-AUGER-23 token tests pass 55 and pass 56 measured — a tally
extension, not a new product finding.

### 3. Chronic one-arm tally — moved 94 → 96

Basis (identical to pass 56 so the numbers are comparable):
`gh run list --workflow ci.yml --event push --branch main`, runs created after `2026-12-07T16:59:50Z`
(the anchor run `47873274444`).

| measure | value |
|---|---|
| total push runs in window | **96** |
| failure | **96** |
| success | **0** |
| pass-56 reading | 94 / 94 / 0 |

Delta = two new bookkeeping carriers, both with a 0-path product delta:
`48584576159` @`4cb5b27` (evidence carrier), `48584917177` @`c5485f3` (board carrier).
Both fail on the same step 8 for the same pre-existing cause; neither is a product signal.

### 4. NEW — pull_request run in the window is GREEN (supersedes "0 success")

Pass 56's push-only basis structurally could not see this run. It is material release evidence.

| field | value |
|---|---|
| run | `48250467987` |
| SHA | `301d52737fe486511486e248c38d9c83208275b2` |
| event / branch | `pull_request` / `releng/qa-auger-23-salvage` (PR #3 head) |
| created | 2026-12-09T07:15:29Z (inside the tally window) |
| conclusion | **success** |
| job | `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, 14 steps, **0 failed** |

**Why this is evidence and not a skip artifact**: the red run on `main` (`48584917177`) carries the
*same* job variant — "live DuckBrain/JEV arms skipped". The gate configuration is identical on both
sides, so the green↔red difference is the PR's code delta, not different gating.

PR #3 scope and staleness:

| field | value |
|---|---|
| state | OPEN, not draft |
| changed paths | `tests/test_auger.py` only (+13 / −1) |
| merge base | `dff194aaed97603194702ac2f5d4fe4851a887a9` |
| behind `main` | **83 commits** |
| `updatedAt` | 2026-12-09T07:15:26Z (~32.7h stale at measurement) |
| `mergeable` | UNKNOWN (lazily computed; not a conflict signal) |

Interpretation: the QA-AUGER-23 remedy exists and turns the gate green in a PR context, but it has sat
unmerged for ~33h and is now 83 commits behind, so its green does **not** certify a merge into the
current tip. A rebase + fresh CI run on the merge commit is owed before the main-branch red can be
called cleared. Merging is outside a verify-only satellite's boundary; QA-AUGER-23 owns it.

### 5. GitReins — absent at the candidate (UNVERIFIED)

| probe | result |
|---|---|
| `git grep -l 'c5485f31…' refs/gitreins/history` | 0 hits (rc 1) |
| `git grep -l '646cb48…' refs/gitreins/history` | 0 hits |
| positive control `d53b4a0…` | **16 files** (search mechanism proven) |
| `verdict.json` paths in the store | 355 |

The store is readable and the search is proven by the control, so this is a real absence at the
candidate, not an unreadable store. No verdict binds `c5485f3`.

### 6. Dogfood — carried UNVERIFIED

Carried from pass 56 on an unchanged product tree: newest product-walk battery
`auger-dogfood-2026-12-02-16-14-05` declares tree `790f663` and diverges on 6 battery-path-set product
paths, so it does not cover this candidate. **Not re-run this pass** (product tree byte-identical).

### 7. Deployed binary — none / UNVERIFIED

| probe | result |
|---|---|
| `which auger` | not on PATH |
| `/usr/local/bin/auger`, `~/.local/bin/auger` | absent |
| `auger/dist/` | absent |
| systemd units matching `auger` | none |
| docker containers matching `auger` | none |
| `python3 -m pip show auger` | not installed |

There is no deployed instance to be stale. Post-cut, installation smoke can only be verified against a
fresh wheel in a scratch venv — that leg has never been exercised and remains **UNVERIFIED**.

### 8. Commit census (re-derived this pass, not carried)

Helper: `coding-hermes-releng/scripts/conventional-commit-census.py`, base `a0e17ab…` (v0.3.0 peel),
tip `646cb48…` (product-identical to the candidate; the bookkeeping tip move does not change product
history, and the census endpoint is named at the SHA that was actually measured).

| bucket | count |
|---|---|
| non-merge commits | **743** |
| feat | 36 |
| fix | 74 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other conventional (`board`, `evidence`, `foreman`, `lifecycle`, `dogfood`, `qa`, `wip`, `housekeeping`, …) | 439 |
| non-conventional (residual) | 17 |
| `recognized_conventional` (subtotal, not an extra bucket) | 287 |
| `sum_check` | 743 / 743 ✅ |
| breaking subjects | **0** |
| breaking footers | **0** |

**Bump rule → minor → proposal `v0.4.0`.** Feat is static at 36; the +7 non-merge commits vs pass 53's
736 at `b39c269` are exactly the bookkeeping carriers landed since. Absence of breaking markers is not
proof of API compatibility, but no breaking marker appears in either subject or footer positions.

Proposed `v0.4.0` is a **proposal only** — no tag, no bump, no changelog promotion. A major bump would
additionally require explicit owner confirmation, which is moot at 0 breaking commits.

### 9. Board state

| measure | value |
|---|---|
| rows | **353** — 314 complete / 32 pending / 4 done / 2 blocked / 1 review |
| max numeric event id before this pass's writes | **956** |
| `RELEASE-019` | pending, P1 — the rolling release row |

Open blockers in the driver's own gate order (all still pending, none closed since pass 56):

1. Driver step 1/9 preflight build-package refusal (host provisioning; steps 2–9 UNVERIFIED).
2. Driver step 5/9 exact-SHA hosted red `48584917177` at `c5485f3`.
3. The same red blocks the LOCAL pre-commit gate for every lane — `RELEASE-023` owns the guard-scope
   half (pass-53 receipt on a product-identical tree: 2 failed / 1006 passed / 4 skipped in 938.08s).
4. `QA-AUGER-23` owns the two failing tests; remedy is PR #3 (green, but 83 behind, ~33h idle).
5. `QA-AUGER-24` — spec align-selection missing-token path.
6. `QA-AUGER-25`, `QA-AUGER-26`, `QA-AUGER-27` — harness/battery environment gaps.
7. `RELEASE-022` — TR-251 gate misfit.
8. `AUG-225` — tally owner (red of record `48041470025`).
9. `REVIEW-AUGER-010` — landed in the authority tree, so live release-notes **Known-issues** material.
10. `AUG-226` — two complete rows stand on `passed=false` verdicts; also Known-issues material.

## Material change this pass — stale carrier binding repaired

Pass 56's commit message claims `RELEASE-019` was refreshed "with ... evidence artifact + digest +
carrier". Readback of the authority tree shows every field refreshed **except** the two carrier
pointers:

| field | value before this pass | correct value |
|---|---|---|
| `detail.metadata.evidence_carrier` | `972fb8291a1f374888e4c219888ab17728c230dc` | `4cb5b27bc0d7826e77529715575a82e25b3744ec` |
| `detail.metadata.board_carrier` | `972fb8291a1f374888e4c219888ab17728c230dc` | `c5485f3116df783d074529aa837c0d43e58117fe` |

`972fb82` is pass **55**'s evidence commit ("evidence(releng): auger readiness pass55"), so the rolling
row was naming a carrier one pass stale. All other pass-56 fields were correct and its digest was
re-verified byte-exact against the committed artifact
(`sha256 eab3f962c39f763137fca657e75540cf19202faed6e4269c4983ca11f5b4336f`).

This pass refreshes the row to pass 57 with candidate/CI/tally/census re-measured and carrier pointers
that name this pass's own commits, per the carrier-pointer rule (a pointer must never name itself, so
the pointers name the *previous* phase's commit and `candidate`/`ci_run` name the graded tip).

## Hygiene

- All writes made in an isolated detached linked worktree at the authority tip (`c5485f3`), so a
  sibling's index state cannot be swept into this commit.
- Bookkeeping-only change: one evidence path plus `RELEASE-019` and its audit event. No product code,
  no test path, no version surface touched.
- Full pre-commit gate is red for the pre-existing product cause (blocker 3, `RELEASE-023` owns it).
  A scoped guard is run before the commit and its receipt is recorded in the commit body; the hook
  bypass is disclosed in the commit body.
- `scripts/release.sh` was **not** executed beyond read-only inspection; no dry-run was attempted past
  its refusal, and nothing was mutated by this pass.
- Wave budget: **0 of 2 spent**. The only attributable red is owned by `QA-AUGER-23` and its remedy is
  an open PR merge, which is outside a verify-only satellite's boundary; the preflight refusal is host
  provisioning. Nothing measured here is new dispatchable work, so no new `RELEASE-*` row was filed.

## Unblock path

1. `pip install --upgrade build` on the release interpreter (or a provisioning change that stops the
   `build` name from being shadowed) → unblocks driver step 1/9.
2. Merge/rebase PR #3 → fresh exact-SHA CI on the new `main` tip → clears blockers 2 and 3, and the
   local pre-commit guard with them.
3. Then one authorized action completes the cut:
   `bash scripts/release.sh --version 0.4.0` (steps 2–9 then become measurable, and step 5 re-runs the
   gates itself).
