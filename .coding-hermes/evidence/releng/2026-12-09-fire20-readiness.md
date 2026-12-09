# auger releng readiness — pass 20 (tick auger-releng-2026-12-09-11-58-38)

Measured by tick `auger-releng-2026-12-09-11-58-38` (releng satellite, verify-only).
Host clock at measurement start: `2026-12-09T12:04:34Z` (`date -u`).

## Verdict

**NO CUT.** The product tree is byte-identical to the tree pass 19 certified; what moved is
bookkeeping and the hosted red counter. The exact-SHA hosted gate is still RED at the current
tip, now on its 25th consecutive failure of the same arm across product-identical trees. The
mechanical unblock is a green, `CLEAN`/MERGEABLE pull request that has sat unmerged for
4h49m at measurement; landing it belongs to the owning QA row, not to this satellite.

Proposal carried unchanged: **v0.4.0 (MINOR)** from `v0.3.0`. No breaking marker survives
structural inspection, so no owner confirmation for a major bump is required and none was
requested. This pass wrote no tag, no release object, no version bump and no product change.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (from `git remote -v`, not the folder name) |
| Default branch | `main` |
| Candidate / tip | `1c1bd51e2590e67eddcbb3bbc7c2fb1925cfa4e1` == `origin/main` (both `rev-parse`d after `git fetch`; local ahead 0 / behind 0; `git status --porcelain` empty) |
| Last certified product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (last commit touching product paths, 2026-12-07T11:39:49-05:00) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 1c1bd51 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing |
| Tip advance since pass 19 | `8cb69bd7741ecd3eba4992b1000ce21d685f3f8f` → `1c1bd51`, **3 paths, all bookkeeping**: `.coding-hermes/board/events.jsonl`, `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/evidence/releng/2026-12-09-fire19-readiness.md` (tree-wide diff, no exclusions) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661a` → peel `f8ab77cd`), `v0.3.0` (annotated `74d9c54c` → peel `a0e17ab2`) only; forge releases `v0.3.0` Latest (2026-10-22T22:27:48Z, assets `auger-0.3-py3-none-any.whl`, `auger-0.3.tar.gz`, `SHA256SUMS`; draft=false, prerelease=false) and `v0.2.0`. No `v0.4.0` tag, release, or sibling publication anywhere |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`) — consistent with the v0.3.0 family and distinct from the proposed `0.4.0` |
| Release tooling | `scripts/release.sh` (456 lines, 9 steps) + `docs/RELEASE.md` tracked at the tip; no Makefile target, no GoReleaser |

Because the product-path delta from the certified anchor is empty, the census, local gate
reproduction and publisher preflight below are **carried** measurements at a byte-identical
product tree, each bound to the SHA it was taken at. Only the tip-bound receipts (exact-SHA
hosted CI, pull-request state) were re-measured this pass.

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured).**
   `gh api repos/coding-hermes/auger/commits/1c1bd51e2590e67eddcbb3bbc7c2fb1925cfa4e1/check-runs`
   returns exactly one check-run: id `148228236731`, name `gate (tests/gate.sh — live
   DuckBrain/JEV arms skipped)`, conclusion `failure`, status `completed`. Workflow run
   `48282430553` (event `push`, 2026-12-09T10:33:56Z). Job step table: steps 1–7 success
   (checkout, AUG-194 board-shrink rejection, python 3.11, ruff+pytest, boardctl, board-shrink
   guard test), **step 8 `run the gate (tests/gate.sh)` FAILED**, steps 9–11
   (docs-check, live arms) skipped.
   `gh run view --log-failed` printed nothing this pass and the check-run annotations carry only
   `Process completed with exit code 1.`, so the counters were recovered from the run's log
   archive (`repos/.../actions/runs/48282430553/logs`), which names both failures and the
   summary line verbatim:
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: ...`
   `2 failed, 779 passed, 231 skipped in 111.68s (0:01:51)`
   Byte-identical counter shape to the prior 24 runs ⇒ **same arm, no new product finding**;
   newest run id `48282430553` is the red of record (**tally 24 → 25**).
   Per-SHA truth for the *product anchor* itself (not just the bookkeeping tip):
   `gh run list --commit d53b4a0…` → run `47873274444`, conclusion `failure`
   (2026-12-07T16:59:50Z).

2. **Candidate-bound GitReins verdict — ABSENT / not passing.**
   `refs/gitreins/history` holds **355** `verdict.json` paths. `git grep` for the full
   40-character candidate SHA returns no hit; the newest verdict set is dated 2026-12-07 and
   graded at `d53b4a0`. The release-relevant one, `.gitreins/history/2026-12-07/ade0b42e/`,
   reads `passed=false`, `pass_class=judged`, `commit=d53b4a0444c6922f17fa5f7bb59cd060dac4790a`
   with tier-1 PASS and the previously disclosed review-state contamination in tier-2.
   No passing candidate-bound verdict exists, so this gate stays open.

3. **Dogfood — STALE, unbound.** The newest battery index
   (`evidence/auger-dogfood-2026-12-02-16-14-05/install-coverage.txt`) declares `graded tree at
   launch: 263cdeb`. On that battery's own product path set (`auger.py tests/ scripts/
   pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`) the delta
   `263cdeb..1c1bd51` is **6 paths**: `auger.py`, `scripts/bind_row_evidence.py`,
   `tests/gate.sh`, `tests/test_auger.py`, `tests/test_row_evidence_binding.py`,
   `tests/test_start_project_ids.py`. Non-empty product delta ⇒ the battery neither binds by
   ancestry nor by zero-delta, so dogfood coverage is UNVERIFIED at this candidate.

4. **Publisher preflight — carried green, tool leg re-probed.** All nine read-only checks were
   proven at `de77d79898ca16baa2ae2ab409a5e37565978717` (pass 15) and the product delta
   `de77d79..1c1bd51` is 0, so the carry is legitimate; the driver was not re-run from a
   verify-only pass (it rewrites the dist tree and offers no dry-run mode). Tool leg re-probed
   this pass: `/home/kara/auger/.venv/bin/python` is 3.11.15 with `build 1.6.1` importable;
   the ambient `python3` first on PATH in this shell is a Hermes install venv without a runnable
   `build` module, so a cut must run with the repository venv active — environment note, not a
   product finding.

5. **Semver census — carried.** Product tree byte-identical to pass 19: range `v0.3.0` peel
   `a0e17ab..8cb69bd`, 665 non-merge commits — `feat` 36, `fix` 74, `test` 16, `ci` 5, `docs` 28,
   `other_conventional` 366, `non_conventional` 16; breaking subjects 0, breaking footers 0;
   bucket sum 665/665 ⇒ **bump_rule minor ⇒ v0.4.0**.

6. **Deployed-binary staleness — UNVERIFIED.** No `auger` console script on PATH and no
   process holding an auger checkout as cwd; there is no deployed artifact to compare against.

7. **Pull request #3 (re-measured).** `state=OPEN`, `mergeable=MERGEABLE`,
   `mergeStateStatus=CLEAN`, `isDraft=false`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2`, base `main`, `createdAt=2026-12-09T07:15:26Z`,
   `mergedAt=null`. Its branch-head gate is green: run `48250467987` / job `148119291939`,
   conclusion `SUCCESS`. Diff: `tests/test_auger.py` +13/−1 outline-only stubs.
   A green branch run is not green main; main stays red until it lands.

## Driver gate order (`scripts/release.sh`, 9 steps)

Step 1 preflight is entirely read-only and runs before any mutation: strict `MAJOR.MINOR.PATCH`
version format; tools (`git`, `python3`, `sha256sum`, `python3 -m build`, `gh auth`);
repo state (`auger.py` and `CHANGELOG.md` present, attached branch, `HEAD == origin/main`,
clean tree including untracked); tag free both locally and on origin; exactly one
`AUGER_VERSION` declaration in `auger.py` and it differs from the target; `CHANGELOG.md` has
exactly one `## Unreleased` heading, no existing `## vX.Y.Z` heading for the target, and at
least one non-empty bullet (unless `--allow-empty-changelog`). Then: 2 bump, 3 changelog
promote, 4 OpenAPI regen, **5 pre-release gates (`GATE_FULL=1 bash tests/gate.sh`)**, 6 build
sdist+wheel, 7 checksums, 8 commit+tag, 9 push+release.

At this tip every step-1 condition holds (clean tree, `HEAD == origin/main`, tag `v0.4.0` free
locally and on origin, `AUGER_VERSION "0.3"`, `## Unreleased` present with **8** bullet heads
(44 non-empty lines, several bullets wrap) and no `## v0.4.0` heading). **The first refusing
gate is therefore step 5**, the
gate itself — the notes precondition the driver checks in step 1 is already satisfied.

## Unmet preconditions, in the driver's own order

1. **Step 5 — pre-release gate green at the candidate.** RED, 25-run tally. One merge away
   (PR #3, green and `CLEAN`); the merge and the post-merge green run on `main` are the
   remaining acceptance on QA-AUGER-23, whose owner is the foreman, not this lane.
2. **Passing candidate-bound GitReins verdict** — absent (355 verdicts, newest graded at
   `d53b4a0`, none passing and none bound to this candidate).
3. **Current dogfood battery** — stale at `263cdeb`, 6 shipped paths divergent.

No owner authorization is claimed as the block; nothing here is waiting on permission. The cut
contract row is RELEASE-019 and it carries this list.

## Escalation observation

25 consecutive hosted gate failures of a single arm, across product-identical trees, while a
green `CLEAN` fix has been mergeable since `2026-12-09T07:15:26Z` (~4.8h) with no merge. That is
an ownership-stall on QA-AUGER-23, not a product defect, and it is restated as audit events on
AUG-225 (red-of-record move) and QA-AUGER-23 (mergeable-since) this pass rather than as a new
finding.

## Budget

WAVE_BUDGET 2 — deliberately unspent. The only attributable red is already owned by the pending
QA-AUGER-23 at the same file (`tests/test_auger.py`); dispatching a worker there would duplicate
a pending row, and the merge itself is outside the satellite boundary (this lane does not merge).
Unspent budget with that reason is the decision.

## Planned writes (this pass)

- `boardctl update` on RELEASE-019: title → fire20, appended note, `ci_result` stays RED.
- `boardctl event --type audit` on AUG-225 (red-of-record `48282430553`, tally 25) and on
  QA-AUGER-23 (green, `CLEAN`, unmerged for 4h49m).
- One DuckBrain ledger record for pass 20.
- No tag, no release object, no version bump, no product-path change.

## Carried forward

- Bump proposal v0.4.0 (MINOR); breaking markers 0.
- Census range and buckets (item 5), bound to product anchor `d53b4a0`.
- Fail-first/fixed local repro from pass 19: hermetic `HOME` with no token file and
  `DUCKBRAIN_API_KEY` unset, scratch detached worktree at `8cb69bd`, `.venv` python 3.11 —
  pre-patch `2 failed` (SystemExit at `auger.py:562`), with the PR's test edit applied
  `2 passed`. Product tree unchanged since, so the pair still describes this candidate; the
  hosted mechanism is the same arm failed again this pass (item 1).
