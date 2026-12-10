# auger releng readiness — pass 42 (tick auger-releng-2026-12-10-02-56-34)

Measured by tick `auger-releng-2026-12-10-02-56-34` (releng satellite, verify-only).
Measurement window: approximately `2026-12-10T02:57Z` → `2026-12-10T03:10Z` (UTC).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree certified by passes
22/24/26/27/29/32/33/34/35/36/37/38/39/40/41: product-path delta **0** from the last product
anchor `d53b4a0`. The exact-SHA hosted gate is **RED** on the **65th** consecutive failure of the
same one-test-pair arm across product-identical trees — **six** further failing push runs since
pass 41, each read from its own job log. The single landed remedy remains PR #3, still open and
unmerged at ~19.7 h.

This pass re-censuses the release range at the current tip (711 non-merge, reconciled +6 from the
705 pass 41 measured), re-measures the release surface, the GitReins absence, the dogfood binding
and the deployed-binary probe, and carries every tree-bound measurement by identity. No new
product finding: the failing counters are byte-identical to the prior 59.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `ref: refs/heads/main`) |
| Candidate / tip | `7ae270bfe1ca62c66c77a27e6a77f34accd961b2`; `git rev-list --left-right --count origin/main...HEAD` → `0 0` after `git fetch --no-tags origin main` (rc 0) |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33), `829b4d0` (34), `4dee8a0` (35), `ddd93bc` (36), `7085b00` (37), `dced7eb` (38), `e80770e` (39), `0194701` (40), `400574c` (41) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 HEAD -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Tip advance since pass 41's candidate | `400574c` → `7ae270b`, **six** commits, every one bookkeeping: `ae98c92` (evidence artifact), `b7c610e` (board), `0584b2a` (evidence correction), `e7bba87` (board), `7d1c960` (evidence), `7ae270b` (board metadata rebind). `git show --stat` on each names only `.coding-hermes/evidence/releng/` or `.coding-hermes/board/{tasks,events}.jsonl`. |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; exact-ref probe `git ls-remote --tags origin refs/tags/v0.4.0` printed nothing (exit 0) ⇒ absent. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, Latest) and `auger v0.2.0` (2026-09-30T21:47:14Z). No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md:19` `## Unreleased` carries **8** top-level bullets across 44 non-blank (wrapped) lines |
| Release tooling | `scripts/release.sh` (nine ordered steps: preflight, bump, changelog, openapi, gates, build, sha256, commit+tag, push+release; `--dry-run` runs read-only preflight only) + `docs/RELEASE.md`; both inside the 0-path product delta ⇒ unchanged since the last PASS reading |
| Tag-trigger surface | `.github/workflows/ci.yml` `on.push` carries `branches: [main]` **and** `tags: ['v*']` (line 29, `88916d2`). A cut therefore produces its own tag-run; post-cut verification is a real receipt, not an inherited main-push receipt. |
| Contention | `contention-census.sh /home/kara/auger` → cwd owners listed pids 1247801/2/3/5/6/7, all my own census shell/helper processes (each re-probed at `/proc/<pid>`: **gone**); `runner matches naming the checkout: (none)`. Newest wave manifest `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ checkout quiet |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `7ae270bfe1ca62c66c77a27e6a77f34accd961b2` returns exactly one check-run: id `148856895984`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `completed`,
   `conclusion=failure`, started `2026-12-10T02:51:02Z`, completed `02:53:07Z`; workflow run
   **`48459769336`** (`push`, created `2026-12-10T02:50:59Z`). Jobs API: one job, one failing
   step, `run the gate (tests/gate.sh)`; three later steps `skipped` (`docs-check`,
   `live arms skipped`, `run the live arms too`). Its log's closing counters:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: ...
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...
   2 failed, 779 passed, 231 skipped in 109.42s (0:01:49)
   ```

   Byte-identical counters and test identities to the prior 64 ⇒ **same arm, no new product
   finding**. Wall clock moved; nothing else did.

2. **FLAKY-ARM TALLY: 59 → 65.** Basis: the 59 is carried from pass 41 (57 from 40, 55 at 39).
   This pass independently re-measured **six** further failing push runs, each on a
   product-identical tree (each touches only `.coding-hermes/`), each read from its own job log:

   | run | head | created | job | counters |
   |---|---|---|---|---|
   | `48453616031` | `ae98c92` | 2026-12-10T02:04:59Z | `148835802521` | `2 failed, 779 passed, 231 skipped in 117.81s` |
   | `48454553903` | `b7c610e` | 2026-12-10T02:12:06Z | `148839064250` | `2 failed, 779 passed, 231 skipped in 117.85s` |
   | `48454875511` | `0584b2a` | 2026-12-10T02:14:30Z | `148840201835` | `2 failed, 779 passed, 231 skipped in 121.30s` |
   | `48457242632` | `e7bba87` | 2026-12-10T02:32:06Z | `148848332642` | `2 failed, 779 passed, 231 skipped in 108.81s` |
   | `48457455183` | `7d1c960` | 2026-12-10T02:33:40Z | `148849058335` | `2 failed, 779 passed, 231 skipped in 119.08s` |
   | `48459769336` | `7ae270b` | 2026-12-10T02:50:59Z | `148856895984` | `2 failed, 779 passed, 231 skipped in 109.42s` |

   Red of record for this tip: **`48459769336`**. The 20-run list window is **20 failure / 0
   success** (`gh run list --json conclusion`), every entry a `push` event on the single `ci`
   workflow. 65 consecutive one-arm failures across product-identical trees with one unchanged,
   unmerged remedy — escalation-grade for AUG-225, restated on the row this pass because the tally
   MOVED.

3. **Semver census — RE-RUN at this tip; reconciled to the carried 705.** A fresh run at
   `a0e17ab..HEAD` prints **711**:

   ```
   non_merge_total=711
     feat=36  fix=74  chore=124  docs=32  test=16  ci=5
     other_conventional=407  non_conventional=17
     sum_check=711 (must equal 711)
     breaking_subjects=0 []   breaking_footers=0 []   bump_rule=minor
   ```

   The +6 since pass 41's 705 is reconciled, not drifting product: `git rev-list --no-merges
   --count 400574c..HEAD` = **6**, all six bookkeeping (table above), and the product-path diff
   over the same range is **0 paths**. The census classifies by SUBJECT, so the six split as
   +2 `docs` (the `docs(releng)` evidence carriers `0584b2a`, `7d1c960` — neither touches a
   `docs/` path) and +4 `other_conventional` (three `board(auger)` + one `evidence(releng)`).
   Unrecognized-type counters moved the same way: `board` 299→302, `evidence` 25→26.

   Bump: **v0.4.0 (MINOR)** — 36 `feat` + 74 `fix` in the range, zero breaking markers, unchanged
   from passes 41/40. No major confirmation is requested. Absence of breaking markers is not proof
   of API compatibility; the structural review stays with the cut owner.

4. **GitReins — no candidate verdict; five failed verdicts at the tree-identical product anchor
   (store re-measured).** Positive control: `git ls-tree -r --name-only refs/gitreins/history |
   grep -c verdict.json` → **355** (unchanged since pass 36).
   - Exact-candidate leg: `git grep -q '7ae270bfe1ca62c66c77a27e6a77f34accd961b2'
     refs/gitreins/history -- '*/verdict.json'` → **rc 1** on the proven non-empty store ⇒ absence
     at this candidate is measured, not an unfinished search.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'` → the same **5**
     history dirs (`2337c3e2`, `28cc7853`, `39692bf7`, `97437be2`, `ade0b42e`), all read
     `passed=false` by pass 39; store unchanged, reading carried. Since `d53b4a0` and this
     candidate are product-path identical, these are **BOUND-VIA-TREE**, task-scoped verdicts — not
     release-gate evidence — and every one failed. Gate state: **OPEN, measured negative at the
     anchor**.

5. **Dogfood — STALE, unbound (re-measured this pass).** Newest battery is still
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/` (unchanged; the two newer-looking
   directories on the tree are older batteries, 2026-11-23 and 2026-11-29). Its two tree fields
   disagree by design (`00-identity.txt` repo HEAD `790f663`; `install-coverage.txt` graded tree
   `263cdeb`). Measured against this candidate with the battery's own product set (`auger.py
   tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`), **8**
   paths diverge from `263cdeb`:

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

   Same 8 paths as pass 41 (the tree has not moved since pass 36). Candidate coverage
   **UNVERIFIED**. No dogfood was re-run (QA-lane artifact). **QA-AUGER-26** (P2, pending) still
   records that the auger-qa battery cannot launch from an api_server session.

6. **Repository release driver, read-only preflight — CARRIED PASS (not re-run).** Pass 39 measured
   it at `e80770e` in an isolated linked worktree on scratch branch `releng/readiness-p39` with the
   repo venv on `PATH`: exit **0**, `tree: clean at e80770e`, `tag: v0.4.0 is free`,
   `auger.py: AUGER_VERSION 0.3 -> 0.4.0`, `CHANGELOG.md: '## Unreleased' -> '## v0.4.0'`,
   `DRY RUN — no file was changed`. `scripts/release.sh` and `docs/RELEASE.md` both sit inside the
   0-path product delta, so a re-invocation would execute identical bytes against an identical tree.
   **Standing reporting defect (product edit, deferred in a verify-only pass):** the "44 bullet(s)"
   line is a non-blank **line** count; the section carries **8** bullets across 44 wrapped lines
   (re-confirmed this pass: `awk` over `## Unreleased` → 8, lines 19–65). Step 5's full local gate
   was not executed; hosted CI fails the same arm, so the local outcome and the package build
   remain unverified.

7. **Pull request 3 (re-measured twice).** `state=OPEN`, head
   `releng/qa-auger-23-salvage @ 301d52737fe486511486e248c38d9c83208275b2`, created
   `2026-12-09T07:15:26Z`, `mergedAt=null`, `updatedAt=2026-12-09T07:15:26Z` ⇒ **open ~19.7 h**.
   First probe returned `mergeable=UNKNOWN`/`mergeStateStatus=UNKNOWN` — GitHub had not yet
   computed merge state for the query, which is not evidence of a conflict; the immediate re-probe
   answered **`MERGEABLE`/`CLEAN`**, matching pass 41. Its green checks are `pull_request`-event
   branch evidence, not green candidate CI. PR #2 (`chd-fulltext-dogfood-feedback`, AUG-204,
   created 2026-11-27) is also open and is not a release blocker.

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns 0 lines (0 repository secrets); the workflow supplies `DUCKBRAIN_URL`/`AUGER_CI=1` but no
   token — exactly the `SystemExit: no DuckBrain token` arm. Repository scope measured;
   **organization and environment secret scopes were not inspected ⇒ absence there is UNVERIFIED.**

9. **Board records.** `boardctl -C <stand-in> validate` → `RESULT: OK (214 warning(s))`; warnings are
   legacy shapes (id-less legacy event lines, benign legacy duplicate event id `1`). Nonterminal
   census over `tasks.jsonl`: **29 pending, 2 blocked, 1 review**, 314 complete, 4 done — unchanged
   from passes 38–41. Max numeric event id at read time: **917**. Working tree clean at tick start
   (`git status --porcelain` empty), no `.git/index.lock` — pass 41's stranded-staged condition did
   not recur.

10. **Deployed-binary staleness — UNVERIFIED.** `command -v auger` → not found (rc 1);
    `/usr/local/bin/auger` absent. This limited probe does not establish whether an installation or
    running deployment exists elsewhere, nor its freshness.

## Blocker order (as the driver's own preflight orders it)

1. **step 5 (gates)** — hosted CI is red at the tip (run `48459769336`, tally 65); PR #3 is the
   proposed remedy, open 19.7 h; the local full gate and the package build remain unverified;
2. **step 1 (preflight / clean tree at the published tip)** — true at measurement; this pass commits
   its own carriers, so the next fire sees a clean tree.

Conditional cut authorization is already satisfied by this lane's standing instruction; it is not
an unmet blocker and is deliberately not listed as one.

Carrier-landing risk is owned by **RELEASE-023** (P2, pending): the mechanism is now measured as a
**duration** class (246.0 s – 874.6 s on board-JSONL staged sets against ~56–59 s on markdown
sets), not a hang. This pass appends its own carrier-measured duration rather than duplicating the
row; see the carrier note below.

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`, mtime 02:54Z): newest keys are
  `…/2026-12-10/auger-releng-2026-12-10-01-58-24` and its `-delivery`; **no** key carries
  `02-56-34`, and `git log -8 --format='%h %s%n%b' | grep -c 02-56-34` → **0** ⇒ **first fire of
  this tick**; ordinal **pass 42**.
- Pass 41 minted both its record and its delivery key; no lineage gap found.
- Nothing in this pass re-litigates pass 41's evidence carriers (`ae98c92`, `0584b2a`, `7d1c960`)
  or the board carriers (`b7c610e`, `e7bba87`, `7ae270b`) or the event ids they consumed (914–917).

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner; QA-AUGER-23
  holds the fix).
- Did not re-run the release driver's preflight (unchanged file, identical tree), the full local
  gate (it is exactly the red arm; the hosted exact-SHA run is the receipt), or the dogfood battery
  (a QA-lane artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by pending QA-AUGER-23
  with PR #3 already written, the merge is outside the satellite boundary, and RELEASE-023 owns the
  carrier mechanism. Dispatching there would duplicate pending rows.

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — planned: `RELEASE-019` title/note refreshed for pass 42 with
   `detail.metadata` rewritten to pass-42 values; AUG-225 audit event (tally 59 → 65); RELEASE-023
   audit event (this pass's carrier duration); `RELEASE-019` `ci_result` re-asserted RED.
3. **Ledger record** — planned: namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-02-56-34`, domain `event`, plus a
   delivery key after delivery.
4. **Delivery** — planned: `telegram:-1003310984808:118900`.
