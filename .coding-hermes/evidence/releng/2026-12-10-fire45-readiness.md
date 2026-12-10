# auger releng readiness — pass 45 (tick auger-releng-2026-12-10-06-31-44)

Measured by tick `auger-releng-2026-12-10-06-31-44` (releng satellite, verify-only).
Measurement window: approximately `2026-12-10T06:31Z` → `2026-12-10T06:45Z` (UTC).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree certified by passes
22/24/26/27/29/32/33/34/35/36/37/38/39/40/41/42/43/44: product-path delta **0** from the last
product anchor `d53b4a0`. The exact-SHA hosted gate is **RED** on the **72nd** consecutive
failure of the same one-test-pair arm across product-identical trees — **three** further failing
push runs since pass 44, each read from its own job log. The single landed remedy remains PR #3,
open ~23.3 h with a green `pull_request` check and `MERGEABLE`/`CLEAN` merge state, still
unmerged.

This pass re-censuses the release range at the current tip (718 non-merge, reconciled +3 from the
715 pass 44 measured), re-measures the release surface, the GitReins absence, the dogfood
binding, the PR #3 state and the deployed-binary probe, and carries every tree-bound
measurement by identity. No new product finding: the failing counters are byte-identical to the
prior 69.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `refs/heads/main`) |
| Candidate / tip | `7609e00a2953d5b3e9427b908696aa086f032efc`; local `HEAD` == `origin/main` == that SHA after `git fetch origin --tags`; `git status --porcelain` empty |
| Pass 44 candidate | `5cdc116cef00e9ceb130bd581d7092c5329d2a5b` |
| Tip advance since pass 44's candidate | `5cdc116` → `7609e00`, **three** commits, all bookkeeping: `1f5f7d7` (`evidence(releng)` — one file under `.coding-hermes/evidence/releng/`, +220 lines), `13429b8` (`board(auger)` — `.coding-hermes/board/{events,tasks}.jsonl`, +4/−1), `7609e00` (`board(auger)` — `.coding-hermes/board/{events,tasks}.jsonl`, +2/−1). `git rev-list --no-merges --count 5cdc116..HEAD` = 3. |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 HEAD -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `git ls-remote --tags origin` lists exactly those two names plus their `^{}` peels ⇒ no `v0.4.0`. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, Latest, not draft/prerelease) and `v0.2.0` (2026-09-30T21:47:14Z). |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md` `## Unreleased` (line 19) carries **8** top-level bullets across **44** non-blank (wrapped) lines, section closing at line 65 (`## v0.2` at 66) |
| Release tooling | `scripts/release.sh` (nine ordered steps: preflight, bump, changelog, openapi, gates, build, sha256, commit+tag, push+release; its dry-run mode runs the read-only preflight only) + `docs/RELEASE.md`; both present and inside the 0-path product delta ⇒ unchanged since the last PASS reading |
| Contention | `contention-census.sh /home/kara/auger` → cwd owners are this session's own shell and helper PIDs (parent + census + its subshells); runner matches naming the checkout: `(none)`; newest wave manifest `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ checkout quiet at measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `gh api
   repos/coding-hermes/auger/commits/7609e00…/check-runs` returns exactly one check-run: id
   `148913349299`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `completed`,
   `conclusion=failure`, started `2026-12-10T05:03:02Z`, completed `05:05:12Z`. Workflow run
   `48476535306` (`gh run list --commit 7609e00…` → `push`, `ci`), one job, step
   `run the gate (tests/gate.sh)` = failure. Job log closing counters:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   2 failed, 779 passed, 231 skipped in 114.04s (0:01:54)
   ```

   Byte-identical counters and test identities to the prior 71 ⇒ **same arm, no new product
   finding**. Wall clock moved; nothing else did.

2. **FLAKY-ARM TALLY: 69 → 72.** Basis: the 69 is carried from pass 44 (67 from 43, 65 from 42,
   59 from 41). This pass independently re-measured **three** further failing push runs, each on
   a product-identical tree (each touches only `.coding-hermes/`), each read from its own job
   log:

   | run | head | created (UTC) | job | counters |
   |---|---|---|---|---|
   | `48472710050` | `1f5f7d7` | 2026-12-10T04:32:23Z | `148900638857` | `2 failed, 779 passed, 231 skipped in 129.80s` |
   | `48473415625` | `13429b8` | 2026-12-10T04:38:02Z | `148903022567` | `2 failed, 779 passed, 231 skipped in 121.43s` |
   | `48476535306` | `7609e00` | 2026-12-10T05:02:58Z | `148913349299` | `2 failed, 779 passed, 231 skipped in 114.04s` |

   Red of record for this tip: **`48476535306`**. The 20-run list window is **20 failure / 0
   success** (`gh run list --limit 20 --json …` → every entry `conclusion=failure`, `push` event,
   single `ci` workflow). 72 consecutive one-arm failures across product-identical trees with one
   unchanged, unmerged remedy — escalation-grade for AUG-225, restated on the row this pass
   because the tally MOVED.

3. **Semver census — RE-RUN at this tip; reconciled to the carried 715.** A fresh run at
   `a0e17ab..HEAD` prints **718**:

   ```
   non_merge_total=718
     feat=36  fix=74  chore=124  docs=32  test=16  ci=5
     other_conventional=414  non_conventional=17
     sum_check=718 (must equal 718)
     breaking_subjects=0 []   breaking_footers=0 []   bump_rule=minor
   ```

   The +3 since pass 44's 715 is reconciled, not drifting product: `git rev-list --no-merges
   --count 5cdc116..HEAD` = **3** (the three carriers in the binding table) and the product-path
   diff over the same range is **0 paths**. The census classifies by SUBJECT, so the three land in
   `other_conventional` (`evidence`, `board`): 411→414; `board`- and `evidence`-subject counts both
   rise; `docs` stays 32 because no carrier touches a `docs/` path.

   Bump: **v0.4.0 (MINOR)** — 36 `feat` + 74 `fix` in the range, zero breaking markers, unchanged
   from passes 40–44. No major confirmation is requested. Absence of breaking markers is not proof
   of API compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; five failed verdicts at the tree-identical product anchor
   (store re-measured).** Positive control: `git ls-tree -r --name-only refs/gitreins/history`
   filtered to `verdict.json` → **355** (unchanged since pass 36).
   - Exact-candidate leg: `git grep -c '7609e00a2953d5b3e9427b908696aa086f032efc'
     refs/gitreins/history` → **rc 1**, zero files matched, on the proven non-empty store ⇒
     absence at this candidate is measured, not an unfinished search.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'` → the same **5**
     history dirs (`2337c3e2`, `28cc7853`, `39692bf7`, `97437be2`, `ade0b42e`), **all five
     re-read from their own `verdict.json` this pass**: `AUG-223` `judged` `passed=false`;
     `AUG-223` `degraded` `passed=false`; `AUG-219` `tier1-only` `passed=false`; `AUG-219`
     `judged` `passed=false`; `AUG-223` `judged` `passed=false` — every one carries
     `.commit = d53b4a0…`. Since `d53b4a0` and this candidate are product-path identical, these
     are **BOUND-VIA-TREE**, task-scoped verdicts — not release-gate evidence — and every one
     failed. Gate state: **OPEN, measured negative at the anchor**.

5. **Dogfood — STALE, unbound (re-measured this pass).** Newest battery is still
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`; its `install-coverage.txt`
   declares the graded tree `263cdeb`. Measured against this candidate with the battery's own
   product set (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml
   docs/VERBS.md skills/`), **8** paths diverge:

   ```
   auger.py
   scripts/bind_row_evidence.py
   skills/auger-usage/SKILL.md
   skills/auger-usage/references/dogfood-spec-context-2026-12-05.md
   tests/gate.sh
   tests/test_auger.py
   tests/test_row_evidence_binding.py
   tests/test_start_project_ids.py
   ```

   Same 8 paths as passes 41–44 (the product tree has not moved since pass 36). Candidate coverage
   **UNVERIFIED**. No dogfood was re-run (QA-lane artifact). **QA-AUGER-26** (P2, pending) still
   records that the auger-qa battery cannot launch from an api_server session.

6. **Repository release driver, read-only preflight — CARRIED PASS (not re-run).** Pass 39 measured
   it at `e80770e` in an isolated linked worktree on a scratch branch with the repo venv on `PATH`:
   exit **0**, `tree: clean`, `tag: v0.4.0 is free`, `auger.py: AUGER_VERSION 0.3 -> 0.4.0`,
   `CHANGELOG.md: '## Unreleased' -> '## v0.4.0'`, `DRY RUN — no file was changed`.
   `scripts/release.sh` and `docs/RELEASE.md` both sit inside the 0-path product delta, so a
   re-invocation would execute identical bytes against an identical tree.
   **Standing reporting defect (product edit, deferred in a verify-only pass):** the driver's
   `'## Unreleased' (44 bullet(s))` line is a non-blank **line** count; the section carries **8**
   bullets across 44 wrapped lines (re-confirmed this pass: lines 20–65, 8 lines matching
   `^- `). Step 5's full local gate was not executed; hosted CI fails the same arm, so the local
   outcome and the package build remain unverified.

7. **Pull request 3 (re-measured this pass).** `state=OPEN`, head
   `301d52737fe486511486e248c38d9c83208275b2`, created `2026-12-09T07:15:26Z` ⇒ **open ~23.3 h**,
   1 file, +13/−1, 1 commit. **First mergeability read this pass returned `UNKNOWN`/`UNKNOWN`**
   (GitHub's lazy compute window); a re-poll seconds later returned **`MERGEABLE`/`CLEAN`**
   (`gh api …/pulls/3` → `mergeable=true`, `mergeable_state=clean`). Its `statusCheckRollup` shows
   the gate check **`SUCCESS`** — branch evidence, not green candidate CI. The `UNKNOWN` first
   read is recorded because pass 44's correction (event `926`) already warns that
   `MERGEABLE`/`CLEAN` plus a green PR check do not establish that every merge policy or
   prerequisite is satisfied; this pass adds that the field is also non-deterministic on a cold
   read. PR #2 (`AUG-204`, created 2026-11-27T03:12:02Z) is also open and is not a release
   blocker.

   **Still the shortest path to a cut:** the sole remedy for the 72-run red is green on its own
   check and mergeable, so nothing mechanical holds it — only an unlanded merge does. That sits
   outside this satellite's boundary (product-side landing, owned by the auger foreman with
   QA-AUGER-23 holding the fix).

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns 0 lines (0 repository secrets); the workflow supplies the DuckBrain URL and the CI flag
   but no token — exactly the `SystemExit: no DuckBrain token` arm. Repository scope measured;
   **organization and environment secret scopes were not inspected ⇒ absence there is
   UNVERIFIED.**

9. **Board records.** Nonterminal census over `tasks.jsonl`: **29 pending, 2 blocked, 1 review**,
   314 complete, 4 done — unchanged from passes 38–44. Max numeric event id at read time: **926**
   (pass 44 consumed 923–926, the last being its correction event).

10. **Deployed-binary staleness — UNVERIFIED.** `command -v auger` → not found (rc 1). This
    limited probe does not establish whether an installation or running deployment exists
    elsewhere, nor its freshness.

## Blocker order (as the driver's own preflight orders it)

1. **step 5 (gates)** — hosted CI is red at the tip (run `48476535306`, tally 72); PR #3 is the
   proposed remedy, green on its own check, `MERGEABLE`, open ~23.3 h; the local full gate and the
   package build remain unverified;
2. **step 1 (preflight / clean tree at the published tip)** — true at measurement; this pass
   commits its own carriers, so the next fire sees a clean tree.

Conditional cut authorization is already satisfied by this lane's standing instruction; it is not
an unmet blocker and is deliberately not listed as one.

Carrier-landing risk is owned by **RELEASE-023** (P2, pending): the mechanism is a **duration**
class (246.0 s – 874.6 s on board-JSONL staged sets against ~56–59 s on markdown sets), not a
hang. Pass 44 recorded its evidence-carrier duration (54.4 s) but left its **board** carrier
duration unrecorded (its own correction, event `926`, measured 184.989 s and only disclosed it in
prose). **This pass records both**, so the RELEASE-023 duration series has its first complete
evidence+board pair:

| pass | carrier | staged set | wall |
|---|---|---|---|
| 44 | `1f5f7d7` evidence | one markdown file, +220 lines | 54.4 s (recorded pass 44, event `925`) |
| 44 | `13429b8` board | board JSONL, +4/−1 | **184.989 s** (measured pass 44, recorded here) |
| 45 | this artifact | one markdown file | recorded in the pass-45 board event |
| 45 | pass-45 board carrier | board JSONL | measured at commit; reported in the pass-45 delivery and owed to the next fire's event if it exceeds the fast band |

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): newest release keys are
  `…/2026-12-10/auger-releng-2026-12-10-03-32-40` and `…/2026-12-10/auger-releng-2026-12-10-04-23-49`
  (pass 44, which also carried the board-correction carrier `5cdc116`); **no** key or carrier
  names `06-31-44` (`grep -c` → 0) and `git log` carries no commit naming it ⇒ **first fire of
  this tick**; ordinal **pass 45**. A sibling lane's key `…/2026-12-10/auger-sync-2026-12-10-05-00-42`
  sits later in the file and belongs to the auger sync lane, not this pass.
- Nothing in this pass re-litigates pass 44's evidence carrier (`1f5f7d7`) or its board carriers
  (`13429b8`, `7609e00`).

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner; QA-AUGER-23
  holds the fix).
- Did not re-run the release driver's preflight (unchanged file, identical tree), the full local
  gate (it is exactly the red arm; the hosted exact-SHA run is the receipt), or the dogfood battery
  (a QA-lane artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit).
- Did not inspect organization- or environment-scope CI secrets (unverified, stated as such).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23
  with PR #3 already written, green on its own check and mergeable; the merge is outside the
  satellite boundary, and RELEASE-023 owns the carrier mechanism. Dispatching there would
  duplicate pending rows.

## Mutations in this pass (in order, planned at draft time)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — `RELEASE-019` title/note refreshed for pass 45 with `detail.metadata`
   rewritten to pass-45 values; AUG-225 audit event (tally 69 → 72, red of record `48476535306`);
   RELEASE-023 audit event (pass-44 board-carrier duration closed, this pass's evidence-carrier
   duration recorded); `ci_result` re-asserted RED.
3. **Ledger record** — namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-06-31-44`, domain `event`.
4. **Delivery** — the api_server tick reply is the delivery; refusals, if any, are named in the
   reply rather than claimed as landed.
