# auger releng readiness — pass 43 (tick auger-releng-2026-12-10-03-32-40)

Measured by tick `auger-releng-2026-12-10-03-32-40` (releng satellite, verify-only).
Measurement window: approximately `2026-12-10T03:33Z` → `2026-12-10T03:38Z` (UTC).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree certified by passes
22/24/26/27/29/32/33/34/35/36/37/38/39/40/41/42: product-path delta **0** from the last product
anchor `d53b4a0`. The exact-SHA hosted gate is **RED** on the **67th** consecutive failure of the
same one-test-pair arm across product-identical trees — **two** further failing push runs since
pass 42, each read from its own job log. The single landed remedy remains PR #3, now open with a
green `pull_request` check and `MERGEABLE`/`CLEAN` merge state at ~20.4 h, still unmerged.

This pass re-censuses the release range at the current tip (713 non-merge, reconciled +2 from the
711 pass 42 measured), re-measures the release surface, the GitReins absence, the dogfood binding,
the PR #3 state and the deployed-binary probe, and carries every tree-bound measurement by
identity. No new product finding: the failing counters are byte-identical to the prior 65.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`origin/HEAD -> origin/main`) |
| Candidate / tip | `db13a2abb000eaad7dfd581f62c2dbeb8af63966`; `git rev-list --left-right --count origin/main...HEAD` → `0 0` after `git fetch --no-tags origin main` (rc 0) |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33), `829b4d0` (34), `4dee8a0` (35), `ddd93bc` (36), `7085b00` (37), `dced7eb` (38), `e80770e` (39), `0194701` (40), `400574c` (41), `7ae270b` (42) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 HEAD -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Tip advance since pass 42's candidate | `7ae270b` → `db13a2a`, **two** commits, both bookkeeping: `638370d` (`evidence(releng)` — one file under `.coding-hermes/evidence/releng/`) and `db13a2a` (`board(auger)` — `.coding-hermes/board/{tasks,events}.jsonl`). `git show --stat` on each confirms nothing outside those paths. |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `git ls-remote --tags origin` lists exactly those two names with their `^{}` peels ⇒ no `v0.4.0`. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, Latest, not draft/prerelease) and `v0.2.0` (2026-09-30T21:47:14Z). |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md:19` `## Unreleased` carries **8** top-level bullets across 44 non-blank (wrapped) lines |
| Release tooling | `scripts/release.sh` (nine ordered steps: preflight, bump, changelog, openapi, gates, build, sha256, commit+tag, push+release; dry-run mode runs the read-only preflight only) + `docs/RELEASE.md`; both inside the 0-path product delta ⇒ unchanged since the last PASS reading |
| Contention | `contention-census.sh /home/kara/auger` → cwd owners: `(none)`; runner matches naming the checkout: `(none)`; newest wave manifest `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ checkout quiet at measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `db13a2abb000eaad7dfd581f62c2dbeb8af63966` returns exactly one check-run: id `148873551215`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `completed`,
   `conclusion=failure`, started `2026-12-10T03:28:58Z`, completed `03:31:12Z`, one job, one
   failing step `run the gate (tests/gate.sh)`. Its log's closing counters:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   2 failed, 779 passed, 231 skipped in 104.87s (0:01:44)
   ```

   Byte-identical counters and test identities to the prior 66 ⇒ **same arm, no new product
   finding**. Wall clock moved; nothing else did.

2. **FLAKY-ARM TALLY: 65 → 67.** Basis: the 65 is carried from pass 42 (59 from 41, 57 from 40).
   This pass independently re-measured **two** further failing push runs, each on a
   product-identical tree (each touches only `.coding-hermes/`), each read from its own job log:

   | run | head | created | job | counters |
   |---|---|---|---|---|
   | `48461188409` | `638370d` | 2026-12-10T03:01:49Z | `148861663314` | `2 failed, 779 passed, 231 skipped in 122.33s` |
   | `48464674014` | `db13a2a` | 2026-12-10T03:28:54Z | `148873551215` | `2 failed, 779 passed, 231 skipped in 104.87s` |

   Red of record for this tip: **`48464674014`**. The 20-run list window is **20 failure / 0
   success** (`gh run list --limit 20 --json conclusion` → `{"failure":20}`), every entry a `push`
   event on the single `ci` workflow. 67 consecutive one-arm failures across product-identical
   trees with one unchanged, unmerged remedy — escalation-grade for AUG-225, restated on the row
   this pass because the tally MOVED.

3. **Semver census — RE-RUN at this tip; reconciled to the carried 711.** A fresh run at
   `a0e17ab..HEAD` prints **713**:

   ```
   non_merge_total=713
     feat=36  fix=74  chore=124  docs=32  test=16  ci=5
     other_conventional=409  non_conventional=17
     sum_check=713 (must equal 713)
     breaking_subjects=0 []   breaking_footers=0 []   bump_rule=minor
   ```

   The +2 since pass 42's 711 is reconciled, not drifting product: `git rev-list --no-merges
   --count 7ae270b..HEAD` = **2**, both bookkeeping (table above), and the product-path diff over
   the same range is **0 paths**. The census classifies by SUBJECT, so the two land in
   `other_conventional` (`evidence`, `board`): `other_conventional` 407→409, `board` 302→303,
   `evidence` 26→27. `docs` stays 32 because neither carrier touches a `docs/` path.

   Bump: **v0.4.0 (MINOR)** — 36 `feat` + 74 `fix` in the range, zero breaking markers, unchanged
   from passes 40/41/42. No major confirmation is requested. Absence of breaking markers is not
   proof of API compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; five failed verdicts at the tree-identical product anchor
   (store re-measured).** Positive control: `git ls-tree -r --name-only refs/gitreins/history`
   filtered to `verdict.json` → **355** (unchanged since pass 36).
   - Exact-candidate leg: `git grep -c 'db13a2abb000eaad7dfd581f62c2dbeb8af63966'
     refs/gitreins/history` → **rc 1**, zero files matched, on the proven non-empty store ⇒ absence
     at this candidate is measured, not an unfinished search.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'` → the same **5**
     history dirs (`2337c3e2`, `28cc7853`, `39692bf7`, `97437be2`, `ade0b42e`), re-read this pass
     from their own `verdict.json`: `AUG-223` `judged` false, `AUG-223` `degraded` false,
     `AUG-219` `tier1-only` false, `AUG-219` `judged` false, `AUG-223` `judged` false — every one
     carries `.commit = d53b4a0…` and `passed=false`. Since `d53b4a0` and this candidate are
     product-path identical, these are **BOUND-VIA-TREE**, task-scoped verdicts — not release-gate
     evidence — and every one failed. Gate state: **OPEN, measured negative at the anchor**.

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

   Same 8 paths as passes 41 and 42 (the product tree has not moved since pass 36). Candidate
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
   bullets across 44 wrapped lines (re-confirmed this pass: `awk` over `## Unreleased` → 8, lines
   19–65). Step 5's full local gate was not executed; hosted CI fails the same arm, so the local
   outcome and the package build remain unverified.

7. **Pull request 3 (re-measured this pass).** `state=OPEN`, head
   `releng/qa-auger-23-salvage @ 301d52737fe486511486e248c38d9c83208275b2`, created
   `2026-12-09T07:15:26Z` ⇒ **open ~20.4 h**. Merge state **`MERGEABLE`/`CLEAN`** (a first probe
   answered `UNKNOWN`, which is GitHub not yet having computed merge state — not evidence of a
   conflict). Its `statusCheckRollup` shows the gate check **`SUCCESS`** — `pull_request`-event
   branch evidence, not green candidate CI. PR #2 (`chd-fulltext-dogfood-feedback`, AUG-204,
   created 2026-11-27) is also open and is not a release blocker.

   **New this pass, worth naming:** the sole remedy for the 67-run red is now *both* green on its
   own check and mergeable, so nothing mechanical holds it — only an unlanded merge does. That is
   the shortest path to a cut, and it sits outside this satellite's boundary (product-side landing,
   owned by the auger foreman with QA-AUGER-23 holding the fix).

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns 0 lines (0 repository secrets); the workflow supplies `DUCKBRAIN_URL`/`AUGER_CI=1` but no
   token — exactly the `SystemExit: no DuckBrain token` arm. Repository scope measured;
   **organization and environment secret scopes were not inspected ⇒ absence there is UNVERIFIED.**

9. **Board records.** Nonterminal census over `tasks.jsonl`: **29 pending, 2 blocked, 1 review**,
   314 complete, 4 done — unchanged from passes 38–42. Max numeric event id at read time: **919**
   (pass 42 consumed 914–919). Working tree clean at tick start (`git status --porcelain` empty);
   no `.git/index.lock`.

10. **Deployed-binary staleness — UNVERIFIED.** `command -v auger` → not found (rc 1);
    `/usr/local/bin/auger` and `~/.local/bin/auger` both absent. This limited probe does not
    establish whether an installation or running deployment exists elsewhere, nor its freshness.

## Blocker order (as the driver's own preflight orders it)

1. **step 5 (gates)** — hosted CI is red at the tip (run `48464674014`, tally 67); PR #3 is the
   proposed remedy, green on its own check, `MERGEABLE`, open 20.4 h; the local full gate and the
   package build remain unverified;
2. **step 1 (preflight / clean tree at the published tip)** — true at measurement; this pass
   commits its own carriers, so the next fire sees a clean tree.

Conditional cut authorization is already satisfied by this lane's standing instruction; it is not
an unmet blocker and is deliberately not listed as one.

Carrier-landing risk is owned by **RELEASE-023** (P2, pending): the mechanism is a **duration**
class (246.0 s – 874.6 s on board-JSONL staged sets against ~56–59 s on markdown sets), not a hang.
This pass appends its own carrier-measured duration rather than duplicating the row.

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): newest keys are
  `…/2026-12-10/auger-releng-2026-12-10-01-58-24`, its `-delivery`, and
  `…/2026-12-10/auger-releng-2026-12-10-02-56-34`; **no** key carries `03-32-40`, and no carrier
  commit names it ⇒ **first fire of this tick**; ordinal **pass 43**.
- Pass 42 minted its record but no delivery sibling (api_server fire: the tick reply is the
  delivery), so its delivery is named UNVERIFIED rather than retro-receipted.
- Nothing in this pass re-litigates pass 42's evidence carrier (`638370d`) or the board carrier
  (`db13a2a`).

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner; QA-AUGER-23
  holds the fix).
- Did not re-run the release driver's preflight (unchanged file, identical tree), the full local
  gate (it is exactly the red arm; the hosted exact-SHA run is the receipt), or the dogfood battery
  (a QA-lane artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23
  with PR #3 already written and mergeable, the merge is outside the satellite boundary, and
  RELEASE-023 owns the carrier mechanism. Dispatching there would duplicate pending rows.

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — planned: `RELEASE-019` title/note refreshed for pass 43 with
   `detail.metadata` rewritten to pass-43 values; AUG-225 audit event (tally 65 → 67); RELEASE-023
   audit event (this pass's carrier duration); `ci_result` re-asserted RED.
3. **Ledger record** — planned: namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-03-32-40`, domain `event`.
4. **Delivery** — the api_server tick reply is the delivery; no Telegram send is made from this
   surface.
