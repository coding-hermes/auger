# auger releng readiness — pass 40 (tick auger-releng-2026-12-10-01-32-27)

Measured by tick `auger-releng-2026-12-10-01-32-27` (releng satellite, verify-only).
Measurement window: `2026-12-10T01:33:00Z` → `2026-12-10T01:45:00Z` (`date -u`).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree passes
22/24/26/27/29/32/33/34/35/36/37/38/39 certified: product-path delta **0** from both the last
product anchor `d53b4a0` and the predecessor tip `e80770e`. The exact-SHA hosted gate is **RED**
on the **57th** consecutive failure of the same arm across product-identical trees — two further
failing push runs since pass 39, each read from its own job log. The single landed remedy remains
PR #3, still open and unmerged at ~18.4 h.

This is a fresh tick over an unchanged product tree ~23 min after pass 39. It mints no new semver
census (tree identity carries it), carries every SHA-bound measurement by tree identity, and
re-measures the moving quantities: exact-tip CI, the chronic-arm tally, the release surface, the
pull-request state, the GitReins store, board state, and deployed-binary staleness.

Measured classes that moved since pass 39: the tally (55 → 57), the board's maximum numeric event
id (908 → 911), the pull-request age (17.9 h → 18.4 h). No new product commit, no new tag, no new
release object, no GitReins store change, no new dogfood battery, no change in the nonterminal
census.

One structural defect is repaired by this pass: **RELEASE-019's structured `detail.metadata` was
stale at pass 35** while its title and note advanced through pass 39 (title says pass 39, metadata
still names candidate `4dee8a0`, tally 45, run `48410260917`). The rolling row's structured binding
is rewritten here to pass-40 values in the same carrier as the note, so a machine reader no longer
inherits a 45-run-old reading.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `ref: refs/heads/main`) |
| Candidate / tip | `01947015d25ff655ae0945d1d8efc71df8bc73d6` == `origin/main` (`git rev-list --left-right --count` → `0 0` after fetch; `git status --porcelain` empty) |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33), `829b4d0` (34), `4dee8a0` (35), `ddd93bc` (36), `7085b00` (37), `dced7eb` (38), `e80770e` (39) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`); `git merge-base --is-ancestor` → rc 0 |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 0194701 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Tip advance since pass 39 | `e80770e` → `0194701`, two commits, bookkeeping only: `f5a3ae3` (pass-39 evidence artifact) and `0194701` (pass-39 RELEASE-019 note + AUG-225 tally-55 audit + RELEASE-023 audit). Raw changed-path set is exactly `.coding-hermes/board/events.jsonl`, `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/evidence/releng/2026-12-10-fire39-readiness.md`. |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; exact-ref probe for `refs/tags/v0.4.0` printed nothing (exit 0) ⇒ absent. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, marked Latest) and `auger v0.2.0` (2026-09-30T21:47:14Z). No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md` carries `## v0.3`, one `## Unreleased` with **8** top-level bullets |
| Release tooling | `scripts/release.sh` (nine ordered steps, read-only `--dry-run`) + `docs/RELEASE.md`; unchanged in this window (they sit inside the 0-path product delta); no Makefile, no GoReleaser, no Dockerfile, no publish-registry path |
| Contention | `contention-census.sh /home/kara/auger` → `cwd owners inside the checkout: (none)`, `runner matches naming the checkout: (none)`. Newest wave manifest `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ checkout quiet for this measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `01947015d25ff655ae0945d1d8efc71df8bc73d6` returns exactly one check-run: id `148817248849`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `status=completed`,
   `conclusion=failure`, `annotations_count=2`; workflow run **`48448182188`** (`push`, created
   `2026-12-10T01:24:58Z`, 2m20s). Failing step, read from the jobs API: `run the gate
   (tests/gate.sh)` — the only failing step of the only job. Counters and identities from the JOB
   log (`actions/jobs/148817248849/logs`):

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: ...
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...
   2 failed, 779 passed, 231 skipped in 117.77s (0:01:57)
   ```

   Annotations: one `warning` (Node.js 20 → 24 deprecation on `actions/checkout@v4` /
   `actions/setup-python@v5`) and one `failure` (`Process completed with exit code 1.`,
   `.github` line 386). The warning is a toolchain notice, not a gate finding. Byte-identical
   counter shape and identical test identities to the prior 55 ⇒ **same arm, no new product
   finding**. Wall clock moved; counters and identities did not.

2. **FLAKY-ARM TALLY: 55 → 57.** Basis, stated honestly: the 55 is **carried** from pass 39
   (which carried 52 from 38, 49 from 37, 47 from 36, 45 from 35, 42 from 34, 40 from 33, 37 from
   32, 36 from 29). This pass independently re-measured **two** further failing push runs, both on
   product-identical trees (each touches only `.coding-hermes/`), same step, same two tests, same
   counters:

   | run | head | created | job | step | counters |
   |---|---|---|---|---|---|
   | `48446890101` | `f5a3ae3` | 2026-12-10T01:15:45Z | `148812765587` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 138.58s` |
   | `48448182188` | `0194701` | 2026-12-10T01:24:58Z | `148817248849` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 117.77s` |

   Counter and test-identity evidence was read from each job log, not inferred from one. Red of
   record for this tip: **`48448182188`**. The 20-run list window is **20 failure / 0 success** —
   every entry a `push` event on the single `ci` workflow. Escalation posture unchanged and now
   one notch deeper: 57 consecutive one-arm failures across product-identical trees with one
   unchanged, unmerged remedy (PR #3).

3. **Semver census — CARRIED, not re-run (product-path delta 0).** Pass 32's census at `9aa962c`
   remains valid for this tip by tree identity: **683 non-merge commits** from `v0.3.0`'s peel
   (`a0e17ab`); `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5,
   `other_conventional` 383, `non_conventional` 17, `sum_check=683`; breaking subjects 0, breaking
   footers 0 ⇒ `bump_rule=minor`. **Proposal carried: v0.4.0 (MINOR).** No breaking marker ⇒ no
   major-bump confirmation is requested. Absence of breaking markers is not proof of API
   compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; failed verdict set at the tree-identical product anchor
   (re-measured).** Positive control: `refs/gitreins/history` holds **355** `verdict.json` paths
   (re-counted this pass, unchanged from passes 36/37/38/39).

   - Exact-candidate leg: `git grep -q '01947015d25ff655ae0945d1d8efc71df8bc73d6'
     refs/gitreins/history -- '*/verdict.json'` → **rc 1**. A completed search of a proven
     non-empty store, so absence at this candidate SHA is measured.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'
     refs/gitreins/history -- '*/verdict.json'` → **5** history dirs (`2337c3e2`, `28cc7853`,
     `39692bf7`, `97437be2`, `ade0b42e`). Pass 39 read all five as `passed=false`
     (`judged`, `degraded`, `tier1-only`, `judged`, `judged`); unchanged store, unchanged reading.
     Since `d53b4a0` and this candidate are product-path identical (delta 0 both directions),
     these are **BOUND-VIA-TREE**, task-scoped verdicts — not release-gate evidence — and every
     one failed. Gate state: **OPEN, measured negative at the anchor**, not merely unsearched.

5. **Dogfood — STALE, unbound (carried by tree identity; not re-measured).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`. Its two tree fields disagree by
   design: `00-identity.txt` records repo HEAD `790f663`, `install-coverage.txt` records the
   graded tree `263cdeb`. Pass 36 measured both anchors against the battery's own product path set
   (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md
   skills/`): each shows the **same 6 paths** to the product tree ⇒ candidate coverage
   **UNVERIFIED**. This pass's product tree is byte-identical to pass 36's, so that binding holds
   unchanged. No dogfood was re-run (QA-lane artifact). **QA-AUGER-26** (P2, pending since
   2026-12-09T23:43:57Z) continues to record that the auger-qa battery cannot launch from an
   api_server session (lifecycle-guard scan budget on the 471 KB battery script, all 16 cells
   UNVERIFIED) — that coverage gap is tracked on its own row, not by this lane.

6. **Repository release driver, read-only preflight — CARRIED PASS (not re-run; nothing to
   re-measure).** Pass 39 measured it at `e80770e` in an isolated linked worktree on scratch
   branch `releng/readiness-p39`, repo venv on `PATH`, exit **0**:
   `tree: clean at e80770e`, `tag: v0.4.0 is free`, `auger.py: AUGER_VERSION 0.3 -> 0.4.0`,
   `CHANGELOG.md: '## Unreleased' (44 bullet(s)) -> '## v0.4.0'`, `DRY RUN — no file was changed`.
   `scripts/release.sh` lies inside the 0-path product delta, so a second invocation at this tip
   would execute the identical file against an identical tree and owes nothing. **Standing
   reporting defect (carried, not re-fixed):** the "44 bullet(s)" figure is a non-blank **line**
   count (step 3's own Python counts `if line.strip()`); the section carries **8** bullets in 44
   wrapped lines. Cosmetic, and a product edit — deferred in a verify-only pass. Step 5's full
   local gate was not executed; hosted CI fails the same arm, so the local outcome is unverified
   and the package build remains unverified.

7. **Pull request 3 (re-measured).** `state=OPEN`, `mergeable=MERGEABLE`,
   `mergeStateStatus=CLEAN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2`, `createdAt` 2026-12-09T07:15:26Z, `mergedAt=null`
   ⇒ **open ~18.4 h**. Its branch gate was green on the `pull_request` evidence run `48250467987`;
   that is branch evidence, **not** green candidate CI. PR #2 (`chd-fulltext-dogfood-feedback`,
   AUG-204, created 2026-11-27) is also still open and is not a release blocker.

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns 0 lines (0 repository secrets); the workflow supplies `DUCKBRAIN_URL`/`AUGER_CI=1` but
   **no token**, which is exactly the `SystemExit: no DuckBrain token` arm. Repository scope is
   measured; **organization and environment secret scopes were not inspected ⇒ absence there is
   UNVERIFIED.** Restatement of QA-AUGER-23's cause, not a new finding.

9. **Board records.** `boardctl -C /home/kara/.hermes/stand-in/releng-lane/auger validate` →
   `RESULT: OK (214 warning(s))`; warnings are legacy shapes (id-less legacy event lines, benign
   legacy duplicate event id `1` at events.jsonl lines 1 and 428). Nonterminal census
   (`jq -r '.status' | sort | uniq -c` over `tasks.jsonl`): **29 pending, 2 blocked, 1 review**,
   314 complete, 4 done — unchanged from passes 38/39. Max numeric event id at read time: **911**.

10. **Deployed-binary staleness — NONE DEPLOYED (re-measured).**
    `env -i PATH=/usr/local/bin:/usr/bin:/bin /bin/sh -c 'command -v auger'` → exit 127;
    `/usr/local/bin/auger` absent. The only `auger` on this host is the repository's own venv
    entry point `/home/kara/auger/.venv/bin/auger`, which resolves only when the repo venv is on
    `PATH` — that is a build tree, not a deployment. Broader deployment elsewhere is unknown, not
    proven absent.

## Blocker order (as the driver's own preflight orders it)

1. **step 5** — hosted CI is red at the tip (run `48448182188`, tally 57); PR #3 is the proposed
   remedy, and the local full gate plus the package build remain unverified;
2. **step 1** — a clean tree with `HEAD` at the published tip for a real cut (true at measurement;
   this pass commits its own carriers, so the next fire sees a clean tree).

Conditional cut authorization is already satisfied by this lane's standing instruction ("authorized
when its gates pass"); it is not an unmet blocker and is deliberately not listed as one. Naming it
first would bury the one item a worker can close.

Carrier-landing risk remains open on **RELEASE-023** (P2, pending): the repository pre-commit hook
runs the full tier-1 gate for bookkeeping-only commits, and full-mode invocations have hung past
300 s. Pass 39 completed its board carrier only after a measured 400 s hang and a hand-run scoped
tier-1 (DEGRADED PASS) with a disclosed bypass. That row owns the mechanism; this lane does not
duplicate it.

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): the newest records are
  `…/2026-12-10/auger-releng-2026-12-10-01-09-12` (pass 39) and its `-delivery` key; **no** key
  carries `01-32-27`, and no commit or board row names this tick ⇒ **first fire of this tick**;
  ordinal **pass 40**.
- Pass 39 minted both its record and its delivery key; no lineage gap found this pass.
- Nothing in this pass re-litigates pass 39's carriers (`f5a3ae3`, `0194701`) or the event ids
  they consumed (909/910/911).

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not re-run the semver census (product-path delta 0 — a second census would owe nothing), the
  release driver's preflight (unchanged file, unchanged tree), the full local gate (it is exactly
  the red arm; the hosted exact-SHA run is the receipt), or the dogfood battery (a QA-lane
  artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit; verify-only
  pass).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23 at
  the same file with PR #3 already written, the merge is outside the satellite boundary, and
  RELEASE-023 owns the guard-hang mechanism. Dispatching there would duplicate a pending row.

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — planned: RELEASE-019 title + note refreshed for pass 40 **and its stale
   `detail.metadata` rewritten to pass-40 values**; one audit event appended to AUG-225 recording
   tally 55 → 57 with the red of record; RELEASE-019's `ci_result` token re-asserted RED.
3. **Ledger record** — planned: namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-01-32-27`, domain `event`, plus its
   `-delivery` key after delivery.
4. **Delivery** — planned: `telegram:-1003310984808:118900` from the lane's `projects.deliver`.
