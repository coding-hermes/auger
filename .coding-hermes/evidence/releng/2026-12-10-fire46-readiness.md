# auger releng readiness — pass 46 (tick auger-releng-2026-12-10-06-50-18)

Measured by tick `auger-releng-2026-12-10-06-50-18` (releng satellite, verify-only).
Measurement window: approximately `2026-12-10T06:50Z` → `2026-12-10T07:00Z` (UTC).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree certified by passes
22/24/26/27/29/32/33/34/35/36/37/38/39/40/41/42/43/44/45: product-path delta **0** from the last
product anchor `d53b4a0`. The exact-SHA hosted gate is **RED** on the **74th** consecutive failure
of the same one-test-pair arm across product-identical trees — **two** further failing push runs
since pass 45, each read from its own job log and each byte-identical in counters. The single
landed remedy remains PR #3, open ~23.6 h with a green `pull_request` check and
`MERGEABLE`/`CLEAN` merge state, still unmerged.

This pass re-measures the exact-SHA gate and the two new runs, re-censuses the release range at
the current tip (720 non-merge, reconciled +2 from the 718 pass 45 measured), re-measures the
release surface, the GitReins store and candidate absence, the dogfood divergence, the PR #3
state, the version surface and the board census, and carries every tree-bound measurement by
identity. It also closes the RELEASE-023 duration pair pass 45 owed (its evidence carrier 58 s and
its board carrier 301 s).

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` |
| Candidate / tip | `ccabaabbff99333e342601b884b65a3bc41d9a96`; local `HEAD` == `origin/main` == that SHA after `git fetch --no-tags origin main`; `git status --porcelain` empty |
| Pass 45 candidate | `7609e00a2953d5b3e9427b908696aa086f032efc` |
| Tip advance since pass 45's candidate | `7609e00` → `ccabaab`, **three** commits, all bookkeeping: `e5f0de2` (`evidence(releng)` — one file under `.coding-hermes/evidence/releng/`, +235 lines), `ccabaab` (`board(auger)` — `.coding-hermes/board/{events,tasks}.jsonl`, +4/−1). `git rev-list --no-merges --count 7609e00..HEAD` = 2. |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 HEAD -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `git ls-remote --tags origin` lists exactly those two names plus their `^{}` peels ⇒ no `v0.4.0`. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, `isLatest` true, not draft/prerelease) and `v0.2.0` (2026-09-30T21:47:14Z) — read from `gh release list --json tagName,name,publishedAt,isLatest,isDraft,isPrerelease`. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`) — unchanged, inside the 0-path product delta |
| Release tooling | `scripts/release.sh` (nine ordered steps: preflight, bump, changelog, openapi, gates, build, sha256, commit+tag, push+publish; a dry-run mode runs the read-only preflight only, and preflight refuses a dirty tree, a HEAD that is not the published tip, an existing tag, or an empty Unreleased section) + `docs/RELEASE.md`; both inside the 0-path product delta ⇒ unchanged since the last reading |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).**
   `gh api repos/coding-hermes/auger/commits/ccabaab…/check-runs` returns `total_count` **1**:
   id `148956775837`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`,
   `conclusion=failure`. Workflow run **`48489547152`** (`ci`, `push`, created
   `2026-12-10T06:42:36Z`, updated `06:45:08Z`), one job, step
   `run the gate (tests/gate.sh)` = failure; the three live-arm steps and the docs-check step are
   `skipped` by the workflow's own condition. Job log closing counters:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   2 failed, 779 passed, 231 skipped in 114.04s
   ```

   Byte-identical counters and test identities to the prior 73 ⇒ **same arm, no new product
   finding**. Wall clock moved; nothing else did.

2. **FLAKY-ARM TALLY: 72 → 74.** Basis: the 72 is carried from pass 45 (69 from 44, 67 from 43, 65
   from 42, 59 from 41). This pass independently re-measured **two** further failing push runs,
   each on a product-identical tree, each read from its own job log:

   | run | head | created (UTC) | job | counters |
   |---|---|---|---|---|
   | `48488653871` | `e5f0de2` | 2026-12-10T06:35:57Z | `148953784735` | `2 failed, 779 passed, 231 skipped in 132.52s` |
   | `48489547152` | `ccabaab` | 2026-12-10T06:42:36Z | `148956775837` | `2 failed, 779 passed, 231 skipped in 114.04s` |

   Red of record for this tip: **`48489547152`** (check-run `148956775837`). The 20-run list window
   is **20 failure / 0 success**. 74 consecutive one-arm failures across product-identical trees
   with one unchanged, unmerged remedy — escalation-grade for AUG-225, restated on the row this
   pass because the tally MOVED.

3. **Semver census — RE-RUN at this tip; reconciled to the carried 718.** A fresh run at
   `a0e17ab..HEAD` prints **720**:

   ```
   non_merge_total=720
     feat=36  fix=74  chore=124  docs=32  test=16  ci=5
     other_conventional=416  non_conventional=17
     sum_check=720 (must equal 720)
     breaking_subjects=0 []   breaking_footers=0 []   bump_rule=minor
   ```

   The +2 since pass 45's 718 is reconciled, not drifting product: `git rev-list --no-merges
   --count 7609e00..HEAD` = **2** (the evidence carrier and the board carrier in the binding
   table) and the product-path diff over the same range is **0 paths**. The census classifies by
   SUBJECT, so the two land in `other_conventional` (`evidence`, `board`): 414→416.

   Bump: **v0.4.0 (MINOR)** — 36 `feat` + 74 `fix` in the range, zero breaking markers, unchanged
   from passes 40–45. No major confirmation is requested. Absence of breaking markers is not proof
   of API compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; anchor verdicts carried by tree identity (store re-measured).**
   Positive control: `git ls-tree -r --name-only refs/gitreins/history` filtered to `verdict.json`
   → **355** (unchanged since pass 36).
   - Exact-candidate leg: `git grep -l 'ccabaabbff99333e342601b884b65a3bc41d9a96'
     refs/gitreins/history` → **rc 1**, zero files matched, on the proven non-empty store ⇒
     absence at this candidate is measured, not an unfinished search.
   - Product-anchor leg: **carried, not re-read this pass** — pass 45 re-read all **5** history
     dirs (`2337c3e2`, `28cc7853`, `39692bf7`, `97437be2`, `ade0b42e`): `AUG-223` `judged`
     `passed=false`; `AUG-223` `degraded` `passed=false`; `AUG-219` `tier1-only` `passed=false`;
     `AUG-219` `judged` `passed=false`; `AUG-223` `judged` `passed=false`, every one carrying
     `.commit = d53b4a0…`. The tree is product-path identical, so those are BOUND-VIA-TREE,
     task-scoped verdicts — not release-gate evidence — and every one failed. Gate state:
     **OPEN, measured negative at the anchor**, carried at that label.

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

   Same 8 paths as passes 41–45 (the product tree has not moved since pass 36). Candidate coverage
   **UNVERIFIED**. No dogfood was re-run (QA-lane artifact). **QA-AUGER-26** (P2, pending) still
   records that the auger-qa battery cannot launch from an api_server session.

6. **Repository release driver, read-only preflight — CARRIED PASS (not re-run).** Pass 39 measured
   it at `e80770e` in an isolated linked worktree on a scratch branch with the repo venv on `PATH`:
   exit **0**, `tree: clean`, `tag: v0.4.0 is free`, `auger.py: AUGER_VERSION 0.3 -> 0.4.0`,
   `CHANGELOG.md: '## Unreleased' -> '## v0.4.0'`, `DRY RUN — no file was changed`.
   `scripts/release.sh` and `docs/RELEASE.md` both sit inside the 0-path product delta, so a
   re-invocation would execute identical bytes against an identical tree. This pass did not
   re-invoke it; the carry is labelled, not fresh.
   **Standing reporting defect (product edit, deferred in a verify-only pass):** the driver's
   `'## Unreleased' (44 bullet(s))` line is a non-blank **line** count; the section carries **8**
   bullets across 44 wrapped lines.
   Step 5's full local gate was not executed; hosted CI fails the same arm, so the local outcome
   and the package build remain unverified.

7. **Pull request 3 (re-measured this pass).** `state=OPEN`, head
   `301d52737fe486511486e248c38d9c83208275b2`, created `2026-12-09T07:15:26Z` ⇒ **open ~23.6 h**,
   1 file, +13/−1, 1 commit, `mergeable=true`, `mergeable_state=clean` on this read. Its
   `statusCheckRollup` showed the gate check `SUCCESS` at pass 45 — branch evidence, not green
   candidate CI, and not re-read this pass. PR #2 (`AUG-204`, created 2026-11-27T03:12:02Z) is also
   open (`UNKNOWN` mergeability) and is not a release blocker.

   **Still the shortest path to a cut:** the sole remedy for the 74-run red is green on its own
   check and mergeable, so nothing mechanical holds it — only an unlanded merge does. That sits
   outside this satellite's boundary (product-side landing, owned by the auger foreman with
   QA-AUGER-23 holding the fix).

8. **CI credential scope (restated from pass 45, not re-probed this pass).**
   `gh secret list --repo coding-hermes/auger` returned 0 lines; the workflow supplies the
   DuckBrain URL and the CI flag but no token — exactly the `SystemExit: no DuckBrain token` arm.
   Repository scope was measured; **organization and environment secret scopes were not inspected
   ⇒ absence there is UNVERIFIED.**

9. **Board records (read this pass).** Nonterminal census over `tasks.jsonl`: **29 pending, 2
   blocked, 1 review**, 314 complete, 4 done — unchanged from passes 38–45. Max numeric event id at
   read time: **929** (pass 45 consumed 928 and 929).

10. **Deployed-binary staleness — UNVERIFIED.** `command -v auger` → not found (rc 1). This
    limited probe does not establish whether an installation or running deployment exists
    elsewhere, nor its freshness.

## Blocker order (as the driver's own preflight orders it)

1. **step 5 (gates)** — hosted CI is red at the tip (run `48489547152`, tally 74); PR #3 is the
   proposed remedy, green on its own check, `MERGEABLE`, open ~23.6 h; the local full gate and the
   package build remain unverified;
2. **step 1 (preflight / clean tree at the published tip)** — true at measurement; this pass
   commits its own carriers, so the next fire sees a clean tree.

Conditional cut authorization is already satisfied by this lane's standing instruction; it is not
an unmet blocker and is deliberately not listed as one.

Carrier-landing risk is owned by **RELEASE-023** (P2, pending): the mechanism is a **duration**
class (246.0 s – 874.6 s on board-JSONL staged sets against ~56–59 s on markdown sets), not a
hang. Pass 45 measured both of its own carriers (58 s evidence, 301 s board) in its ledger record
but its artifact left the board-carrier figure owed to the next fire. **This pass records both**,
so the RELEASE-023 duration series has its second complete evidence+board pair:

| pass | carrier | staged set | wall |
|---|---|---|---|
| 44 | `1f5f7d7` evidence | one markdown file, +220 lines | 54.4 s (recorded pass 44, event `925`) |
| 44 | `13429b8` board | board JSONL, +4/−1 | 184.989 s (measured pass 44, recorded pass 45) |
| 45 | `e5f0de2` evidence | one markdown file, +235 lines | 58 s (pass-45 ledger attributes) |
| 45 | `ccabaab` board | board JSONL, +4/−1 | 301 s (pass-45 ledger attributes) |
| 46 | this artifact | one markdown file | measured at commit; reported in delivery |
| 46 | pass-46 board carrier | board JSONL | measured at commit; reported in delivery |

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): pass 45 minted
  `…/2026-12-10/auger-releng-2026-12-10-06-31-44` (`pass: 45`, candidate `7609e00`). Between it and
  this fire sits `…/2026-12-10/auger-releng-2026-12-10-06-46-12`, a **ledger-only** sibling fire
  (no `pass` attribute, `board_update: "UNWRITTEN"`, candidate `ccabaab`, census 720, run
  `48489547152`) — it measured but landed no artifact and no board carrier, and says so itself.
  This pass is therefore the **first full pass after 45**: ordinal **pass 46**, with the 06-46-12
  fire recorded here as a key-less-carrier predecessor rather than as pass 46.
- Nothing in this pass re-litigates pass 45's evidence carrier (`e5f0de2`) or board carrier
  (`ccabaab`); both are read as predecessors.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner; QA-AUGER-23
  holds the fix).
- Did not re-run the release driver's preflight (unchanged file, identical tree), the full local
  gate (it is exactly the red arm; the hosted exact-SHA run is the receipt), or the dogfood battery
  (a QA-lane artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit).
- Did not re-probe organisation- or environment-scope CI secrets (unverified, stated as such).
- Did not re-read the five anchor GitReins verdicts (carried by tree identity; labelled).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23
  with PR #3 already written and mergeable; the merge is outside the satellite boundary, and
  RELEASE-023 owns the carrier mechanism. Dispatching there would duplicate pending rows.

## Mutations in this pass (in order, planned at draft time)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — `RELEASE-019` title/note refreshed for pass 46 with `detail.metadata`
   rewritten to pass-46 values; AUG-225 audit event (tally 72 → 74, red of record `48489547152`);
   RELEASE-023 audit event (pass-45 evidence 58 s + board 301 s duration pair, plus this pass's two
   carriers); `ci_result` re-asserted RED.
3. **Ledger record** — namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-06-50-18`, domain `event`.
4. **Delivery** — the api_server tick reply is the delivery; refusals, if any, are named in the
   reply rather than claimed as landed.
