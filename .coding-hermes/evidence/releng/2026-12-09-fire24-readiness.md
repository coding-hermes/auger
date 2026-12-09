# auger releng readiness — pass 24 (tick auger-releng-2026-12-09-15-28-19)

Measured by tick `auger-releng-2026-12-09-15-28-19` (releng satellite, verify-only).
Host clock at the end of measurement: `2026-12-09T15:33:40Z` (`date -u`).

## Verdict

**NO CUT.** Product tree at the tip is byte-identical to the tree pass 22 certified
(product-path delta over the whole range is 0 paths). The exact-SHA hosted gate is **RED**
at this tip on its **30th** consecutive failure of the same arm across product-identical
trees. The single remedy is PR #3, still unmerged after 8h18m.

This pass is the first one since pass 23 to land a committed carrier: pass 23
(tick `auger-releng-2026-12-09-15-11-11`) minted a ledger record and wrote an evidence draft
but committed nothing and touched no board row — its draft is landed verbatim here with that
attribution, and its measurements are re-derived below rather than inherited.

No product-path change, no tag, no release object, no version bump, no product edit was made
by this pass. No deployed binary exists to measure for staleness.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (from `git remote -v`, not the folder name) |
| Default branch | `main` (`git ls-remote --symref origin HEAD`) |
| Candidate / tip | `536b790151b30522b7ada82f6e0f28c8849d93eb` == `origin/main` (both `rev-parse`d after fetch; ahead 0 / behind 0; tree clean apart from evidence drafts) |
| Prior certified candidate | `57e2c0c880fbcf2646279a9f84a350b794f69909` (pass 22) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 536b790 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing |
| Tip advance since pass 22 | `57e2c0c` → `536b790`, 4 non-merge commits, **3 paths, all bookkeeping**: `.coding-hermes/board/events.jsonl`, `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/evidence/releng/2026-12-09-fire22-readiness.md`; product-path subset = 0 |
| Release surface | origin tags `v0.2.0`, `v0.3.0` only (`v0.3.0` peels to `a0e17ab`); `refs/tags/v0.4.0` absent from origin (ls-remote returns 0 lines). Forge releases: `v0.3.0` Latest (2026-10-22T22:27:48Z), `v0.2.0`. No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`) — the v0.3.0 family, distinct from the proposed 0.4.0 |
| Release tooling | `scripts/release.sh` (nine ordered steps, has a read-only dry-run mode) + `docs/RELEASE.md`, both tracked at the tip; no Makefile release target, no GoReleaser |
| Contention | `contention-census.sh /home/kara/auger` → no cwd owners, no runner matches, newest wave manifest from 2026-12-07 names no worktree ⇒ checkout quiet for this measurement |

Because the product-path delta from the last product anchor is empty, the semver reasoning
and publisher contracts below are bound to the tip by **tree identity**; only tip-bound
receipts were re-measured.

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).**
   `check-runs` for `536b790151b30522b7ada82f6e0f28c8849d93eb` returns exactly one check-run:
   id `148412258045`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`,
   `conclusion=failure`, `status=completed`; workflow run `48334667094` (event `push`,
   started 2026-12-09T15:18:40Z). Job steps: 14, of which **step 8 `run the gate (tests/gate.sh)`
   FAILED**, and steps 9 (`docs-check`), 10, 11 (live arms) skipped. Annotations: one warning
   (Node 20 deprecation, `.github` line 2) and one failure (`.github` line 386, "Process
   completed with exit code 1") — the failing arm is the gate step, not a workflow defect.
   Counters recovered from the run's log archive, verbatim:
   `2 failed, 779 passed, 231 skipped in 141.19s (0:02:21)`
   Failing identities (both token-dependent, unchanged):
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: …`
   Byte-identical counter shape and identical test identities to the prior 27 runs ⇒ **same
   arm, no new product finding**.

2. **FLAKY-ARM TALLY: 27 → 30** (pass 22 counted 27 at `57e2c0c`). Three further failing runs
   landed on product-identical trees since: `48330271500` @ `487b13e`, `48334461054` @ `e4dde0d`,
   `48334667094` @ `536b790`. Each was verified product-identical to `57e2c0c` by
   `git diff --name-only` with the board/vcs/evidence exclusions (0 paths), each failed the same
   step, and each carried the same counter shape (`2 failed, 779 passed, 231 skipped`, differing
   only in wall time). Red of record: **`48334667094` at `536b790`**. Escalation-grade: a
   sustained 30-run one-arm tally is stated on AUG-225 with this movement.

3. **Candidate-bound GitReins verdict — ABSENT.** `refs/gitreins/history` holds **355**
   `verdict.json` paths (unchanged; no judge has run since pass 21). `git grep` for the full
   40-character tip across that ref exited **1** with zero matches — a completed search of a
   proven non-empty store, so absence is measured, not unsearched. No candidate-bound verdict
   exists ⇒ gate open. Not re-checked: whether a verdict was written since (none capable of
   binding this SHA; the store count is unchanged).

4. **Dogfood — STALE, unbound.** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/install-coverage.txt`, which declares
   `graded tree at launch: 263cdeb`. Re-measured on that battery's own product path set
   (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`),
   `263cdeb..536b790` is **6 paths**: `auger.py`, `scripts/bind_row_evidence.py`, `tests/gate.sh`,
   `tests/test_auger.py`, `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`.
   Non-empty product delta ⇒ candidate coverage **UNVERIFIED**. No battery was re-run.

5. **Repository release driver, read-only dry-run — PASS at this tip (fresh receipt).**
   Run in an isolated linked worktree at `536b790` on a scratch branch (the driver refuses a
   detached HEAD by design), with the system interpreter first on PATH. Exit **0**. Output:
   `tree: clean at 536b790`; `tag: v0.4.0 is free`; `auger.py: AUGER_VERSION 0.3 -> 0.4.0`;
   `CHANGELOG.md: '## Unreleased' (44 bullet(s)) -> '## v0.4.0' + fresh '## Unreleased'`;
   the nine-step plan printed; `DRY RUN — no file was changed`; and `git status --porcelain`
   empty immediately after, HEAD unmoved. The preflight's only network read is a remote tag
   query; it performs no fetch, so no tracking ref moved. In a real cut the **first refusing
   gate stays step 5** (the full gate arm), which is the red measured in reading 1.

6. **Semver census — re-run at this tip** (replaces the carried census; the helper is
   `conventional-commit-census.py` from the releng skill, base = `v0.3.0`'s remote peel
   `a0e17ab25d7f493948a1321c302574ac579a5ce5`, tip = `536b790`): **676 non-merge commits** —
   `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5, `other_conventional` 376,
   `non_conventional` 17; `recognized_conventional` 283 (a subtotal, not a bucket); bucket sum
   676/676; breaking subjects **0**, breaking footers **0** ⇒ `bump_rule=minor`. Cross-check:
   `git rev-list --count --no-merges a0e17ab..536b790` = 676, and `--count` with merges = 710
   (34 merges). Pass 22 measured 672 at `57e2c0c`; the +4 is this window's four commits.
   Non-conventional subjects were read (AUG-*/CHD-*/qa-cron subjects without a prefix, plus one
   revert of a board commit); the shipped-path subset of the range is unchanged since the product
   anchor, so none adds a bump class beyond the minor already established.
   **Proposal carried: v0.4.0 (MINOR) from v0.3.0.** No breaking change ⇒ no major-bump
   confirmation is required and none is requested.

7. **Board records (premise re-measured, not trusted from the closing commit).**
   `boardctl -C /home/kara/auger validate` → `RESULT: OK (214 warning(s))`; warnings are legacy
   shapes (missing event ids on old lines, benign legacy duplicate id `1`). RELEASE-020/021
   remain supportably complete.

8. **Pull request 3 (re-measured).** `state=OPEN`, `mergeable=MERGEABLE`,
   `mergeStateStatus=CLEAN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2` (unchanged), base `main`, created
   `2026-12-09T07:15:26Z`, `mergedAt=null` ⇒ **open 8h18m**. Its branch-head gate is green
   (run `48250467987`, a `pull_request` event) — that is branch evidence, **not** green
   candidate CI. PR #2 (`AUG-204` handoff) is OPEN with `mergeStateStatus` reported as
   `UNKNOWN` by the forge in this probe (pass 22 read `DIRTY`); pre-existing docs/handoff scope,
   not release-blocking, not touched.

9. **Deployed-binary staleness — NONE DEPLOYED.** No `auger` on PATH, none at
   `/usr/local/bin/auger`, none at `~/.local/bin/auger`. There is no deployed artifact to
   compare against the candidate (this does not prove absence of every possible install).

## Blocker order (as the driver's own preflight orders them)

1. step 5 — the full gate arm is red at the tip (run `48334667094`, tally 30); cleared only by
   landing PR #3 and getting the gate green again on `main`;
2. step 1 — the tree must be clean and HEAD at the published tip for a real cut (currently true
   for tracked paths; the two evidence drafts are landed by this pass so they no longer dirty it);
3. authorization — an explicit cut instruction for v0.4.0. **Not** the first blocker: naming it
   first would bury the one item a worker can close.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no push of
  product code.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not run the full gate locally: it is exactly the red arm, and the hosted exact-SHA run is
  the receipt; a local duplicate would repeat it under host load.
- Did not re-run the dogfood battery (a QA-lane artifact).
- Did not re-run the release driver's dry-run in a mutating mode, and did not touch the shared
  checkout's board before the evidence carrier was pushed.

## Mutations in this pass

- Evidence artifact: `.coding-hermes/evidence/releng/2026-12-09-fire24-readiness.md` (this file).
- Inherited draft landed verbatim: `.coding-hermes/evidence/releng/2026-12-09-fire23-readiness.md`,
  authored by tick `auger-releng-2026-12-09-15-11-11` (pass 23). It was untracked in the shared
  checkout at measurement start; it is committed here without endorsement or re-measurement,
  because an untracked file counts as dirt against the release driver's own clean-tree preflight
  and would block the eventual real cut while being invisible to a board reader.
- Board: RELEASE-019 title + note refreshed for this pass; audit event appended to AUG-225
  recording tally 27 → 30 with reds of record named.
- DuckBrain ledger record minted for this pass (namespace `auger`, family
  `/project/auger/releases/2026-12-09/`), read back after write.
