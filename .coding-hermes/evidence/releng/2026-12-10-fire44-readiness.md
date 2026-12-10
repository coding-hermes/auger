# auger releng readiness — pass 44 (tick auger-releng-2026-12-10-04-23-49)

Measured by tick `auger-releng-2026-12-10-04-23-49` (releng satellite, verify-only).
Measurement window: approximately `2026-12-10T04:24Z` → `2026-12-10T04:40Z` (UTC).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree certified by passes
22/24/26/27/29/32/33/34/35/36/37/38/39/40/41/42/43: product-path delta **0** from the last
product anchor `d53b4a0`. The exact-SHA hosted gate is **RED** on the **69th** consecutive
failure of the same one-test-pair arm across product-identical trees — **two** further failing
push runs since pass 43, each read from its own job log. The single landed remedy remains PR #3,
open ~21.3 h with a green `pull_request` check and `MERGEABLE`/`CLEAN` merge state, still
unmerged.

This pass re-censuses the release range at the current tip (715 non-merge, reconciled +2 from the
713 pass 43 measured), re-measures the release surface, the GitReins absence, the dogfood
binding, the PR #3 state and the deployed-binary probe, and carries every tree-bound
measurement by identity. No new product finding: the failing counters are byte-identical to the
prior 67.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `refs/heads/main`) |
| Candidate / tip | `5cdc116cef00e9ceb130bd581d7092c5329d2a5b`; local `HEAD` == `origin/main` == that SHA after `git fetch origin --prune`; `git status --porcelain` empty |
| Pass 43 candidate | `db13a2abb000eaad7dfd581f62c2dbeb8af63966` |
| Tip advance since pass 43's candidate | `db13a2a` → `5cdc116`, **two** commits, both bookkeeping: `f20eb72` (`evidence(releng)` — one file under `.coding-hermes/evidence/releng/`) and `5cdc116` (`board(auger)` — `.coding-hermes/board/{tasks,events}.jsonl` + one `.coding-hermes/evidence/releng/` correction file). `git show --stat 5cdc116` = 3 files, all under `.coding-hermes/`. |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 HEAD -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `git ls-remote --tags origin` lists exactly those two names with their `^{}` peels ⇒ no `v0.4.0`. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, Latest, not draft/prerelease) and `v0.2.0` (2026-09-30T21:47:14Z). |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md:19` `## Unreleased` carries **8** top-level bullets across 44 non-blank (wrapped) lines |
| Release tooling | `scripts/release.sh` (nine ordered steps: preflight, bump, changelog, openapi, gates, build, sha256, commit+tag, push+release; dry-run mode runs the read-only preflight only) + `docs/RELEASE.md`; both present and inside the 0-path product delta ⇒ unchanged since the last PASS reading |
| Contention | `contention-census.sh /home/kara/auger` → cwd owners: `(none)`; runner matches naming the checkout: `(none)`; newest wave manifest `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ checkout quiet at measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `gh api
   repos/coding-hermes/auger/commits/5cdc116…/check-runs` returns exactly one check-run: id
   `148888038622`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `completed`,
   `conclusion=failure`, started `2026-12-10T04:02:52Z`, completed `04:05:30Z`. Workflow run
   `48468962554` (`gh run list --commit 5cdc116…` → `push`, `ci`, attempt 1), one job, step 8
   `run the gate (tests/gate.sh)` = failure (steps 9/10/11 skipped). Job log closing counters:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   2 failed, 779 passed, 231 skipped in 137.73s (0:02:17)
   ```

   Byte-identical counters and test identities to the prior 68 ⇒ **same arm, no new product
   finding**. Wall clock moved; nothing else did.

2. **FLAKY-ARM TALLY: 67 → 69.** Basis: the 67 is carried from pass 43 (65 carried there, 63
   from 42, 59 from 41). This pass independently re-measured **two** further failing push runs,
   each on a product-identical tree (each touches only `.coding-hermes/`), each read from its own
   job log:

   | run | head | created | job | counters |
   |---|---|---|---|---|
   | `48466411580` | `f20eb72` | 2026-12-10T03:42:34Z | `148879461559` | `2 failed, 779 passed, 231 skipped in 140.23s` |
   | `48468962554` | `5cdc116` | 2026-12-10T04:02:48Z | `148888038622` | `2 failed, 779 passed, 231 skipped in 137.73s` |

   Red of record for this tip: **`48468962554`**. The 20-run list window is **20 failure / 0
   success** (`gh run list --limit 20 --json conclusion` → `{"failure":20}`), every entry a `push`
   event on the single `ci` workflow. 69 consecutive one-arm failures across product-identical
   trees with one unchanged, unmerged remedy — escalation-grade for AUG-225, restated on the row
   this pass because the tally MOVED.

3. **Semver census — RE-RUN at this tip; reconciled to the carried 713.** A fresh run at
   `a0e17ab..HEAD` prints **715**:

   ```
   non_merge_total=715
     feat=36  fix=74  chore=124  docs=32  test=16  ci=5
     other_conventional=411  non_conventional=17
     sum_check=715 (must equal 715)
     breaking_subjects=0 []   breaking_footers=0 []   bump_rule=minor
   ```

   The +2 since pass 43's 713 is reconciled, not drifting product: `git rev-list --no-merges
   --count db13a2a..HEAD` = **2** (the two carriers in the table above), and the product-path
   diff over the same range is **0 paths**. The census classifies by SUBJECT, so the two land in
   `other_conventional` (`evidence`, `board`): `other_conventional` 409→411, `board` 303→304,
   `evidence` 27→28. `docs` stays 32 because neither carrier touches a `docs/` path.

   Bump: **v0.4.0 (MINOR)** — 36 `feat` + 74 `fix` in the range, zero breaking markers, unchanged
   from passes 40–43. No major confirmation is requested. Absence of breaking markers is not
   proof of API compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; five failed verdicts at the tree-identical product anchor
   (store re-measured).** Positive control: `git ls-tree -r --name-only refs/gitreins/history`
   filtered to `verdict.json` → **355** (unchanged since pass 36).
   - Exact-candidate leg: `git grep -c '5cdc116cef00e9ceb130bd581d7092c5329d2a5b'
     refs/gitreins/history` → **rc 1**, zero files matched, on the proven non-empty store ⇒
     absence at this candidate is measured, not an unfinished search.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'` → the same **5**
     history dirs (`2337c3e2`, `28cc7853`, `39692bf7`, `97437be2`, `ade0b42e`), **all five
     re-read from their own `verdict.json` this pass**: `AUG-223` `judged` false; `AUG-223`
     `degraded` false; `AUG-219` `tier1-only` false; `AUG-219` `judged` false; `AUG-223`
     `judged` false — every one carries `.commit = d53b4a0…` and `passed=false`. Since `d53b4a0`
     and this candidate are product-path identical, these are **BOUND-VIA-TREE**, task-scoped
     verdicts — not release-gate evidence — and every one failed. Gate state: **OPEN, measured
     negative at the anchor**.

5. **Dogfood — STALE, unbound (re-measured this pass).** Newest battery is still
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`. Its two tree fields disagree by
   design (`00-identity.txt` repo HEAD `790f663`; `install-coverage.txt` graded tree `263cdeb`).
   Measured against this candidate with the battery's own product set (`auger.py tests/ scripts/
   pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`), **8** paths diverge
   from `263cdeb`:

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

   Same 8 paths as passes 41–43 (the product tree has not moved since pass 36). Candidate
   coverage **UNVERIFIED**. No dogfood was re-run (QA-lane artifact). **QA-AUGER-26** (P2, pending)
   still records that the auger-qa battery cannot launch from an api_server session.

6. **Repository release driver, read-only preflight — CARRIED PASS (not re-run).** Pass 39 measured
   it at `e80770e` in an isolated linked worktree on a scratch branch with the repo venv on `PATH`:
   exit **0**, `tree: clean`, `tag: v0.4.0 is free`, `auger.py: AUGER_VERSION 0.3 -> 0.4.0`,
   `CHANGELOG.md: '## Unreleased' -> '## v0.4.0'`, `DRY RUN — no file was changed`.
   `scripts/release.sh` and `docs/RELEASE.md` both sit inside the 0-path product delta, so a
   re-invocation would execute identical bytes against an identical tree.
   **Standing reporting defect (product edit, deferred in a verify-only pass):** the driver's
   `'## Unreleased' (44 bullet(s))` line is a non-blank **line** count; the section carries **8**
   bullets across 44 wrapped lines (re-confirmed this pass: lines 19–65). Step 5's full local gate
   was not executed; hosted CI fails the same arm, so the local outcome and the package build
   remain unverified.

7. **Pull request 3 (re-measured this pass).** `state=OPEN`, head
   `releng/qa-auger-23-salvage @ 301d52737fe486511486e248c38d9c83208275b2`, created
   `2026-12-09T07:15:26Z` ⇒ **open ~21.3 h**. Merge state **`MERGEABLE`/`CLEAN`**. Its
   `statusCheckRollup` shows the gate check **`SUCCESS`** (run `48250467987`, job `148119291939`,
   `pull_request` event) — branch evidence, not green candidate CI. PR #2
   (`chd-fulltext-dogfood-feedback`, AUG-204, created 2026-11-27) is also open and is not a
   release blocker.

   **Still the shortest path to a cut:** the sole remedy for the 69-run red is green on its own
   check and mergeable, so nothing mechanical holds it — only an unlanded merge does. That sits
   outside this satellite's boundary (product-side landing, owned by the auger foreman with
   QA-AUGER-23 holding the fix).

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns 0 lines (0 repository secrets); the workflow supplies `DUCKDBRAIN_URL`/`AUGER_CI=1` but
   no token — exactly the `SystemExit: no DuckBrain token` arm. Repository scope measured;
   **organization and environment secret scopes were not inspected ⇒ absence there is UNVERIFIED.**

9. **Board records.** Nonterminal census over `tasks.jsonl`: **29 pending, 2 blocked, 1 review**,
   314 complete, 4 done — unchanged from passes 38–43. Max numeric event id at read time: **922**
   (pass 43 consumed 919–922). Working tree clean at tick start (`git status --porcelain` empty);
   no `.git/index.lock`.

10. **Deployed-binary staleness — UNVERIFIED.** `command -v auger` → not found (rc 1). This
    limited probe does not establish whether an installation or running deployment exists
    elsewhere, nor its freshness.

## Blocker order (as the driver's own preflight orders it)

1. **step 5 (gates)** — hosted CI is red at the tip (run `48468962554`, tally 69); PR #3 is the
   proposed remedy, green on its own check, `MERGEABLE`, open ~21.3 h; the local full gate and
   the package build remain unverified;
2. **step 1 (preflight / clean tree at the published tip)** — true at measurement; this pass
   commits its own carriers, so the next fire sees a clean tree.

Conditional cut authorization is already satisfied by this lane's standing instruction; it is not
an unmet blocker and is deliberately not listed as one.

Carrier-landing risk is owned by **RELEASE-023** (P2, pending): the mechanism is a **duration**
class (246.0 s – 874.6 s on board-JSONL staged sets against ~56–59 s on markdown sets), not a
hang. Pass 43's artifact claimed a RELEASE-023 duration event would be appended and did not land
one; its board correction (event `922`) discloses the unfulfilment. **This pass appends the
event**, with its own measured carrier durations, rather than repeating the promise.

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): newest keys are
  `…/2026-12-10/auger-releng-2026-12-10-03-32-40` and its pass-43 record (which also carried the
  board-correction carrier `5cdc116`); **no** key or carrier names `04-23-49` (`grep -c` → 0) ⇒
  **first fire of this tick**; ordinal **pass 44**.
- Nothing in this pass re-litigates pass 43's evidence carrier (`f20eb72`) or its board carrier
  (`5cdc116`).

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner; QA-AUGER-23
  holds the fix).
- Did not re-run the release driver's preflight (unchanged file, identical tree), the full local
  gate (it is exactly the red arm; the hosted exact-SHA run is the receipt), or the dogfood battery
  (a QA-lane artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23
  with PR #3 already written, green on its own check and mergeable; the merge is outside the
  satellite boundary, and RELEASE-023 owns the carrier mechanism. Dispatching there would
  duplicate pending rows.

## Mutations in this pass (in order, planned at draft time)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — `RELEASE-019` title/note refreshed for pass 44 with `detail.metadata`
   rewritten to pass-44 values; AUG-225 audit event (tally 67 → 69, red of record
   `48468962554`); RELEASE-023 audit event (this pass's carrier durations); `ci_result`
   re-asserted RED.
3. **Ledger record** — namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-04-23-49`, domain `event`.
4. **Delivery** — the api_server tick reply is the delivery; refusals, if any, are named in the
   reply rather than claimed as landed.
