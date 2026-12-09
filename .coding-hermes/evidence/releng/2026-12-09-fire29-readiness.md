# auger releng readiness — pass 29 (tick auger-releng-2026-12-09-19-26-26)

Measured by tick `auger-releng-2026-12-09-19-26-26` (releng satellite, verify-only).
Host clock at measurement start: `2026-12-09T19:29:27Z` (`date -u`).

## Verdict

**NO CUT.** The product tree at the tip is byte-identical to the trees passes 22/24/26/27 certified:
the product-path delta over the whole range is **0 paths**. The exact-SHA hosted gate is **RED**
at this tip on the **36th** consecutive failure of the same arm across product-identical trees.
The single remedy remains PR #3, unmerged after **12h13m**.

No product-path change, no tag, no release object, no version bump, no product edit was made by
this pass. No deployed binary exists to measure for staleness.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (from `git remote -v`, not the folder name) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `ref: refs/heads/main`) |
| Candidate / tip | `1e9d5f6bd676a526f4566c762498ec4e338d8735` == `origin/main` (both `rev-parse`d after fetch; working tree clean) |
| Previously certified candidates | `57e2c0c880fbcf2646279a9f84a350b794f69909` (pass 22), `536b790151b30522b7ada82f6e0f28c8849d93eb` (pass 24), `19dc3a9fd99e60c5a96ecf8927368634c0887993` (pass 26), `d17c5c6c2a2519b3979ed3612739da0df63a668b` (pass 27) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only 57e2c0c 1e9d5f6 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing; the same filtered diff from `d53b4a0` is also 0 |
| Tip advance since pass 27 | `d17c5c6` → `1e9d5f6`, 2 non-merge commits, both bookkeeping: `e89162774b5e60eb6adc62d8d9d65779d4ec8920` (evidence carrier) and `1e9d5f6` (board carrier). Product-path subset = 0 for each (checked individually against `57e2c0c`) |
| Release surface | origin tags `v0.2.0` (peels `f8ab77c`), `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `refs/tags/v0.4.0` absent from `ls-remote`. Forge releases: `v0.3.0` Latest (2026-10-22T22:27:48Z), `v0.2.0` (2026-09-30T21:47:14Z). No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78` via `git show HEAD:auger.py`) — the v0.3.0 family, distinct from the proposed 0.4.0; `pyproject.toml` carries `version = { attr = "auger.AUGER_VERSION" }` (no second version literal to drift) |
| Release tooling | `scripts/release.sh` (20,600 bytes, nine ordered steps, read-only `--dry-run` mode) + `docs/RELEASE.md` (7,616 bytes), both tracked at the tip; no Makefile, no GoReleaser |
| Contention | `contention-census.sh /home/kara/auger` → `-- runner matches naming the checkout -- (none)`; the listed `/proc/*/cwd` holders are the probe/agent shells, not runners; newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ checkout quiet for this measurement |

Because the product-path delta from the last product anchor is empty, the semver reasoning and
publisher contracts below are bound to the tip by **tree identity**; only tip-bound receipts were
re-measured.

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).**
   `check-runs` for `1e9d5f6bd676a526f4566c762498ec4e338d8735` returns exactly one check-run:
   id `148562700434`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`,
   `conclusion=failure`, `status=completed` (started 2026-12-09T18:39:51Z, completed 18:42:31Z);
   workflow run `48376542145` (event `push`, head `1e9d5f6`).
   Job log (fetched via `actions/jobs/<job>/logs`, 121,815 bytes) counters and identities, verbatim:
   `2 failed, 779 passed, 231 skipped in 135.51s (0:02:15)`
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: …`
   Byte-identical counter shape and identical test identities to the prior 33 runs ⇒ **same arm,
   no new product finding**.

2. **FLAKY-ARM TALLY: 34 → 36** (pass 27 counted 34 at `d17c5c6`). Two further failing runs landed
   on product-identical trees since (both with an empty product-path delta from `57e2c0c`):
   - `48375551734` @ `e89162774b5e60eb6adc62d8d9d65779d4ec8920` — check-run `148559155146`,
     job `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)` failed, job log 121,816 bytes,
     `2 failed, 779 passed, 231 skipped in 106.88s (0:01:46)`, same two test identities;
   - `48376542145` @ `1e9d5f6` — reading 1.
   Red of record: **`48376542145` at `1e9d5f6`**. Basis of the count: prior passes' run-list tally
   (34) plus the two new runs re-measured here; the escalation-grade one-arm tally is stated on
   AUG-225 with this movement (34 → 36). The twenty most recent runs on the repository remain 19
   `failure` (push) and 1 `success` (`48250467987`, a `pull_request` event at `301d527`) — this is
   a one-arm tally, not proof of determinism.

3. **Candidate-bound GitReins verdict — ABSENT (re-measured).** `refs/gitreins/history` holds **355**
   `verdict.json` paths (`git ls-tree -r --name-only | grep -c`). `git grep -c` for the full
   40-character tip across that ref exited **1** with **0** matching paths — a completed search of a
   proven non-empty store, so absence is measured, not unsearched. No candidate-bound verdict exists
   ⇒ gate open.

4. **Dogfood — STALE, unbound (re-measured).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/` (its `00-identity.txt` records launch
   tree `790f663`; its `install-coverage.txt` records `graded tree : 263cdeb`, the older and
   conservative binding used here). On that battery's own product path set
   (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`),
   `263cdeb..1e9d5f6` is **6 paths** (`auger.py`, `scripts/bind_row_evidence.py`, `tests/gate.sh`,
   `tests/test_auger.py`, `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`) —
   unchanged from pass 27. Non-empty product delta ⇒ candidate coverage **UNVERIFIED**. No battery
   was re-run (QA-lane artifact).

5. **Repository release driver, read-only dry-run — PASS at this exact tip (fresh receipt).** Run in
   an isolated linked worktree `/home/kara/.hermes/cache/scratch/auger-p29-wt` at `1e9d5f6` on scratch
   branch `releng/readiness-p29` (the driver warns rather than refuses off-`main`; the preflight
   `HEAD == origin/main` check is a real-cut condition, not a dry-run one), system interpreter first
   on `PATH`. Exit **0**. Verbatim excerpts:
   `tree: clean at 1e9d5f6 on 'releng/readiness-p29'`; `tag: v0.4.0 is free`;
   `auger.py: AUGER_VERSION 0.3 -> 0.4.0`; `CHANGELOG.md: '## Unreleased' (44 bullet(s)) -> '## v0.4.0' + fresh '## Unreleased'`;
   the nine-step plan printed; `DRY RUN — no file was changed, no gate ran, no artifact was built, nothing was committed.`;
   `git status --porcelain` empty immediately after (HEAD unmoved at `1e9d5f6`).
   In a real cut the **first refusing gate stays step 5** (`GATE_FULL=1 bash tests/gate.sh`), which is
   the red measured in reading 1.

6. **Semver census — re-run at this tip** (helper `conventional-commit-census.py` from the releng
   skill, base = `v0.3.0`'s remote peel `a0e17ab25d7f493948a1321c302574ac579a5ce5`, tip = `1e9d5f6`):
   **682 non-merge commits** — `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5,
   `other_conventional` 382, `non_conventional` 17; `recognized_conventional` 283 (a subtotal, not a
   bucket); `sum_check=682 (must equal 682)`; breaking subjects **0**, breaking footers **0** ⇒
   `bump_rule=minor`. Unrecognized prefixes: `board` 288, `foreman` 26, `lifecycle` 19, `evidence` 15,
   `dogfood` 13, `qa` 12, `wip` 2, `housekeeping` 1. The +2 over pass 27's 680 is exactly this
   window's two bookkeeping carriers (`e891627`, `1e9d5f6`), attributed above, not a new commit class.
   **Proposal carried: v0.4.0 (MINOR) from v0.3.0.** No breaking change ⇒ no major-bump confirmation
   is required and none is requested.

7. **Board records (premise re-measured).** `boardctl -C /home/kara/auger validate` →
   `RESULT: OK (214 warning(s))`; warnings are legacy shapes (missing event ids on old lines, benign
   legacy duplicate event id `1`). RELEASE-020/021 remain supportably complete; RELEASE-022
   (gate-misfit) remains pending and is carried, not re-filed. Nonterminal census from
   `tasks.jsonl`: 27 pending, 2 blocked, 1 review, 314 complete, 4 done.

8. **Pull request 3 (re-measured).** `state=OPEN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2` (unchanged since pass 24), base `main`, created
   2026-12-09T07:15:26Z, `mergedAt=null`, `mergeStateStatus=CLEAN`, `mergeable=MERGEABLE`
   ⇒ **open 12h13m**. Its branch-head gate is green (run `48250467987`, a `pull_request` event) —
   that is branch evidence, **not** green candidate CI. PR #2 (`AUG-204` handoff) is OPEN,
   pre-existing docs/handoff scope, not release-blocking, not touched.

9. **Deployed-binary staleness — NONE DEPLOYED.** No `auger` on `PATH`, none at
   `/usr/local/bin/auger`, none at `~/.local/bin/auger`. There is no deployed artifact to compare
   against the candidate (this does not prove absence of every possible install).

## Lineage and ordinal

- Ledger family `/project/auger/releases/2026-12-09/` enumerated in full from the `auger` namespace
  partitions (`namespaces/auger/event/2026-12/*.jsonl`, not by suffix). Keys before this fire end at
  `auger-releng-2026-12-09-19-11-34`.
- **Pass 28 was ledged but carrier-less**: `auger-releng-2026-12-09-19-11-34` (author
  `hermes-mcp-http@duckbrain.local`) measured tip `1e9d5f6` and explicitly left four items open —
  that the RELEASE-019 / AUG-225 notes "were not updated this pass and are stale for the newest run",
  and that "fresh version hygiene, binary provenance, artifact build and candidate-bound dogfood are
  unverified". This pass **discharges** them: notes are refreshed here (readings 1–2, board writes
  below), version hygiene is read fresh (Bindings, `AUGER_VERSION = "0.3"` at the tip), binary
  provenance is re-measured (reading 9), the artifact build/gate is exercised through the driver
  dry-run (reading 5, first real gate = step 5), and dogfood is re-bound and reported UNVERIFIED
  (reading 4) rather than left unstated.
- No key carries this tick id and no commit in the last 20 names it, so this is a first fire of this
  tick. Carrier series: pass 27 landed `e891627` (evidence) + `1e9d5f6` (board); this is **pass 29**,
  artifact fire 29 (the artifact file series skips 28 because that fire minted no artifact).
- No orphan draft sits in `.coding-hermes/evidence/releng/` at pass start (newest file is fire27's).

## Blocker order (as the driver's own preflight orders them)

1. step 5 — the full gate arm is red at the tip (run `48376542145`, tally 36); cleared only by
   landing PR #3 and getting the gate green again on `main`;
2. step 1 — the tree must be clean and `HEAD` at the published tip for a real cut (currently true;
   this pass commits its own artifact and board edits, so the following fire sees a clean tree);
3. authorization — an explicit cut instruction for v0.4.0. **Not** the first blocker: naming it
   first would bury the one item a worker can close.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no push of product code.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not run the full gate locally: it is exactly the red arm, and the hosted exact-SHA run is the
  receipt; a local duplicate would repeat it under host load.
- Did not re-run the dogfood battery (a QA-lane artifact).
- Did not invoke the release driver in a mutating mode; only its read-only dry-run.

## Mutations in this pass (planned, in order)

- Evidence artifact: `.coding-hermes/evidence/releng/2026-12-09-fire29-readiness.md` (this file),
  committed and pushed from `/home/kara/auger` at the tip.
- Board: RELEASE-019 title + note refreshed for this pass; audit event appended to AUG-225 recording
  tally 34 → 36 with the reds of record named.
- DuckBrain ledger record planned for this pass (namespace `auger`, key
  `/project/auger/releases/2026-12-09/auger-releng-2026-12-09-19-26-26`, domain `event`, attributes
  mirroring the family shape: project/tick/decision/candidate plus tip, prior candidate, ci_run and
  tally), written and read back AFTER the two carriers land.

## Correction to the initial draft

The dry-run performed preflight only: it did not build an artifact or exercise the full gate. Package build remains UNVERIFIED. A hosted failure on the unmodified candidate does not prove the release driver's post-version-bump gate would fail, and PR #3 is a proposed fix, not a proven sole remedy. The instruction conditionally authorizes a release if gates pass; a separate authorization is not established as a blocker. The 36-run tally carries 34 from pass 27 and independently checks two additional runs; it is not an independently re-counted 36-run sequence. Deployment checks covered only PATH and two named locations, not all installations. The board and ledger mutations listed above are plans until separately verified.
