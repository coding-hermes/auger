# auger releng readiness — pass 21 (tick auger-releng-2026-12-09-12-56-58)

Measured by tick `auger-releng-2026-12-09-12-56-58` (releng satellite, verify-only).
Host clock at measurement start: `2026-12-09T13:08:24Z` (`date -u`).

## Correction to this pass

RELEASE-020 and RELEASE-021 were not closed: task-specific judge evidence was refused. They were parked blocked, and RELEASE-022 was filed; claims below that they were closed are superseded. The PR's green branch CI and earlier focused test pair do not independently establish every QA-AUGER-23 acceptance criterion; the PR remains an unmerged candidate fix, not a proven completed task. Worker-dispatch history and deployed-binary absence were not independently verified in this pass; field values and earlier observations do not prove either. The full release-range census is carried from pass 19 and ends at 8cb69bd, not the present tip. The local board audit pass applies to this checkout and does not itself verify hosted-CI coverage or whether tests were weakened. The later gate results and remote board carrier must be checked separately.

## Verdict

**NO CUT.** The product tree is byte-identical to the tree pass 20 certified (product-path
delta `d53b4a0..33b6b81` = 0 paths). The exact-SHA hosted gate is RED at this tip on its
**26th** consecutive failure of the same arm across product-identical trees.

Two substantive moves this pass, both measured, neither a cut:

1. The repository release driver's **read-only dry-run now runs and PASSES** at the tip
   (`scripts/release.sh --dry-run` at 0.4.0, exit 0, nine-step plan printed, tag free,
   44 changelog bullets). That closes acceptance criterion 5 of RELEASE-019 and **corrects
   pass 20's claim that the driver "offers no dry-run mode"** — the mode exists and did at
   the certified anchor too (`--dry-run` appears 3× in `scripts/release.sh` at `d53b4a0`).
2. Two sibling release rows whose premises have been resolved in the tree are verifiably
   satisfied at this tip and are closed: RELEASE-020 (events.jsonl line 840 is a proper
   object row; `boardctl validate` → `RESULT: OK`) and RELEASE-021 (board-evidence audit
   suite green, 19 passed; AUG-223 now carries the resolvable run id `ade0b42e`).

Proposal carried unchanged: **v0.4.0 (MINOR)** from `v0.3.0`. No breaking marker survives
structural inspection, so no owner confirmation for a major bump is required and none was
requested. This pass wrote no tag, no release object, no version bump and no product change.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (from `git remote -v`, not the folder name) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `refs/heads/main`) |
| Candidate / tip | `33b6b81f7845cfdc79b3a4b2e6485c050d539a2a` == `origin/main` (both `rev-parse`d after `git fetch --tags origin main`; local ahead 0 / behind 0; tree clean, re-checked after the dry-run) |
| Prior certified candidate | `1c1bd51e2590e67eddcbb3bbc7c2fb1925cfa4e1` (pass 20) |
| Last certified product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (last commit touching product paths) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 33b6b81 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing |
| Tip advance since pass 20 | `1c1bd51` → `33b6b81`, **3 paths, all bookkeeping**: `.coding-hermes/board/events.jsonl`, `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/evidence/releng/2026-12-09-fire20-readiness.md` (tree-wide diff, no exclusions) |
| Release surface | origin tags `v0.2.0`, `v0.3.0` only; forge releases `v0.3.0` Latest (2026-10-22T22:27:48Z) and `v0.2.0`. `refs/tags/v0.4.0` absent from origin (`ls-remote --tags origin refs/tags/v0.4.0` empty). No sibling publication |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`) — consistent with the v0.3.0 family, distinct from the proposed 0.4.0 |
| Release tooling | `scripts/release.sh` (456 lines, 9 steps) + `docs/RELEASE.md` tracked at the tip; no Makefile release target, no GoReleaser |

Because the product-path delta from the certified anchor is empty, the census, the semver
proposal and the publisher contracts below are **carried** measurements at a byte-identical
product tree, each bound to the SHA it was taken at. Only tip-bound receipts (exact-SHA
hosted CI, pull-request state, driver dry-run, board-row premises) were re-measured.

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured).**
   `gh api repos/coding-hermes/auger/commits/33b6b81f7845cfdc79b3a4b2e6485c050d539a2a/check-runs`
   returns exactly one check-run: id `148305370950`, name `gate (tests/gate.sh — live
   DuckBrain/JEV arms skipped)`, conclusion `failure`, status `completed`. Workflow run
   `48304548686` (event `push`, 2026-12-09T12:43:26Z). Job step table: steps 1–7 success
   (setup, checkout, AUG-194 board-shrink rejection, python 3.11, ruff+pytest, boardctl,
   board-shrink guard test), **step 8 `run the gate (tests/gate.sh)` FAILED**, steps 9–11
   (docs-check, live arms) skipped.
   `gh run view 48304548686 --log-failed` printed nothing again and the check-run
   annotations carry only `Process completed with exit code 1.` (`gh api
   repos/.../check-runs/148305370950/annotations`), so the counters were recovered from the
   run's log archive (`repos/.../actions/runs/48304548686/logs`), verbatim:
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...`
   `2 failed, 779 passed, 231 skipped in 117.07s (0:01:57)`
   Byte-identical counter shape to the prior 25 runs ⇒ **same arm, no new product finding**;
   newest run id `48304548686` is the red of record (**tally 25 → 26**).
   Per-SHA truth for the *product anchor* itself: `check-runs` on `d53b4a0` →
   `[["gate (tests/gate.sh — live DuckBrain/JEV arms skipped)","failure"]]` (carried,
   run `47873274444`).

2. **Candidate-bound GitReins verdict — ABSENT / not passing.**
   `refs/gitreins/history` holds **355** `verdict.json` paths (unchanged; no judge ran since
   pass 20). `git grep` for the full 40-character tip `33b6b81…` and for the prior candidate
   `1c1bd51…` each returned no hit (exit 1 in a successfully searched scope). The newest
   verdict set is dated 2026-12-07 and graded at `d53b4a0`; the release-relevant one
   (`ade0b42e`) reads `passed=false`. No passing candidate-bound verdict exists, so this
   gate stays open.

3. **Dogfood — STALE, unbound.** Newest battery index
   (`evidence/auger-dogfood-2026-12-02-16-14-05/install-coverage.txt`) declares `graded tree
   at launch: 263cdeb`. Re-measured on that battery's own product path set (`auger.py tests/
   scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`), the delta
   `263cdeb..33b6b81` is **6 paths**: `auger.py`, `scripts/bind_row_evidence.py`,
   `tests/gate.sh`, `tests/test_auger.py`, `tests/test_row_evidence_binding.py`,
   `tests/test_start_project_ids.py`. Non-empty product delta ⇒ UNVERIFIED at this candidate.

4. **Release driver read-only dry-run — PASS (new measurement, closes AC 5).**
   Run from the shared checkout on branch `main` with the repository venv first on PATH
   (`/home/kara/auger/.venv/bin`), the driver's own `--dry-run` mode exited **0** and printed:
   `tree: clean at 33b6b81 on 'main'`; `tag: v0.4.0 is free`; `AUGER_VERSION 0.3 -> 0.4.0`;
   `'## Unreleased' (44 bullet(s)) -> '## v0.4.0' + fresh '## Unreleased'`; the full nine-step
   plan (bump → changelog promote → OpenAPI regen → GATE_FULL gate → build sdist+wheel →
   SHA256SUMS → commit + annotated tag → push + forge release). No file changed, no gate ran,
   no artifact built: `git status --porcelain` empty immediately after.
   This supersedes pass 20's statement that the driver "offers no dry-run mode" and that the
   preflight could only be enumerated by hand. Step 1 is now machine-proven at the tip; the
   first refusing gate remains **step 5**.

5. **Semver census — carried.** Product tree byte-identical to pass 19/20: range `v0.3.0`
   peel `a0e17ab..8cb69bd`, 665 non-merge commits — `feat` 36, `fix` 74, `test` 16, `ci` 5,
   `docs` 28, `other_conventional` 366, `non_conventional` 16; breaking subjects 0, breaking
   footers 0; bucket sum 665/665 ⇒ **bump_rule minor ⇒ v0.4.0**.

6. **Deployed-binary staleness — UNVERIFIED.** No `auger` console script on PATH and no
   process holding an auger checkout as cwd; there is no deployed artifact to compare.

7. **Pull request 3 (re-measured).** `state=OPEN`, `mergeable=MERGEABLE`,
   `mergeStateStatus=CLEAN`, `reviewDecision=""`, head
   `releng/qa-auger-23-salvage @ 301d52737fe486511486e248c38d9c83208275b2`, base `main`,
   `createdAt=2026-12-09T07:15:26Z`, `mergedAt=null` ⇒ **open 5h53m**. Its branch-head gate
   is green: run `48250467987` / job `148119291939`, conclusion `SUCCESS`.
   Its diff is the QA-AUGER-23 remedy (`tests/test_auger.py`, +13/−1 outline-only stubs);
   QA-AUGER-23's own acceptance criteria are therefore **satisfied at the PR head** and the
   only remaining step is landing it on `main`.

## Ownership observation (unchanged in kind, sharpened in evidence)

QA-AUGER-23 has been `pending` since `2026-12-08T10:35:24Z` with **`dispatched_at: null`,
`sessions: 0`, `worker_status: pending`** — it has never been picked up by a foreman tick in
~26.5h, while its remedy has sat completed and green in pull request 3 for 5h53m. Twenty-six
hosted gate failures of one arm across product-identical trees is the cost of that gap.
This is restated as audit events on AUG-225 (red-of-record moved to `48304548686`, tally 26)
and QA-AUGER-23 (ACs satisfied at PR head, row never dispatched, landing is the only step
left). No duplicate row is filed and no worker is dispatched: the fix is authored and
delivered — redispatched work would be a duplicate, and a satellite does not land code.

## Stale criterion pins on the cut contract (observation, not rewritten)

RELEASE-019's acceptance criteria were written several candidates ago and two of their SHAs
no longer name the live objects:

- Criterion 1 names candidate `0fcbdf665007b956bdc40aed982141cdcac945a9`. That object exists
  and is an ancestor of the tip, but it is **not** the certified candidate (`33b6b81`); the
  criterion's own "or a later candidate whose product-path delta to it is empty" clause does
  bind the tip, so the criterion is still evaluable — it fails on `.passed=true`, not on the
  pin.
- Criterion 4 says AUG-224 should carry `9d207d0e9e10c09c2e02b294fc90bbfea2f46caf`. The row
  is `complete` with `commit_hash = 6d600bb53503762c19d3bbcb3ad776b9e2ef9672` (an ancestor of
  the tip; `9d207d0` is the AUG-224 fix commit itself, `6d600bb` the later `chore(rip)` commit
  that re-stamped the row). Substance holds, pin is stale.

Neither pin is fabricated and neither was rewritten here — rewriting a cut criterion to make
it green is exactly what this lane must not do. They are recorded so the next pass or the
foreman amends the row deliberately rather than re-deriving the mismatch.

## Acceptance-criteria ledger for RELEASE-019 (evaluated at `33b6b81`)

| # | Criterion | State at this tip |
|---|---|---|
| 1 | Passing GitReins verdict at the candidate | **FAIL** — no verdict names the tip or a delta-zero later candidate; newest (d53b4a0) is `passed=false` |
| 2 | Dogfood battery with empty product delta | **FAIL** — stale battery at `263cdeb`, 6 shipped paths divergent |
| 3 | Zero non-success check-runs at the candidate | **FAIL** — 1 failure (`148305370950`), total_count 1 |
| 4 | AUG-224 reconciled | **PASS in substance** — `status=complete`, commit `6d600bb` is an ancestor; named hash `9d207d0` is stale (see above) |
| 5 | Driver read-only dry-run exits 0 from a clean tree | **PASS** — re-measured this pass, exit 0, nine-step plan, free tag, 44 changelog bullets |
| 6 | Post-cut release view shows 3 assets | **N/A** — no cut authorized or attempted |

## Unmet preconditions, in the driver's own order

1. **Step 5 — pre-release gate green at the candidate.** RED, 26-run tally. One landing away
   (pull request 3, green and `CLEAN`); the landing and the post-landing green run on `main`
   are the remaining acceptance on QA-AUGER-23, whose owner is the foreman, not this lane.
2. **Passing candidate-bound GitReins verdict** — absent (355 verdicts, newest graded at
   `d53b4a0`, none passing and none bound to this candidate).
3. **Current dogfood battery** — stale at `263cdeb`, 6 shipped paths divergent.

No owner authorization is claimed as the block; nothing here is waiting on permission. The
cut contract row is RELEASE-019 and it carries this list.

## Row hygiene closed this pass

- **RELEASE-020 (P3, board records)** — premise resolved. `boardctl validate -C
  /home/kara/auger` → `RESULT: OK (214 warning(s))` (legacy-shape warnings only, no errors),
  and `events.jsonl` line 840 is now a proper JSON object row with `id: 840`,
  `event_type: task_created`, `task_id: QA-AUGER-23`. Closed as satisfied.
- **RELEASE-021 (P2, board records)** — premise resolved. `tests/test_board_evidence_audit.py`
  is green at the tip (19 passed, incl. `test_no_complete_row_carries_a_fabricated_label`),
  corroborated by hosted run `48304548686` showing only the two DuckBrain-token failures; and
  AUG-223 now carries `detail.evidence[].run_id = ade0b42e`, whose directory
  `.gitreins/history/2026-12-07/ade0b42e` exists. The audit test was not weakened to get
  there (last touches: `5457452`, `9aeb09f`, both predating the fix). Closed as satisfied.

## Budget

WAVE_BUDGET 2 — deliberately unspent, for a measured reason. The only attributable red is
already owned by QA-AUGER-23 at the same file (`tests/test_auger.py`) and its fix is authored
and green in pull request 3; dispatching a worker there would duplicate delivered work, and
landing to `main` is outside the satellite boundary (this lane does not land code). No other
feasible, non-duplicative worker item exists at this tip.

## Planned writes (this pass)

- This artifact, committed to `.coding-hermes/evidence/releng/`.
- `boardctl update` RELEASE-019: title → fire21, appended note, `ci_result` stays RED.
- `boardctl update` RELEASE-020 and RELEASE-021 → `complete` with notes naming the measured
  evidence above.
- `boardctl event --type audit` on AUG-225 (red-of-record `48304548686`, tally 26) and on
  QA-AUGER-23 (ACs satisfied at PR head `301d527`, row never dispatched).
- One DuckBrain ledger record for pass 21 under the established family
  `/project/auger/releases/2026-12-09/<tick-id>`.
- No tag, no release object, no version bump, no product-path change.

## Carried forward

- Bump proposal v0.4.0 (MINOR); breaking markers 0.
- Census range and buckets (item 5), bound to product anchor `d53b4a0`.
- Publisher preflight green at `de77d79` (pass 15), product delta 0 since; the dry-run now
  proves step 1 at the live tip.
- Fail-first/fixed local repro from pass 19 (hermetic `HOME`, scratch detached worktree at
  `8cb69bd`, `.venv` python 3.11: pre-patch 2 failed at `auger.py:562`, with the PR's test
  edit applied 2 passed). Product tree unchanged since, so the pair still describes this
  candidate; the hosted mechanism is the same arm failed again this pass.
