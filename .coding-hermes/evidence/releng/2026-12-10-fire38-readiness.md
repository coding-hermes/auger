# auger releng readiness — pass 38 (tick auger-releng-2026-12-10-00-27-44)

Measured by tick `auger-releng-2026-12-10-00-27-44` (releng satellite, verify-only).
Measurement window: `2026-12-10T00:28:27Z` → `2026-12-10T00:33:00Z` (`date -u`).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree passes
22/24/26/27/29/32/33/34/35/36/37 certified (product-path delta **0 paths** from both the last
product anchor `d53b4a0` and the predecessor tip `7085b00`). The exact-SHA hosted gate is **RED**
on the **52nd** consecutive failure of the same arm across product-identical trees — three new
failing push runs since pass 37, each read from its own job log. The single landed remedy remains
PR #3, still open and unmerged.

This is a fresh tick over an unchanged product tree ~53 min after pass 37. It mints no new semver
census (tree identity carries it), carries every SHA-bound measurement by tree identity, and
re-measures the moving quantities: exact-tip CI, the chronic-arm tally, the release surface, the
pull-request state, the release driver's read-only preflight, the GitReins store, board state, and
deployed-binary staleness.

Only two measured classes moved since pass 37: the tally (49 → 52) and the board's nonterminal
census (28 → 29 pending, from the QA lane's new QA-AUGER-26). No new product commit, no new tag,
no new release object, no GitReins store change, no new dogfood battery.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` |
| Candidate / tip | `dced7ebda2fb4ecde56008f2d5a3a2c84402f752` == `origin/main` (both `rev-parse`d after `git fetch`; `git status --porcelain` empty) |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33), `829b4d0` (34), `4dee8a0` (35), `ddd93bc` (36), `7085b00` (37) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`); `git merge-base --is-ancestor` → true |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 dced7eb -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing |
| Product-path delta pass37→tip | **0 paths** — same filtered diff `7085b00..dced7eb` empty; the three changed paths are `.coding-hermes/board/events.jsonl`, `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/evidence/releng/2026-12-09-fire37-readiness.md` |
| Tip advance since pass 37 | `7085b00` → `dced7eb`, three commits, bookkeeping only: `c585cb0` (pass-37 evidence), `d6fc8c2` (QA lane's QA-AUGER-26 board row), `dced7eb` (pass-37 board carrier) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `refs/tags/v0.4.0` absent. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z) and `auger v0.2.0` (2026-09-30T21:47:14Z); both non-draft, non-prerelease. No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md` carries `## v0.3`, one `## Unreleased` with **8** top-level bullets |
| Release tooling | `scripts/release.sh` (nine ordered steps, read-only `--dry-run`) + `docs/RELEASE.md`, both tracked at the tip; no Makefile, no GoReleaser, no Dockerfile, no publish registry path |
| Contention | `contention-census.sh /home/kara/auger` → checkout `cwd` holders are the long-running auger server (PID 3179277, the probe target) and this pass's own shells; `runner matches naming the checkout: (none)`. Newest wave manifest `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ quiet for this measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `dced7ebda2fb4ecde56008f2d5a3a2c84402f752` returns exactly one check-run: id `148778973483`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `conclusion=failure`,
   `status=completed`, started `00:09:46Z`, completed `00:12:23Z`; workflow run **`48437181569`**
   (`push`, created `2026-12-10T00:09:42Z`). Failing step, read from the jobs API: `run the gate
   (tests/gate.sh)` — the only failing step of the only job. Counters and identities from the JOB
   log:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: ...
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...
   2 failed, 779 passed, 231 skipped in 136.26s (0:02:16)
   ```

   Byte-identical counter shape and identical test identities to the prior 49 ⇒ **same arm, no new
   product finding**. Wall clock moved; counters and identities did not.

2. **FLAKY-ARM TALLY: 49 → 52.** Basis, stated honestly: the 49 is **carried** from pass 37
   (which carried 47 from 36, 45 from 35, 42 from 34, 40 from 33, 37 from 32, 36 from 29). This
   pass independently re-measured **three** further failing push runs, all on product-identical
   trees (each touches only `.coding-hermes/`), same step, same two tests, same counters:

   | run | head | created | job | step | counters |
   |---|---|---|---|---|---|
   | `48432926814` | `c585cb0` | 2026-12-09T23:41:59Z | `148764059560` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 105.42s` |
   | `48433410779` | `d6fc8c2` | 2026-12-09T23:45:07Z | `148765751311` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 125.69s` |
   | `48437181569` | `dced7eb` | 2026-12-10T00:09:42Z | `148778973483` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 136.26s` |

   Counter and test-identity evidence was read from each job log, not inferred from one. Red of
   record for this tip: **`48437181569`**. The 14-run list window is **14 failure / 0 success** —
   every entry is a `push` event on the single `ci` workflow. Escalation-grade posture unchanged:
   52 consecutive one-arm failures across product-identical trees with one unchanged, unmerged
   remedy (PR #3).

3. **Semver census — CARRIED, not re-run (product-path delta 0).** Pass 32's census at `9aa962c`
   remains valid for this tip by tree identity: **683 non-merge commits** from `v0.3.0`'s peel
   (`a0e17ab`); `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5,
   `other_conventional` 383, `non_conventional` 17, `sum_check=683`; breaking subjects 0, breaking
   footers 0 ⇒ `bump_rule=minor`. **Proposal carried: v0.4.0 (MINOR).** No breaking marker ⇒ no
   major-bump confirmation is requested. Absence of breaking markers is not proof of API
   compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; failed verdict set at the tree-identical product anchor
   (carried, re-counted).** Positive control: `refs/gitreins/history` holds **355** `verdict.json`
   paths (re-counted this pass, unchanged from passes 36/37).

   - Exact-candidate leg: `git grep -q 'dced7ebda2fb4ecde56008f2d5a3a2c84402f752'
     refs/gitreins/history -- '*/verdict.json'` → **rc 1**. A completed search of a proven
     non-empty store, so absence at this candidate SHA is measured.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'
     refs/gitreins/history -- '*/verdict.json'` → **5** history dirs (`2337c3e2`, `28cc7853`,
     `39692bf7`, `97437be2`, `ade0b42e`), all `passed=false`: `judged`, `degraded`, `tier1-only`,
     `judged`, `judged` (AUG-223 ×3, AUG-219 ×2). Since `d53b4a0` and this candidate are
     product-path identical (delta 0 both directions), these are **BOUND-VIA-TREE**, task-scoped
     verdicts — not release-gate evidence — and every one failed. Gate state: **OPEN, measured
     negative at the anchor**, not merely unsearched.

5. **Dogfood — STALE, unbound (carried by tree identity; not re-measured).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`. Its two tree fields disagree by
   design: `00-identity.txt` records repo HEAD `790f663`, `install-coverage.txt` records the graded
   tree `263cdeb`. Pass 36 measured both anchors against the battery's own product path set
   (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md
   skills/`): each shows the **same 6 paths** to the product tree ⇒ candidate coverage
   **UNVERIFIED**. This pass's product tree is byte-identical to pass 36's, so that binding holds
   unchanged. No dogfood was re-run (QA-lane artifact). The QA lane's new **QA-AUGER-26** (P2,
   pending since 2026-12-09T23:43:57Z) records that the auger-qa battery cannot even launch from an
   api_server session (lifecycle-guard scan budget on the 471 KB `bunker-qa.sh`, all 16 cells
   UNVERIFIED) — the QA coverage gap is now tracked on its own row, not by this lane.

6. **Repository release driver, read-only preflight — PASS at this exact tip (fresh receipt).** Run
   in an isolated linked worktree `/home/kara/.hermes/cache/scratch/auger-releng-p38` on scratch
   branch `releng/readiness-p38` at `dced7eb`, repo venv first on `PATH` (`.venv/bin`). Exit **0**.
   Verbatim preflight lines:

   ```
   tree: clean at dced7eb on 'releng/readiness-p38'
   tag: v0.4.0 is free
   auger.py: AUGER_VERSION 0.3 -> 0.4.0
   CHANGELOG.md: '## Unreleased' (44 bullet(s)) -> '## v0.4.0' + fresh '## Unreleased'
   DRY RUN — no file was changed, no gate ran, no artifact was built, nothing was committed.
   ```

   The driver prints its expected not-on-main warning for a branch probe. **Standing reporting
   defect (carried, not re-fixed):** the "(44 bullet(s))" figure is a non-blank **line** count
   (step 3's own Python counts `if line.strip()`); the section carries **8** bullets in 44 wrapped
   lines. Cosmetic, and a product edit — deferred in a verify-only pass. Worktree and scratch
   branch removed after the probe. Step 5's full local gate was not executed; hosted CI fails the
   same arm, so the local outcome is unverified and the package build remains unverified.

7. **Pull request 3 (re-measured).** `state=OPEN`, `mergeable=UNKNOWN`,
   `mergeStateStatus=UNKNOWN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2`, `mergedAt=null`, `updatedAt=2026-12-09T07:15:26Z`
   ⇒ **open ~17.2 h**. Passes 36/37 read the same `updatedAt`; GitHub simply is not returning the
   merge-state computation on this query — no evidence of a conflict. Its branch gate is green
   (`gh pr checks 3` → `gate ... pass 2m59s`, run `48250467987`) — `pull_request` event, branch
   evidence, **not** green candidate CI.

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns 0 lines (0 repository secrets); the workflow supplies `DUCKBRAIN_URL`/`AUGER_CI=1` but
   **no token**, which is exactly the `SystemExit: no DuckBrain token` arm. Repository scope is
   measured; **organization and environment secret scopes were not inspected ⇒ absence there is
   UNVERIFIED.** Restatement of QA-AUGER-23's cause, not a new finding.

9. **Board records.** `boardctl -C /home/kara/.hermes/stand-in/releng-lane/auger validate` →
   `RESULT: OK (214 warning(s))`; warnings are legacy shapes (missing event ids on old lines,
   benign legacy duplicate event id `1` at events.jsonl lines 1 and 428). Nonterminal census
   (`jq -r '.status' | sort | uniq -c` over `tasks.jsonl`): **29 pending, 2 blocked, 1 review**,
   314 complete, 4 done (28 pending at pass 37; the delta is the QA lane's QA-AUGER-26).
   Max numeric event id at read time: **905**.

10. **Deployed-binary staleness — NONE DEPLOYED (re-measured with a clean environment).**
    `env -i PATH=/usr/local/bin:/usr/bin:/bin /bin/sh -c 'command -v auger'` → exit 127;
    `/usr/local/bin/auger` and `~/.local/bin/auger` both absent. The only `auger` on this host is
    the repository's own venv entry point `/home/kara/auger/.venv/bin/auger`, which resolves only
    when the repo venv is on `PATH` — that is a build tree, not a deployment. Broader deployment
    elsewhere is unknown, not proven absent.

## Blocker order (as the driver's own preflight orders it)

1. **step 5** — hosted CI is red at the tip (run `48437181569`, tally 52); PR #3 is a proposed
   remedy, and the local full gate plus the package build remain unverified;
2. **step 1** — a clean tree with `HEAD` at the published tip for a real cut (true at measurement;
   this pass commits its own carriers, so the next fire sees a clean tree).

Conditional cut authorization is already satisfied by this lane's standing instruction ("authorized
when its gates pass"); it is not an unmet blocker and is deliberately not listed as one. Naming it
first would bury the one item a worker can close.

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): the newest records are
  `…/2026-12-09/auger-releng-2026-12-09-22-37-39` (pass 36) and
  `…/2026-12-09/auger-releng-2026-12-09-23-35-58` (pass 37); **no** key carries `00-27-44`, and no
  commit or board row names this tick ⇒ **first fire of this tick**; ordinal **pass 38**.
- Pass 37 closed its evidence (`c585cb0`) and board carrier (`dced7eb`) but **minted no delivery
  key** (`grep '23-35-58-delivery'` → 0). Recorded here as a lineage correction; this pass mints
  both its record and its delivery key.
- Pass 37's carrier was rebased onto the QA sibling `d6fc8c2` and re-derived its event ids
  (904/905); nothing in this pass re-litigates it.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not re-run the semver census (product-path delta 0 — a second census would owe nothing) or
  the full local gate (it is exactly the red arm; the hosted exact-SHA run is the receipt).
- Did not re-run the dogfood battery (a QA-lane artifact; QA-AUGER-26 now tracks its blocker).
- Did not invoke the release driver in a mutating mode; only its read-only `--dry-run`.
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit; verify-only
  pass). Recorded here so a cut record can state the accurate count.
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23 at
  the same file, and dispatching there would duplicate a pending row; the merge is outside the
  satellite boundary.

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — planned: RELEASE-019 title + note refreshed for pass 38; one audit event
   appended to AUG-225 recording tally 49 → 52 with the red of record.
3. **Ledger record** — planned: namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-00-27-44`, domain `event`,
   plus its `-delivery` key after delivery.
4. **Delivery** — planned: `telegram:-1003310984808:118900` from the lane's `projects.deliver`.
