# auger releng readiness — pass 47 (tick auger-releng-2026-12-10-07-37-26)

Measured by tick `auger-releng-2026-12-10-07-37-26` (releng satellite, verify-only).
Measurement window: approximately `2026-12-10T07:37Z` → `2026-12-10T07:45Z` (UTC).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree certified by passes
22/24/26/27/29/32/33/34/35/36/37/38/39/40/41/42/43/44/45/46: product-path delta **0** from the last
product anchor `d53b4a0`. The exact-SHA hosted gate is **RED** on the **76th** consecutive failure
of the same one-test-pair arm across product-identical trees — **two** further failing push runs
since pass 46, each read from its own job log and each byte-identical in counters. The single
landed remedy remains PR #3, open **~24.5 h** with a green `pull_request` check, still unmerged.

This pass re-measures the exact-SHA gate and the two new runs, re-censuses the release range at the
current tip (722 non-merge, reconciled +2 from the 720 pass 46 measured), re-measures the release
surface, the GitReins store and candidate absence, the dogfood divergence, the PR state, the version
surface, CI credential scope and the board census, and carries every tree-bound measurement by
identity.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` |
| Candidate / tip | `3f88d00e4bd9acbb0af45fb2e376b5615b908e57`; local `HEAD` == `origin/main` == that SHA after `git fetch --tags origin`; `git rev-list --left-right --count HEAD...origin/main` = `0 0`; `git status --porcelain` empty |
| Pass 46 candidate | `ccabaabbff99333e342601b884b65a3bc41d9a96` |
| Tip advance since pass 46's candidate | `ccabaab` → `3f88d00`, **two** commits, both bookkeeping: `ed91e8a` (`evidence(releng)` — one file under `.coding-hermes/evidence/releng/`, +229 lines), `3f88d00` (`board(auger)` — `.coding-hermes/board/{events,tasks}.jsonl`, +4/−1). `git rev-list --no-merges --count ccabaab..HEAD` = 2. |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07 16:39:49Z, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 HEAD -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `git ls-remote --tags origin` lists exactly those two names plus their `^{}` peels ⇒ no `v0.4.0`. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, `Latest`) and `auger v0.2.0` (2026-09-30T21:47:14Z). |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md` carries `## v0.3` plus `## Unreleased` (8 bullets across 44 wrapped lines) — unchanged, inside the 0-path product delta |
| Release tooling | `scripts/release.sh` (20600 bytes, nine ordered steps: preflight, bump, changelog, openapi, gates, build, sha256, commit+tag, push+publish; a dry-run mode runs the read-only preflight only) + `docs/RELEASE.md` (7616 bytes); both inside the 0-path product delta ⇒ byte-identical to the pass-39 reading |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).**
   `gh api repos/coding-hermes/auger/commits/3f88d00…/check-runs` returns `total_count` **1**:
   id `148968521469`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`,
   `conclusion=failure`, started `2026-12-10T07:08:18Z`. Workflow run **`48493075904`**
   (`ci`, `push`, created `2026-12-10T07:08:15Z`), one job, 23 steps: step 8
   `run the gate (tests/gate.sh)` = **failure**; steps 9/10/11 (`docs-check`, live arms) are
   `skipped` by the workflow's own condition; steps 1–7 `success`. Job log closing counters:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token
   2 failed, 779 passed, 231 skipped in 111.88s (0:01:51)
   ```

   Byte-identical counters and test identities to the prior 75 ⇒ **same arm, no new product
   finding**. Wall clock moved; nothing else did.

2. **FLAKY-ARM TALLY: 74 → 76.** Basis (restated, machine-reproducible): `gh run list --repo
   coding-hermes/auger --workflow ci --limit 100 --json databaseId,conclusion,headBranch,event`,
   filter `event=="push" and headBranch=="main"`, count entries with
   `databaseId > 47873274444` (the product anchor's own run) — every one is
   `conclusion=="failure"` and every one sits on a product-identical tree. Machine read this pass:
   **76**. This pass independently re-measured **two** further failing push runs, each from its own
   job log:

   | run | head | created (UTC) | job | counters |
   |---|---|---|---|---|
   | `48492096072` | `ed91e8a` | 2026-12-10T07:01:16Z | `148965209999` | `2 failed, 779 passed, 231 skipped in 117.83s` |
   | `48493075904` | `3f88d00` | 2026-12-10T07:08:15Z | `148968521469` | `2 failed, 779 passed, 231 skipped in 111.88s` |

   Red of record for this tip: **`48493075904`** (check-run/job `148968521469`). The 20-run list
   window is **20 failure / 0 success**. Reconciliation of the tally basis against the anchor:
   76 strictly after the anchor run; **77** when the anchor commit's own failing run `47873274444`
   is included; **78** is the full consecutive push-run streak once the single pre-anchor push
   `47864450775` (`c06e2c5d`) is added. This pass reports **76** because that is the basis the
   carried series uses (74 + 2 new runs = 76, exact). 76 consecutive one-arm failures across
   product-identical trees with one unchanged, unmerged remedy — escalation-grade for AUG-225,
   restated on the row this pass because the tally MOVED.

3. **Semver census — RE-RUN at this tip; reconciled to the carried 720.** A fresh run at
   `a0e17ab..HEAD` prints **722**:

   ```
   non_merge_total=722
     feat=36  fix=74  chore=124  docs=32  test=16  ci=5
     other_conventional=418  non_conventional=17
     recognized_conventional=287
     sum_check=722 (must equal 722)
     breaking_subjects=0 []   breaking_footers=0 []   bump_rule=minor
   ```

   The +2 since pass 46's 720 is reconciled, not drifting product: `git rev-list --no-merges
   --count ccabaab..HEAD` = **2** (the evidence carrier and the board carrier in the binding
   table) and the product-path diff over the same range is **0 paths**. The census classifies by
   SUBJECT, so both land in `other_conventional` (`evidence`, `board`): 416 → 418.

   Bump: **v0.4.0 (MINOR)** — 36 `feat` + 74 `fix` in the range, zero breaking markers, unchanged
   from passes 40–46. No major confirmation is requested. Absence of breaking markers is not proof
   of API compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict.** Positive control: `git ls-tree -r --name-only
   refs/gitreins/history` filtered to `verdict.json` → **355** (unchanged since pass 36).
   - Exact-candidate leg: `git grep -l '3f88d00e4bd9acbb0af45fb2e376b5615b908e57'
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

   Same 8 paths as passes 41–46 (the product tree has not moved since pass 36). Candidate coverage
   **UNVERIFIED**. No dogfood was re-run (QA-lane artifact). **QA-AUGER-26** (P2, pending) still
   records that the auger-qa battery cannot launch from an api_server session.

6. **Repository release driver, read-only preflight — CARRIED PASS (not re-run).** Pass 39 measured
   it at `e80770e` in an isolated linked worktree on a scratch branch with the repo venv on `PATH`:
   exit **0**, `tree: clean`, `tag: v0.4.0 is free`, `AUGER_VERSION 0.3 -> 0.4.0`,
   `CHANGELOG.md: '## Unreleased' -> '## v0.4.0'`, `DRY RUN — no file was changed`.
   `scripts/release.sh` (20600 bytes) and `docs/RELEASE.md` (7616 bytes) both sit inside the
   0-path product delta, so a re-invocation would execute identical bytes against an identical
   tree. This pass did not re-invoke it; the carry is labelled, not fresh.
   **Standing reporting defect (product edit, deferred in a verify-only pass):** the driver's
   `'## Unreleased' (44 bullet(s))` line is a non-blank **line** count; the section carries **8**
   bullets across 44 wrapped lines.
   Step 5's full local gate was not executed; hosted CI fails the same arm, so the local outcome
   and the package build remain unverified.

7. **Pull request 3 (re-measured this pass).** `state=OPEN`, head
   `301d52737fe486511486e248c38d9c83208275b2`, created `2026-12-09T07:15:26Z` ⇒ **open ~24.5 h**,
   1 file, +13/−1, 1 commit. `mergeable` and `mergeStateStatus` both returned **UNKNOWN** on this
   read (GitHub's lazy compute window; passes 43–46 read `MERGEABLE`/`CLEAN` on the same
   `updatedAt` — not evidence of a conflict). Its own check is `SUCCESS` (`gate (tests/gate.sh —
   live DuckBrain/JEV arms skipped)`, `COMPLETED`) — branch evidence, not green candidate CI. Its
   title still says "clears the 22-run gate red", a stale tally inside the PR text (observation,
   not a gate). PR #2 (`AUG-204`, created 2026-11-27T03:12:02Z) is also open and is not a release
   blocker.

   **Still the shortest path to a cut:** the sole remedy for the 76-run red is green on its own
   check, and nothing mechanical holds it — only an unlanded merge does. That sits outside this
   satellite's boundary (product-side landing, owned by the auger foreman with QA-AUGER-23 holding
   the fix).

8. **CI credential scope (re-probed this pass).** `gh secret list --repo coding-hermes/auger`
   returned 0 lines; the workflow supplies the DuckBrain URL and the CI flag but no token — exactly
   the `SystemExit: no DuckBrain token` arm. Repository scope was measured; **organization and
   environment secret scopes were not inspected ⇒ absence there is UNVERIFIED.**

9. **Board records (read this pass).** Nonterminal census over `tasks.jsonl`: **29 pending,
   2 blocked, 1 review**, 314 complete, 4 done — unchanged from passes 38–46. Max numeric event id
   at read time: **932** (pass 46 consumed 930/931/932). Contention census: quiet — no runner owns
   the checkout, the newest wave manifest names no worktree.

10. **Deployed-binary staleness — UNVERIFIED.** `command -v auger` → not found (rc 1). This
    limited probe does not establish whether an installation or running deployment exists
    elsewhere, nor its freshness.

11. **Row-criteria hygiene observation (not rewritten).** RELEASE-019's `acceptance_criteria` still
    name the pass-32 candidate `0fcbdf66…` rather than the current tree. Because the product-path
    delta from that SHA to this tip is 0, the criteria remain satisfiable-equivalent, so this
    verify-only pass did not rewrite them — rewriting a criterion to match a newer tree is exactly
    the move that lets a stale gate go green unearned. Flagged for the row's owner if a rebind is
    wanted.

## Blocker order (as the driver's own preflight orders it)

1. **step 5 (gates)** — hosted CI is red at the tip (run `48493075904`, tally 76); PR #3 is the
   proposed remedy, green on its own check, open ~24.5 h; the local full gate and the package
   build remain unverified;
2. **step 1 (preflight / clean tree at the published tip)** — true at measurement; this pass
   commits its own carriers, so the next fire sees a clean tree.

Conditional cut authorization is already satisfied by this lane's standing instruction; it is not
an unmet blocker and is deliberately not listed as one.

Carrier-landing risk is owned by **RELEASE-023** (P2, pending): the mechanism is a **duration**
class (246.0 s – 874.6 s on board-JSONL staged sets against ~56–59 s on markdown sets), not a
hang. This pass adds its own pair to the series:

| pass | carrier | staged set | wall |
|---|---|---|---|
| 44 | `1f5f7d7` evidence | one markdown file, +220 lines | 54.4 s (recorded pass 44, event `925`) |
| 44 | `13429b8` board | board JSONL, +4/−1 | 184.989 s (measured pass 44, recorded pass 45) |
| 45 | `e5f0de2` evidence | one markdown file, +235 lines | 58 s (pass-45 ledger attributes) |
| 45 | `ccabaab` board | board JSONL, +4/−1 | 301 s (pass-45 ledger attributes) |
| 46 | `ed91e8a` evidence | one markdown file, +229 lines | 58.98 s (pass-46 ledger) |
| 46 | `3f88d00` board | board JSONL, +4/−1 | 290.97 s (pass-46 ledger) |
| 47 | this artifact | one markdown file | measured at commit; reported in delivery |
| 47 | pass-47 board carrier | board JSONL | measured at commit; reported in delivery |

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): pass 46 minted
  `…/2026-12-10/auger-releng-2026-12-10-06-50-18` (`pass: 46`, candidate `ccabaab`) plus a
  `-correction` sibling. `grep -c 'auger-releng-2026-12-10-07-37-26'` over that partition returns
  **0** ⇒ first fire of this tick. No carrier commit names this tick id either
  (`git log --format=%h%x09%ad%x09%s --date=iso --grep=2026-12-10` — the newest is `3f88d00` at
  `2026-12-10 07:02:59Z`, 34 min before this tick's mint, and it is pass 46's board carrier).
- This pass is therefore the **first full pass after 46**: ordinal **pass 47**.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner; QA-AUGER-23
  holds the fix).
- Did not re-run the release driver's preflight (byte-identical files in a 0-path delta), the full
  local gate (it is exactly the red arm; the hosted exact-SHA run is the receipt), or the dogfood
  battery (a QA-lane artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit).
- Did not inspect organisation- or environment-scope CI secrets (unverified, stated as such).
- Did not re-read the five anchor GitReins verdicts (carried by tree identity; labelled).
- Did not rewrite RELEASE-019's stale acceptance criteria (see reading 11).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23
  with PR #3 already written and green on its own check; the merge is outside the satellite
  boundary, and RELEASE-023 owns the carrier mechanism. Dispatching would duplicate pending rows.

## Mutations in this pass (in order, planned at draft time)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — `RELEASE-019` title/note refreshed for pass 47 with `detail.metadata`
   rewritten to pass-47 values; AUG-225 audit event (tally 74 → 76, red of record `48493075904`);
   RELEASE-023 audit event (pass-46 pair 58.98 s / 290.97 s plus this pass's two carriers);
   `ci_result` re-asserted RED.
3. **Ledger record** — namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-07-37-26`, domain `event`.
4. **Delivery** — the api_server tick reply is the delivery; refusals, if any, are named in the
   reply rather than claimed as landed.
