# auger releng readiness — pass 35 (tick auger-releng-2026-12-09-21-46-18)

Measured by tick `auger-releng-2026-12-09-21-46-18` (releng satellite, verify-only).
Measurement window: `2026-12-09T21:48:03Z` → `2026-12-09T21:52:02Z` (`date -u`, captured live at both ends).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree passes 22/24/26/27/29/32/33/34
certified (product-path delta **0 paths**). The exact-SHA hosted gate is **RED** on the **45th**
consecutive failure of the same arm across product-identical trees (3 new failing push runs since
pass 34 — its own two carriers plus its corrected evidence). The single landed remedy remains PR #3,
open and mergeable.

This fire is a fresh tick (not a re-fire) over an unchanged product tree 28 minutes after pass 34.
It mints no new semver census (tree identity), carries every SHA-bound measurement by tree identity,
and re-measures the moving quantities: exact-tip CI, the chronic-arm tally, the release surface, the
pull-request state, the release driver's read-only preflight, and the GitReins store.

One durable reading changed class this pass: the candidate-bound GitReins gate is not merely
*absent*. Full-SHA greps still find **no verdict at the candidate** (`829b4d0`, `4dee8a0` — both
exit 1), but the **product anchor** `d53b4a0` — the tree every certified candidate is byte-identical
to — carries **five** verdicts, and **all five are `passed=false`** (reading 4). That is a failed
task-scoped verdict set on the shipped tree, not an empty store, and it is the first time this lane
has measured it.

No tag, no release object, no version bump, no product edit, no artifact build was made by this pass.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`git ls-remote --symref` → `refs/heads/main`) |
| Candidate / tip | `4dee8a08eddff251784194ead454b289e83bc3cb` == `origin/main` (both `rev-parse`d after `git fetch --no-tags origin main`); working tree clean (`git status --porcelain -b` → `## main...origin/main`) |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33), `829b4d0` (34) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 4dee8a0 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing (exit 0) |
| Product-path delta pass34→tip | **0 paths** — same filtered diff `829b4d0..4dee8a0` empty |
| Tip advance since pass 34 | `829b4d0` → `4dee8a0`, three commits, bookkeeping only: `f6c0a1f` (pass-34 evidence), `4b78f40` (pass-34 evidence correction), `4dee8a0` (pass-34 board carrier) — each touches only `.coding-hermes/` |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `refs/tags/v0.4.0` absent. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z), `v0.2.0` (2026-09-30T21:47:14Z); both non-draft, non-prerelease. No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `CHANGELOG.md` carries exactly one `## Unreleased` heading (line 19) with **8** top-level bullets; the file carries 25 bullets in total |
| Release tooling | `scripts/release.sh` (executable, 20,600 B, nine ordered steps, read-only `--dry-run`) + `docs/RELEASE.md`, both tracked at the tip; no Makefile, no GoReleaser, no Dockerfile publish path |
| Contention | `contention-census.sh /home/kara/auger` → only this pass's own shells hold `cwd` in the checkout (the probe's parent chain); no runner (guard, test binary, build) names it. Newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ quiet for this measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `4dee8a08eddff251784194ead454b289e83bc3cb` returns exactly one check-run: id `148683585059`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `conclusion=failure`,
   `status=completed`, started `21:32:23Z`, completed `21:34:34Z`; workflow run **`48410260917`**
   (event `push`, created `2026-12-09T21:32:20Z`). Failing step, from the jobs API: `run the gate
   (tests/gate.sh)` — the only failing step of the only job. Counters and identities read from the
   JOB log (`gh api .../actions/jobs/148683585059/logs`, 121,823 bytes):

   ```
   2 failed, 779 passed, 231 skipped in 115.43s (0:01:55)
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: ...
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...
   ```

   Byte-identical counter shape and identical test identities to the prior 42 ⇒ **same arm, no new
   product finding**. Wall-clock moved (112.78s → 115.43s); counters and identities did not.

2. **FLAKY-ARM TALLY: 42 → 45.** Basis, stated honestly: the 42 is **carried** from pass 34 (which
   carried 40 from 33, itself 37 from 32, 36 from 29). This pass independently re-measured **three**
   further failing push runs, every one on a product-identical tree (each touches only
   `.coding-hermes/`), same step, same two tests, same counters:

   | run | head | created | job | step | counters |
   |---|---|---|---|---|---|
   | `48408941630` | `f6c0a1f` | 2026-12-09T21:25:26Z | `148678880127` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 134.32s` |
   | `48409385813` | `4b78f40` | 2026-12-09T21:27:43Z | `148680447982` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 103.44s` |
   | `48410260917` | `4dee8a0` | 2026-12-09T21:32:20Z | `148683585059` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 115.43s` |

   Counter and test-identity evidence was read from all three job logs, not inferred from one. Red of
   record for this tip: **`48410260917`**. The 25-run list window (`gh run list --limit 25`) is
   **25 failure / 0 success** — every entry is a `push` event on the single `ci` workflow. Within the
   20-run window the prior passes used, it is **20 failure / 0 success**. Escalation-grade posture
   unchanged: 45 consecutive one-arm failures across product-identical trees with one unchanged,
   unmerged remedy (PR #3).

3. **Semver census — CARRIED, not re-run (product-path delta 0).** Pass 32's census at `9aa962c`
   remains valid for this tip by tree identity: **683 non-merge commits** from `v0.3.0`'s peel
   (`a0e17ab`), `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5,
   `other_conventional` 383, `non_conventional` 17, `sum_check=683`; breaking subjects 0, breaking
   footers 0 ⇒ `bump_rule=minor`. **Proposal carried: v0.4.0 (MINOR).** No breaking marker ⇒ no
   major-bump confirmation is requested. Absence of breaking markers is not proof of API
   compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict, and a FAILED verdict set at the product anchor (new class this
   pass).** Positive control: `refs/gitreins/history` holds **355** `verdict.json` paths.

   - Exact-candidate leg: `git grep -q '4dee8a08eddff251784194ead454b289e83bc3cb' refs/gitreins/history
     -- '*/verdict.json'` → **rc 1**; the same grep for prior candidate `829b4d0…` → **rc 1**. A
     completed search of a proven non-empty store, so absence at both candidate SHAs is measured.
   - Product-anchor leg: the same grep for `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` → **rc 0**,
     five history dirs. Their own `commit` fields, read out of the ref:

     | history run | task | commit (verdict's own field) | passed | pass_class |
     |---|---|---|---|---|
     | `2026-12-07/2337c3e2` | AUG-223 | `d53b4a0…` | **false** | judged |
     | `2026-12-07/28cc7853` | AUG-223 | `d53b4a0…` | **false** | degraded |
     | `2026-12-07/39692bf7` | AUG-219 | `d53b4a0…` | **false** | tier1-only |
     | `2026-12-07/97437be2` | AUG-219 | `d53b4a0…` | **false** | judged |
     | `2026-12-07/ade0b42e` | AUG-223 | `d53b4a0…` | **false** | judged |

     Since `d53b4a0` and this candidate are product-path identical (delta 0 both directions), these
     are **tree-identical, task-scoped** verdicts — `BOUND-VIA-TREE`, not release-gate evidence — and
     every one of them **failed**. Gate state: **OPEN, now with a measured negative reading**, not
     merely unsearched. The lane should stop describing this gate as "absent" and describe it as
     "absent at the candidate; failed at the tree-identical anchor".

5. **Dogfood — STALE, unbound (re-measured).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`. Precision on its two tree fields,
   because they disagree by design: `00-identity.txt` records the repo HEAD at evidence time as
   `790f663`, while `install-coverage.txt` records "graded tree at launch: `263cdeb`" (the
   clean-machine QA battery `~/.hermes/qa/evidence/auger/qa-20261202T102216Z`). `790f663` is the
   board commit that follows `263cdeb`. On the battery's own product path set (`auger.py tests/
   scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`), **both** anchors show
   the **same 6 paths** to this tip: `auger.py`, `scripts/bind_row_evidence.py`, `tests/gate.sh`,
   `tests/test_auger.py`, `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`
   ⇒ candidate coverage **UNVERIFIED** (identical to pass 34's reading). No dogfood was re-run
   (QA-lane artifact).

6. **Repository release driver, read-only preflight — PASS at this exact tip (fresh receipt).** Run in
   an isolated linked worktree `/home/kara/.hermes/cache/scratch/auger-releng-p35` on scratch branch
   `releng/readiness-p35` at `4dee8a0`, repo venv first on `PATH` (`.venv/bin`). Exit **0**. Verbatim
   preflight lines:

   ```
   tree: clean at 4dee8a0 on 'releng/readiness-p35'
   tag: v0.4.0 is free
   auger.py: AUGER_VERSION 0.3 -> 0.4.0
   CHANGELOG.md: '## Unreleased' (44 bullet(s)) -> '## v0.4.0' + fresh '## Unreleased'
   DRY RUN — no file was changed, no gate ran, no artifact was built, nothing was committed.
   ```

   The driver prints a warning that the branch is not `main` (expected for a detached probe). **One
   reporting defect found this pass:** the "(44 bullet(s))" figure is not a bullet count — step 3's
   own Python counts non-blank **lines** under `## Unreleased` (`if line.strip()`), and the section
   carries **8** bullets in 44 wrapped lines. Cosmetic (the promoted text is the same either way), but
   every record from pass 34 onward that quotes "44 changelog bullets" is quoting a line count; this
   pass reports 8 bullets / 44 non-blank lines. Worktree removed after the probe. The full local gate
   at step 5 was not executed; hosted CI failed the same test arm, so the local outcome is unverified.

7. **Pull request 3 (re-measured).** First read returned `mergeStateStatus=UNKNOWN,
   mergeable=UNKNOWN` (GitHub's mergeability cache recomputing — the same transient passes 33/34
   recorded); the immediate re-read returned `state=OPEN`, `mergeStateStatus=CLEAN`,
   `mergeable=MERGEABLE`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2`, `mergedAt=null`, `updatedAt=2026-12-09T07:15:26Z`
   ⇒ **open ~14.6 h**. Its branch gate is green (`pull_request` event) — branch evidence, **not**
   green candidate CI.

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger` returns
   **empty** (0 repository secrets); the workflow supplies `DUCKBRAIN_URL=http://127.0.0.1:3000` and
   `AUGER_CI=1` but **no token**, which is exactly the `SystemExit: no DuckBrain token` arm.
   Repository scope is measured; **organization and environment secret scopes were not inspected ⇒
   absence there is UNVERIFIED.** Restatement of QA-AUGER-23's cause, not a new finding.

9. **Board records.** `boardctl -C /home/kara/.hermes/stand-in/releng-lane/auger validate` →
   `RESULT: OK (214 warning(s))`; warnings are legacy shapes (missing event ids on old lines, benign
   legacy duplicate event id `1` at events.jsonl lines 1 and 428). Nonterminal census
   (`jq -r '.status' | sort | uniq -c` over `tasks.jsonl`): **28 pending, 2 blocked, 1 review**, 314
   complete, 4 done — unchanged from passes 33 and 34. Max numeric event id at read time: **897**.

10. **Deployed-binary staleness — NONE DEPLOYED (re-measured with a clean environment).**
    `env -i PATH=/usr/local/bin:/usr/bin:/bin command -v auger` → **NONE_ON_SYSTEM_PATH**. No
    `/usr/local/bin/auger`, no `~/.local/bin/auger`. The only `auger` on this host is the repository's
    own venv entry point `/home/kara/auger/.venv/bin/auger`, which resolves only when the repo venv is
    on `PATH` — that is a build tree, not a deployment. Broader deployment elsewhere is unknown, not
    proven absent.

## Blocker order (as the driver's own preflight orders it)

1. **step 5** — hosted CI is red at the tip (run `48410260917`, tally 45); PR #3 is a proposed remedy,
   and the local full gate remains unverified;
2. **step 1** — a clean tree with `HEAD` at the published tip for a real cut (true at measurement; this
   pass commits its own carriers, so the next fire sees a clean tree);
3. **authorization** — an explicit v0.4.0 cut instruction. Not the first blocker: naming it first would
   bury the one item a worker can close.

## Lineage and ordinal

- Ledger family `/project/auger/releases/2026-12-09/` enumerated from the `auger` namespace
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`). The newest key is
  `auger-releng-2026-12-09-21-18-22` (pass 34, attributes `pass: 34`); **no** key carries `21-46-18`
  and no commit names this tick ⇒ **first fire of this tick**; ordinal **pass 35**.
- Pass 34 closed its chain completely this time: evidence `f6c0a1f`, correction `4b78f40`, board
  carrier `4dee8a0`, ledger record `…/auger-releng-2026-12-09-21-18-22` at `21:33:38.857Z`. Its one
  **open measurement** — "carrier run `48410260917` still in progress at record time" — is
  **DISCHARGED this pass**: that run is terminal `failure`, same step, same two tests, same counters,
  and is counted as the third new failure in the 42 → 45 tally.
- The pass-34 correction commit `4b78f40` stands as legitimate: it retracted claims about a bypassed
  normal hook and about gate work that had not run. Nothing in this pass re-litigates it.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not re-run the semver census (product-path delta 0 — a second census would owe nothing) or the
  full local gate (it is exactly the red arm; the hosted exact-SHA run is the receipt, and the local
  arm is additionally red for the token-scope cause recorded on RELEASE-023).
- Did not re-run the dogfood battery (a QA-lane artifact).
- Did not invoke the release driver in a mutating mode; only its read-only `--dry-run`.
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit; verify-only
  pass). Recorded here so a cut record can state the accurate count.

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier — planned, not yet verified.** RELEASE-019 title + note refreshed for pass 35; one
   audit event appended to AUG-225 recording tally 42 → 45 with the red of record.
3. **Ledger record — planned, not yet verified.** Namespace `auger`, key
   `/project/auger/releases/2026-12-09/auger-releng-2026-12-09-21-46-18`, domain `event`.
4. **Delivery — planned.** `telegram:-1003310984808:118900` from the lane's `projects.deliver`.
