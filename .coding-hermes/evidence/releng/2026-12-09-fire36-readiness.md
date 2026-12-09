# auger releng readiness — pass 36 (tick auger-releng-2026-12-09-22-37-39)

Measured by tick `auger-releng-2026-12-09-22-37-39` (releng satellite, verify-only).
Measurement window: `2026-12-09T22:38:10Z` → `2026-12-09T22:45:00Z` (`date -u`).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree passes
22/24/26/27/29/32/33/34/35 certified (product-path delta **0 paths**). The exact-SHA hosted gate
is **RED** on the **47th** consecutive failure of the same arm across product-identical trees
(two new failing push runs since pass 35, both verified from their own job logs). The single
landed remedy remains PR #3, open and mergeable.

This fire is a fresh tick over an unchanged product tree ~51 min after pass 35. It mints no new
semver census (tree identity), carries every SHA-bound measurement by tree identity, and
re-measures the moving quantities: exact-tip CI, the chronic-arm tally, the release surface, the
pull-request state, the release driver's read-only preflight, the GitReins store, and dogfood
binding.

The only measurement that moved class since pass 35 is the tally (45 → 47). Nothing else changed:
no new product commit, no new tag, no new release object, no change in the GitReins store, no new
dogfood battery.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`git ls-remote --symref` → `refs/heads/main`) |
| Candidate / tip | `ddd93bcce550ae94c34334236a4e1227be5d7df6` == `origin/main` (both `rev-parse`d; working tree clean, `git status --porcelain` empty) |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33), `829b4d0` (34), `4dee8a0` (35) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 ddd93bc -- . ':(exclude).coding-hermes' ':(exclude)releng' ':(exclude)reports'` printed nothing |
| Product-path delta pass35→tip | **0 paths** — same filtered diff `4dee8a0..ddd93bc` empty; the three changed paths are `.coding-hermes/board/events.jsonl`, `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/evidence/releng/2026-12-09-fire35-readiness.md` |
| Tip advance since pass 35 | `4dee8a0` → `ddd93bc`, two commits, bookkeeping only: `28e5a4f` (pass-35 evidence artifact) and `ddd93bc` (pass-35 board carrier) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `refs/tags/v0.4.0` absent. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, Latest) and `auger v0.2.0` (2026-09-30T21:47:14Z). No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `CHANGELOG.md` carries one `## Unreleased` heading (line 19) with **8** top-level bullets in 44 wrapped lines |
| Release tooling | `scripts/release.sh` (nine ordered steps, read-only `--dry-run`) + `docs/RELEASE.md`, both tracked at the tip; no Makefile, no GoReleaser, no Dockerfile publish path |
| Contention | `contention-census.sh /home/kara/auger` → only this pass's own probe shells hold `cwd` in the checkout; `runner matches naming the checkout: (none)`. Newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ quiet for this measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `ddd93bcce550ae94c34334236a4e1227be5d7df6` returns exactly one check-run: id `148711196812`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `conclusion=failure`,
   `status=completed`, started `22:14:26Z`, completed `22:16:29Z`; workflow run **`48417986391`**
   (event `push`, created `2026-12-09T22:14:22Z`). Failing step, from the jobs API: `run the gate
   (tests/gate.sh)` — the only failing step of the only job. Counters and identities read from the
   JOB log (`gh api .../actions/jobs/148711196812/logs`):

   ```
   2 failed, 779 passed, 231 skipped in 106.04s (0:01:46)
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: ...
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...
   ```

   Byte-identical counter shape and identical test identities to the prior 45 ⇒ **same arm, no new
   product finding**. Wall-clock moved (115.43s → 106.04s); counters and identities did not.

2. **FLAKY-ARM TALLY: 45 → 47.** Basis, stated honestly: the 45 is **carried** from pass 35 (which
   carried 42 from 34, 40 from 33, 37 from 32, 36 from 29). This pass independently re-measured
   **two** further failing push runs, both on product-identical trees (each touches only
   `.coding-hermes/`), same step, same two tests, same counters:

   | run | head | created | job | step | counters |
   |---|---|---|---|---|---|
   | `48414155485` | `28e5a4f` | 2026-12-09T21:53:24Z | `148697515215` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 108.43s` |
   | `48417986391` | `ddd93bc` | 2026-12-09T22:14:22Z | `148711196812` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 106.04s` |

   Counter and test-identity evidence was read from both job logs, not inferred from one. Red of
   record for this tip: **`48417986391`**. The 25-run list window (`gh run list --limit 25`) is
   **25 failure / 0 success** — every entry is a `push` event on the single `ci` workflow. Within
   the 20-run window it is **20 failure / 0 success**. Escalation-grade posture unchanged: 47
   consecutive one-arm failures across product-identical trees with one unchanged, unmerged remedy
   (PR #3).

3. **Semver census — CARRIED, not re-run (product-path delta 0).** Pass 32's census at `9aa962c`
   remains valid for this tip by tree identity: **683 non-merge commits** from `v0.3.0`'s peel
   (`a0e17ab`), `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5,
   `other_conventional` 383, `non_conventional` 17, `sum_check=683`; breaking subjects 0, breaking
   footers 0 ⇒ `bump_rule=minor`. **Proposal carried: v0.4.0 (MINOR).** No breaking marker ⇒ no
   major-bump confirmation is requested. Absence of breaking markers is not proof of API
   compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; failed verdict set at the tree-identical product anchor
   (carried, re-counted).** Positive control: `refs/gitreins/history` holds **355** `verdict.json`
   paths (re-counted this pass, unchanged from pass 35).

   - Exact-candidate leg: `git grep -q 'ddd93bcce550ae94c34334236a4e1227be5d7df6'
     refs/gitreins/history -- '*/verdict.json'` → **rc 1**; the same grep for prior candidate
     `4dee8a08eddff251784194ead454b289e83bc3cb` → **rc 1**. A completed search of a proven
     non-empty store, so absence at both candidate SHAs is measured.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'
     refs/gitreins/history -- '*/verdict.json'` → **5** history dirs, all `passed=false`
     (AUG-223 judged / degraded / judged; AUG-219 judged / tier1-only — the per-run table is pass
     35's reading 4 and is unchanged because the store is byte-identical). Since `d53b4a0` and this
     candidate are product-path identical (delta 0 both directions), these are
     **BOUND-VIA-TREE**, task-scoped verdicts — not release-gate evidence — and every one failed.
     Gate state: **OPEN, measured negative at the anchor**, not merely unsearched.

5. **Dogfood — STALE, unbound (re-measured against this tip).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`. Its two tree fields disagree by
   design: `00-identity.txt` records repo HEAD `790f663`, `install-coverage.txt` records the graded
   tree `263cdeb`. On the battery's own product path set (`auger.py tests/ scripts/ pyproject.toml
   corpora/ specs/ docs/openapi.yaml docs/VERBS.md`), **both** anchors show the **same 6 paths** to
   this tip: `auger.py`, `scripts/bind_row_evidence.py`, `tests/gate.sh`, `tests/test_auger.py`,
   `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py` ⇒ candidate coverage
   **UNVERIFIED**. No dogfood was re-run (QA-lane artifact).

6. **Repository release driver, read-only preflight — PASS at this exact tip (fresh receipt).** Run
   in an isolated linked worktree `/home/kara/.hermes/cache/scratch/auger-releng-p36` on scratch
   branch `releng/readiness-p36` at `ddd93bc`, repo venv first on `PATH` (`.venv/bin`). Exit **0**.
   Verbatim preflight lines:

   ```
   tree: clean at ddd93bc on 'releng/readiness-p36'
   tag: v0.4.0 is free
   auger.py: AUGER_VERSION 0.3 -> 0.4.0
   CHANGELOG.md: '## Unreleased' (44 bullet(s)) -> '## v0.4.0' + fresh '## Unreleased'
   DRY RUN — no file was changed, no gate ran, no artifact was built, nothing was committed.
   ```

   The driver prints its expected not-on-main warning for a branch probe. **Standing reporting
   defect (carried, not re-fixed):** the "(44 bullet(s))" figure is a non-blank **line** count
   (step 3's own Python counts `if line.strip()`); the section carries **8** bullets in 44 wrapped
   lines. Cosmetic, and a product edit — deferred in a verify-only pass. Worktree and scratch
   branch removed after the probe. Step 5's full local gate was not executed; hosted CI failed the
   same arm, so the local outcome is unverified.

7. **Pull request 3 (re-measured).** Read returned `state=OPEN`, `mergeStateStatus=CLEAN`,
   `mergeable=MERGEABLE`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2`, `mergedAt=null`, `updatedAt=2026-12-09T07:15:26Z`
   ⇒ **open ~15.4 h**. Its branch gate is green (`pull_request` event) — branch evidence, **not**
   green candidate CI.

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns empty (0 repository secrets); the workflow supplies `DUCKBRAIN_URL=http://127.0.0.1:3000`
   and `AUGER_CI=1` but **no token**, which is exactly the `SystemExit: no DuckBrain token` arm.
   Repository scope is measured; **organization and environment secret scopes were not inspected ⇒
   absence there is UNVERIFIED.** Restatement of QA-AUGER-23's cause, not a new finding.

9. **Board records.** `boardctl -C /home/kara/.hermes/stand-in/releng-lane/auger validate` →
   `RESULT: OK (214 warning(s))`; warnings are legacy shapes (missing event ids on old lines,
   benign legacy duplicate event id `1` at events.jsonl lines 1 and 428). Nonterminal census
   (`jq -r '.status' | sort | uniq -c` over `tasks.jsonl`): **28 pending, 2 blocked, 1 review**, 314
   complete, 4 done — unchanged from passes 33/34/35. Max numeric event id at read time: **899**.

10. **Deployed-binary staleness — NONE DEPLOYED (re-measured with a clean environment).**
    `env -i PATH=/usr/local/bin:/usr/bin:/bin /bin/sh -c 'command -v auger'` →
    **NONE_ON_SYSTEM_PATH**; `/usr/local/bin/auger` and `~/.local/bin/auger` both absent. The only
    `auger` on this host is the repository's own venv entry point
    `/home/kara/auger/.venv/bin/auger`, which resolves only when the repo venv is on `PATH` — that
    is a build tree, not a deployment. Broader deployment elsewhere is unknown, not proven absent.

## Blocker order (as the driver's own preflight orders it)

1. **step 5** — hosted CI is red at the tip (run `48417986391`, tally 47); PR #3 is a proposed
   remedy, and the local full gate remains unverified;
2. **step 1** — a clean tree with `HEAD` at the published tip for a real cut (true at measurement;
   this pass commits its own carriers, so the next fire sees a clean tree);
3. **authorization** — an explicit v0.4.0 cut instruction. Not the first blocker: naming it first
   would bury the one item a worker can close.

## Lineage and ordinal

- Ledger family `/project/auger/releases/2026-12-09/` enumerated from the `auger` namespace
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`). The newest entries are
  `auger-releng-2026-12-09-21-46-18` (pass 35, `attributes.pass: 35`) and its `-delivery` key; **no**
  key carries `22-37-39` and no commit names this tick ⇒ **first fire of this tick**; ordinal
  **pass 36**.
- Pass 35 closed its chain completely: evidence `28e5a4f`, board carrier `ddd93bc`, ledger record
  `…/auger-releng-2026-12-09-21-46-18` (pass 35) plus a delivery key. Its pass-35 artifact's
  "planned" ledger line is therefore discharged by the key's presence — no correction needed.
- Pass-34's correction commit `4b78f40` stands as legitimate; nothing in this pass re-litigates it.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not re-run the semver census (product-path delta 0 — a second census would owe nothing) or the
  full local gate (it is exactly the red arm; the hosted exact-SHA run is the receipt).
- Did not re-run the dogfood battery (a QA-lane artifact).
- Did not invoke the release driver in a mutating mode; only its read-only `--dry-run`.
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit; verify-only
  pass). Recorded here so a cut record can state the accurate count.

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — planned: RELEASE-019 title + note refreshed for pass 36; one audit event
   appended to AUG-225 recording tally 45 → 47 with the red of record.
3. **Ledger record** — planned: namespace `auger`, key
   `/project/auger/releases/2026-12-09/auger-releng-2026-12-09-22-37-39`, domain `event`.
4. **Delivery** — planned: `telegram:-1003310984808:118900` from the lane's `projects.deliver`.
