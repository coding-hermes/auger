# auger releng readiness — pass 22 (tick auger-releng-2026-12-09-14-32-22)

Measured by tick `auger-releng-2026-12-09-14-32-22` (releng satellite, verify-only).
Host clock at measurement start: `2026-12-09T14:35:10Z` (`date -u`).

## Verdict

**NO CUT.** The product tree at the present tip is byte-identical to the tree pass 21
certified (product-path delta over the whole range is 0 paths). The exact-SHA hosted gate is
RED at this tip on its **27th** consecutive failure of the same arm across product-identical
trees. The single remedy is PR #3, still unmerged.

Two substantive moves this pass, both measured:

1. **Tip-bound census replaces the carried one.** The previous pass carried a census that
   ended at `8cb69bd`; this pass ran the shipped census helper over the full `v0.3.0..tip`
   range: **672 non-merge commits** (`feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16,
   `ci` 5, `other_conventional` 373, `non_conventional` 16; sum check 672 = 672),
   **breaking subjects 0, breaking footers 0** ⇒ `bump_rule=minor`. The earlier 665-commit
   reading was not wrong so much as short by the seven bookkeeping commits since `8cb69bd`;
   the bump conclusion is unchanged. **Proposal carried: v0.4.0 (MINOR) from v0.3.0.** No
   owner confirmation for a major bump is required and none was requested.
2. **The release driver's read-only dry-run passes at the new tip** (`scripts/release.sh
   --dry-run`, exit 0): `tree: clean at 57e2c0c on 'main'`, `tag: v0.4.0 is free`,
   `AUGER_VERSION 0.3 -> 0.4.0`, `'## Unreleased' (44 bullet(s)) -> '## v0.4.0'`, nine-step
   plan printed, no file changed (`git status --porcelain` empty immediately after). This
   re-binds RELEASE-019 acceptance criterion 5 to the present SHA instead of `33b6b81`.

No product-path change, no tag, no release object, no version bump, no product edit was made
by this pass. The board row's premise re-check (RELEASE-020's board-records defect) was
re-measured independently and remains resolved.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (from `git remote -v`, not the folder name) |
| Default branch | `main` (`git ls-remote --symref origin HEAD`) |
| Candidate / tip | `57e2c0c880fbcf2646279a9f84a350b794f69909` == `origin/main` (both `rev-parse`d after `git fetch --tags origin`; local ahead 0 / behind 0; tree clean, re-checked after the dry-run) |
| Prior certified candidate | `33b6b81f7845cfdc79b3a4b2e6485c050d539a2a` (pass 21) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07 11:39:49 -0500, `fix(auger): AUG-223 — explicit --id TOCTOU refuses instead of re-minting`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 57e2c0c -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing |
| Tip advance since pass 21 | `33b6b81` → `57e2c0c`, **3 paths, all bookkeeping**: `.coding-hermes/board/events.jsonl`, `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/evidence/releng/2026-12-09-fire21-readiness.md`; product-path subset = 0 |
| Release surface | origin tags `v0.2.0`, `v0.3.0` only (`v0.3.0` peels to `a0e17ab`); `refs/tags/v0.4.0` absent from origin (`git ls-remote --tags origin refs/tags/v0.4.0` → 0 lines). Forge releases: `v0.3.0` Latest (2026-10-22T22:27:48Z), `v0.2.0`. No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`) — consistent with the v0.3.0 family, distinct from the proposed 0.4.0 |
| Release tooling | `scripts/release.sh` (456 lines, nine steps, `--dry-run` mode) + `docs/RELEASE.md` tracked at the tip; no Makefile release target, no GoReleaser |

Because the product-path delta from the last product anchor is empty, the semver reasoning and
the publisher contracts below are bound to the tip by **tree identity**, not by re-derivation
of every prior measurement. Only tip-bound receipts were re-measured.

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured).**
   `gh api repos/coding-hermes/auger/commits/57e2c0c880fbcf2646279a9f84a350b794f69909/check-runs`
   returns exactly one check-run: id `148358950061`, name
   `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `conclusion=failure`,
   `status=completed`; workflow run `48319817743` (event `push`, 2026-12-09T14:06:15Z,
   2m14s). Non-success steps in that job: **`run the gate (tests/gate.sh)` FAILED**, then
   `docs-check (README commands vs code)`, `live arms skipped …` and the python post-step
   skipped. `gh run view --log-failed` printed nothing again; counters were recovered from
   the run's log archive (`repos/.../actions/runs/48319817743/logs`), verbatim:
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: …`
   `2 failed, 779 passed, 231 skipped in 110.35s (0:01:50)`
   Byte-identical counter shape and identical test identities to the prior 26 runs ⇒ **same
   arm, no new product finding**; newest run id `48319817743` is the red of record
   (**tally 26 → 27**, product-identical trees). AUG-225 was updated with this movement.

2. **Candidate-bound GitReins verdict — ABSENT.** `refs/gitreins/history` holds **355**
   `verdict.json` paths (unchanged from pass 21, no judge ran since). `git grep` for the full
   40-character tip `57e2c0c…` returned no hit in a successfully searched scope. No passing
   candidate-bound verdict exists ⇒ gate open.

3. **Dogfood — STALE, unbound.** Newest battery
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/install-coverage.txt` declares
   `graded tree at launch: 263cdeb`. Re-measured on that battery's own product path set
   (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`),
   the delta `263cdeb..57e2c0c` is **6 paths**: `auger.py`, `scripts/bind_row_evidence.py`,
   `tests/gate.sh`, `tests/test_auger.py`, `tests/test_row_evidence_binding.py`,
   `tests/test_start_project_ids.py`. Non-empty product delta ⇒ UNVERIFIED at this candidate.

4. **Release driver read-only dry-run — PASS at the tip (new measurement).** Exit **0**,
   output: `tree: clean at 57e2c0c on 'main'`; `tag: v0.4.0 is free`; `AUGER_VERSION 0.3 ->
   0.4.0`; `'## Unreleased' (44 bullet(s)) -> '## v0.4.0'`; the full nine-step plan
   (bump → changelog promote → OpenAPI regen → `GATE_FULL` gate → build sdist+wheel →
   SHA256SUMS → commit + annotated tag → push + forge release). No file changed, no gate ran,
   no artifact built (`git status --porcelain` empty after). The driver's preflight contains
   one remote read (`git ls-remote --tags origin`) and no fetch, so no tracking ref moved.
   First refusing gate in a real cut remains **step 5** (`GATE_FULL=1 bash tests/gate.sh`),
   which is the same red measured in reading 1.

5. **Board-records premise re-measured (RELEASE-020 / RELEASE-021).** At the tip,
   `boardctl -C /home/kara/auger validate` → **`RESULT: OK (214 warning(s))`**; warnings are
   legacy shapes (missing ids on old lines, benign legacy duplicate id `1`, tolerated by the
   validator). `events.jsonl` line 840 parses as a JSON **object** (882 lines total).
   Both premises therefore remain resolved and those rows' completed status is supported by
   measurement, not by the commit message that closed them.

6. **Semver census — re-run at the tip (replaces the carried census).** Range
   `v0.3.0..57e2c0c`, 672 non-merge commits: `feat` 36, `fix` 74, `chore` 124, `docs` 28,
   `test` 16, `ci` 5, `other_conventional` 373, `non_conventional` 16; bucket sum 672/672;
   breaking subjects 0, breaking footers 0 ⇒ `bump_rule=minor`. The sixteen
   non-conventional subjects were read: they are `AUG-*`/`CHD-*`/`qa-cron` subjects without a
   conventional prefix, and the shipped-path subset of the range is unchanged since the
   product anchor, so none of them adds a bump class beyond the minor already established.

7. **Pull request 3 (re-measured).** `state=OPEN`, `mergeable=MERGEABLE`,
   `mergeStateStatus=CLEAN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2` (unchanged), base `main`, created
   `2026-12-09T07:15:26Z`, `mergedAt=null` ⇒ **open 7h25m**. Its branch-head gate is green:
   run `48250467987` / job `148119291939`, conclusion `SUCCESS`. The diff is the QA-AUGER-23
   remedy (`tests/test_auger.py`, +13/−1 outline-only stubs).
   Also open: PR #2 `AUG-204: hand off CHD full-text dogfood gaps`, `mergeStateStatus=DIRTY`
   (pre-existing, docs/handoff scope; not release-blocking and not touched by this lane).

8. **Deployed-binary staleness — NONE DEPLOYED.** No `auger` console script on PATH; the only
   process with an auger checkout as cwd is this lane's own shell (a re-check found no
   foreign runner, so the earlier transient cwd entries were this session's own forks). There
   is no deployed artifact to compare against the candidate.

## Blocker order (as the driver's own preflight orders them)

1. step 5 — `GATE_FULL` gate red at the tip (run `48319817743`, tally 27), cleared only by
   landing PR #3 and re-running the gate green on main;
2. step 1 — tree must be clean on `main` (currently true; any sibling board carrier dirties
   it and the real cut must run from a clean tree);
3. authorization — an explicit cut instruction. Not the first blocker; naming it first would
   bury the one item a worker can close.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no push of
  product code.
- Did not merge PR #3 (product-side landing; owned by the auger foreman / QA owner).
- Did not run `GATE_FULL` locally (it is exactly the red arm; the hosted exact-SHA run is the
  receipt and a local duplicate would only repeat it under load).
- Did not re-run the dogfood battery (clean-machine battery is a QA-lane artifact).

## Mutations in this pass

- Evidence artifact: `.coding-hermes/evidence/releng/2026-12-09-fire22-readiness.md`
- Board: RELEASE-019 note appended; audit event appended to AUG-225 recording tally 26 → 27
  with red of record `48319817743` at `57e2c0c`.
- DuckBrain ledger record minted for this pass (namespace `auger`), read back after write.
