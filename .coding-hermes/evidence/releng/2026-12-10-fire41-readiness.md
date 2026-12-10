# auger releng readiness — pass 41 (tick auger-releng-2026-12-10-01-58-24)

Measured by tick `auger-releng-2026-12-10-01-58-24` (releng satellite, verify-only).
Measurement window: approximately `2026-12-10T01:58:30Z` → `2026-12-10T02:10:00Z` (UTC).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree certified by passes
22/24/26/27/29/32/33/34/35/36/37/38/39/40: product-path delta **0** from the last product anchor
`d53b4a0`. The exact-SHA hosted gate is **RED** on the **59th** consecutive failure of the same
one-test-pair arm across product-identical trees — two further failing push runs since pass 40,
each read from its own job log. The single landed remedy remains PR #3, still open and unmerged
at ~18.8 h.

This pass re-censuses the release range (fresh run, 705 non-merge commits — corrects the carried
683, see gate reading 3), lands the predecessor fire's **stranded staged board write** (pass 40's
`RELEASE-019` metadata rewrite and its two events sat staged and uncommitted at tick start; the
artifact recorded a 180 s hook timeout and a six-minute retry with no verdict), and carries every
tree-bound measurement by identity.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`, single remote `origin`) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `ref: refs/heads/main`) |
| Candidate / tip | `400574c6d8bf74e1a7bc8ef2adf33496fc6baa46`; `git rev-list --left-right --count origin/main...HEAD` → `0 0` after fetch |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33), `829b4d0` (34), `4dee8a0` (35), `ddd93bc` (36), `7085b00` (37), `dced7eb` (38), `e80770e` (39), `0194701` (40) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 HEAD -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)releng' ':(exclude)reports'` printed nothing (exit 0) |
| Tip advance since pass 40's candidate | `0194701` → `400574c`, two commits, both evidence-only: `a755854` (the pass-40 artifact) and `400574c` (its boundary correction). Raw changed-path set is exactly `.coding-hermes/evidence/releng/2026-12-10-fire40-readiness.md` |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; exact-ref probe `git ls-remote --tags origin refs/tags/v0.4.0` printed nothing (exit 0) ⇒ absent. Forge releases: `v0.3.0` (2026-10-22T22:27:48Z, Latest) and `auger v0.2.0` (2026-09-30T21:47:14Z). No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`); `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`); `CHANGELOG.md` `## Unreleased` carries **8** top-level bullets across 44 non-blank (wrapped) lines |
| Release tooling | `scripts/release.sh` (nine ordered steps: preflight, bump, changelog, openapi, gates, build, sha256, commit+tag, push+release; `--dry-run` runs read-only preflight only) + `docs/RELEASE.md`; both inside the 0-path product delta ⇒ unchanged since the last PASS reading |
| Tag-trigger surface | `.github/workflows/ci.yml` `on.push` carries `branches: [main]` **and** `tags: ['v*']` (line 29, added by `88916d2` "ci: add tag trigger for v* releases (RELEASE-015)"). A cut therefore produces its own tag-run; post-cut verification is a real receipt, not an inherited main-push receipt. |
| Contention | `contention-census.sh /home/kara/auger` → cwd owners listed pid 269482 and 269485–269489, all my own census shell/helper processes (each re-probed: **gone**); `runner matches naming the checkout: (none)`. Newest wave manifest `auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ checkout quiet |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `400574c6d8bf74e1a7bc8ef2adf33496fc6baa46` returns exactly one check-run: id `148825735679`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `completed`,
   `conclusion=failure`, started `2026-12-10T01:43:03Z`, completed `01:45:29Z`; workflow run
   **`48450664063`** (`push`, created `2026-12-10T01:43:00Z`). Jobs API: one job, one failing
   step, `run the gate (tests/gate.sh)`. Its log's closing counters:

   ```
   FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: ...
   FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...
   2 failed, 779 passed, 231 skipped in 125.92s (0:02:05)
   ```

   Byte-identical counters and test identities to the prior 57 ⇒ **same arm, no new product
   finding**. Wall clock moved; nothing else did.

2. **FLAKY-ARM TALLY: 57 → 59.** Basis: the 57 is carried from pass 40 (56 from 39… 45 at 35).
   This pass independently re-measured **two** further failing push runs, both on
   product-identical trees (each touches only `.coding-hermes/evidence/releng/`), each read from
   its own job log:

   | run | head | created | job | step | counters |
   |---|---|---|---|---|---|
   | `48450094489` | `a755854` | 2026-12-10T01:38:47Z | `148823803223` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 137.80s` |
   | `48450664063` | `400574c` | 2026-12-10T01:43:00Z | `148825735679` | `run the gate (tests/gate.sh)` | `2 failed, 779 passed, 231 skipped in 125.92s` |

   Red of record for this tip: **`48450664063`**. The 20-run list window is **20 failure / 0
   success** (`gh run list --json conclusion` → `[{failure: 20}]`), every entry a `push` event on
   the single `ci` workflow. 59 consecutive one-arm failures across product-identical trees with
   one unchanged, unmerged remedy.

3. **Semver census — RE-RUN at this tip; a carried number was corrected.** The previous passes
   carried **683** non-merge commits, measured at `9aa962c` (pass 32). A fresh run at
   `a0e17ab..HEAD` now prints **705**:

   ```
   non_merge_total=705
     feat=36  fix=74  chore=124  docs=30  test=16  ci=5
     other_conventional=403  non_conventional=17
     sum_check=705 (must equal 705)
   breaking_subjects=0 []   breaking_footers=0 []   bump_rule=minor
   ```

   The +22 is reconciled, not drifting product: `git rev-list --no-merges --count 9aa962c..HEAD`
   = **22**, and `git log 9aa962c..HEAD -- . ':(exclude).coding-hermes' ':(exclude)releng'
   ':(exclude)reports'` returns **0 commits**. The census classifies by SUBJECT, so the 22 split as
   +20 `other_conventional` (board 288→299, evidence 16→25) and +2 `docs`-subject **bookkeeping**
   carriers — one is `400574c` "docs(releng): correct pass40 evidence boundaries", which touches no
   `docs/` path (`git log 9aa962c..HEAD -- docs/` is empty). Reproducibility check: re-running the
   census at `9aa962c` prints the carried 683 exactly, so the earlier number was right for its own
   tip and wrong only as a *current-tip* figure.

   Bump: **v0.4.0 (MINOR)** — 36 `feat` + 74 `fix` in the range, zero breaking markers. No major
   confirmation is requested. Absence of breaking markers is not proof of API compatibility; the
   structural review stays with the cut owner.

4. **GitReins — no candidate verdict; five failed verdicts at the tree-identical product anchor
   (store re-measured).** Positive control: `refs/gitreins/history` holds **355** `verdict.json`
   paths (unchanged from passes 36–40).
   - Exact-candidate leg: `git grep -q '400574c6d8bf74e1a7bc8ef2adf33496fc6baa46'
     refs/gitreins/history -- '*/verdict.json'` → **rc 1** on a proven non-empty store ⇒ absence
     at this candidate is measured.
   - Product-anchor leg: `git grep -l 'd53b4a0444c6922f17fa5f7bb59cd060dac4790a'` → **5** history
     dirs (`2337c3e2`, `28cc7853`, `39692bf7`, `97437be2`, `ade0b42e`), all read `passed=false`
     by pass 39; store unchanged, reading carried. Since `d53b4a0` and this candidate are
     product-path identical, these are **BOUND-VIA-TREE**, task-scoped verdicts — not release-gate
     evidence — and every one failed. Gate state: **OPEN, measured negative at the anchor**.

5. **Dogfood — STALE, unbound (re-measured this pass).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`; its two tree fields disagree by
   design (`00-identity.txt` repo HEAD `790f663`; `install-coverage.txt` graded tree `263cdeb`).
   Measured against this candidate with the battery's own product set (`auger.py tests/ scripts/
   pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md skills/`), **8** paths diverge
   from `263cdeb` and the same **8** from `790f663`:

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

   Pass 36 reported 6 paths from a narrower set; this pass names the paths, so the count is an
   artifact of the set, not a product move (the tree itself is unchanged since pass 36). Candidate
   coverage **UNVERIFIED**. No dogfood was re-run (QA-lane artifact). **QA-AUGER-26** (P2, pending)
   continues to record that the auger-qa battery cannot launch from an api_server session.

6. **Repository release driver, read-only preflight — CARRIED PASS (not re-run).** Pass 39 measured
   it at `e80770e` in an isolated linked worktree on scratch branch `releng/readiness-p39` with the
   repo venv on `PATH`: exit **0**, `tree: clean at e80770e`, `tag: v0.4.0 is free`,
   `auger.py: AUGER_VERSION 0.3 -> 0.4.0`, `CHANGELOG.md: '## Unreleased' -> '## v0.4.0'`,
   `DRY RUN — no file was changed`. `scripts/release.sh` and `docs/RELEASE.md` both sit inside the
   0-path product delta, so a re-invocation would execute identical bytes against an identical tree.
   **Standing reporting defect (product edit, deferred in a verify-only pass):** the "44 bullet(s)"
   line is a non-blank **line** count; the section carries **8** bullets across 44 wrapped lines.
   Step 5's full local gate was not executed; hosted CI fails the same arm, so the local outcome and
   the package build remain unverified.

7. **Pull request 3 (re-measured).** `state=OPEN`, `mergeable=MERGEABLE`,
   `mergeStateStatus=CLEAN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2`, created `2026-12-09T07:15:26Z`, `mergedAt=null`,
   `updatedAt=2026-12-09T07:15:26Z` ⇒ **open ~18.8 h**. PR #2 (`chd-fulltext-dogfood-feedback`,
   AUG-204, created 2026-11-27) is also open and is not a release blocker.

8. **CI credential scope (restated, unchanged).** `gh secret list --repo coding-hermes/auger`
   returns 0 lines (0 repository secrets); the workflow supplies `DUCKBRAIN_URL`/`AUGER_CI=1` but no
   token — exactly the `SystemExit: no DuckBrain token` arm. Repository scope measured;
   **organization and environment secret scopes were not inspected ⇒ absence there is UNVERIFIED.**

9. **Board records.** `boardctl -C <stand-in> validate` → `RESULT: OK (214 warning(s))`; warnings are
   legacy shapes (id-less legacy event lines, benign legacy duplicate event id `1`). Nonterminal
   census over `tasks.jsonl`: **29 pending, 2 blocked, 1 review**, 314 complete, 4 done — unchanged
   from passes 38–40. Max numeric event id at read time: **913**.

   New this pass: at tick start the working tree carried **staged, uncommitted** board changes —
   `RELEASE-019`'s metadata rewritten to pass-40 values plus events `912` (task_updated) and `913`
   (AUG-225 tally 57). Pass 40's own ledger record explains it: the pre-commit hook timed out after
   180 s, a retry ran past six minutes with no verdict, HEAD stayed `400574c`, and only the evidence
   artifact landed. This pass lands that stranded write and discloses it here.

10. **Deployed-binary staleness — UNVERIFIED.** `command -v auger` → not found (rc 1);
    `/usr/local/bin/auger` absent. This limited probe does not establish whether an installation or
    running deployment exists elsewhere, nor its freshness. Pass 40's ledger record also built a
    0.3 wheel and sdist in scratch with installation unverified; that claim is carried as written,
    not re-measured.

11. **Correction — the carrier guard is duration-bound, not wedged (added 02:12Z).** This pass's own
    board carrier (**`b7c610e`**, events `912`–`916` plus the `RELEASE-019` rewrite) ran the
    pre-commit guard to a **verdict**, unaided, with no bypass:

    ```
    overall: PASS (DEGRADED — skipped checks)
    [PASS] secrets  passed=true  wall=0.3s
    [PASS] tests (full)  passed=true  exit_code=0  wall=246.0s
    ```

    plus `gate prerequisite preflight: PASS` and the AUG-081/130/189/191 arms PASS; guard log
    `.gitreins/logs/guard-20261210T021106.594209Z.log`; end to end about **4.7 minutes**.

    A second board-JSONL carrier in the same pass (**`e7bba87`**, event `917` + the metadata rebind)
    measured the same class again, wider: `tests (full) PASS wall=874.6s` (guard log
    `guard-20261210T022924.938045Z.log`, ~14.5 min end to end, load ~6). Markdown-only carriers in
    the same pass measured `tests (full)` at 56.4 s (`guard-20261210T020451.072925Z.log`) and 59.4 s
    (`guard-20261210T021424.362558Z.log`). So the arm is **staged-set dependent and load-sensitive**:
    a markdown staged set takes the doc fast path in about a minute, while a `.coding-hermes/` JSONL
    staged set runs the whole gate for **4–15 minutes** — the full measured spread, 246.0 s to
    874.6 s on identical board-only content.

    So the mechanism named on RELEASE-023 is a **duration** class, not a hang: a board-JSONL staged
    set runs the full tests arm, which alone costs 246.0–874.6 s — longer than a 180 s caller budget,
    which is exactly how pass 40 lost its carrier and why pass 38 bypassed. The gate is green; the
    carrier path needs a caller timeout above ~15 min or a bookkeeping fast path. Event `917` records
    this refinement and supersedes event `916`'s "hang class" wording; gate reading 9's final sentence
    is corrected by it.

## Blocker order (as the driver's own preflight orders it)

1. **step 5 (gates)** — hosted CI is red at the tip (run `48450664063`, tally 59); PR #3 is the
   proposed remedy; the local full gate and the package build remain unverified;
2. **step 1 (preflight / clean tree at the published tip)** — true at measurement; this pass
   commits its own carriers, so the next fire sees a clean tree.

Conditional cut authorization is already satisfied by this lane's standing instruction; it is not
an unmet blocker and is deliberately not listed as one.

Carrier-landing risk is no longer hypothetical on **RELEASE-023** (P2, pending): pass 39 measured
the doc-only fast path (tests SKIPPED, 58.7 s), pass 38 needed a disclosed bypass for a board-JSONL
carrier, and pass 40 **lost its entire board carrier** to the hang class. That row owns the
mechanism; this pass appends the measurement instead of duplicating the row.

## Lineage and ordinal

- Ledger family `/project/auger/releases/` enumerated on disk
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`): newest keys are
  `…/2026-12-10/auger-releng-2026-12-10-01-32-27` and its `-followup`; **no** key carries
  `01-58-24`, and `git log -8 --format='%h %s%n%b' | grep 01-58-24` finds no commit ⇒ **first fire
  of this tick**; ordinal **pass 41**.
- Pass 40 minted its record and a `-followup` key (not a `-delivery` key); its delivery message id
  (chat -1003310984808, message 276393) is recorded on that key with thread placement unverified.
  No lineage gap found.
- Nothing in this pass re-litigates pass 40's evidence carriers (`a755854`, `400574c`) or the event
  ids they consumed (909–913).

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not re-run the release driver's preflight (unchanged file, identical tree), the full local
  gate (it is exactly the red arm; the hosted exact-SHA run is the receipt), or the dogfood battery
  (a QA-lane artifact; QA-AUGER-26 tracks its blocker).
- Did not "fix" the driver's bullet/line label in `scripts/release.sh` (a product edit).
- Spent **0 of 2** WAVE_BUDGET slots: the only attributable red is owned by QA-AUGER-23 with PR #3
  already written, the merge is outside the satellite boundary, and RELEASE-023 owns the guard-hang
  mechanism. Dispatching there would duplicate pending rows.

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed on its own commit (pathspec named).
2. **Board carrier** — **landed as `b7c610e`**: `RELEASE-019` title/note refreshed for pass 41 with
   `detail.metadata` rewritten to pass-41 values; AUG-225 audit event `915` (tally 57 → 59);
   RELEASE-023 audit event `916` (pass-40 lost carrier); event `914` emitted by the board writer;
   `RELEASE-019` `ci_result` re-asserted RED. Pass 40's stranded staged row and events `912`/`913`
   ride in the same carrier, disclosed. Follow-up carrier (this one): event `917` correcting the
   mechanism wording to duration-bound, plus the `detail.metadata` rebind to this artifact's digest.
3. **Ledger record** — planned: namespace `auger`, key
   `/project/auger/releases/2026-12-10/auger-releng-2026-12-10-01-58-24`, domain `event`, plus a
   delivery key after delivery.
4. **Delivery** — planned: `telegram:-1003310984808:118900`.
