# auger releng readiness — pass 34 (tick auger-releng-2026-12-09-21-18-22)

Measured by tick `auger-releng-2026-12-09-21-18-22` (releng satellite, verify-only).
Measurement window: `2026-12-09T21:20:59Z` → `2026-12-09T21:24:25Z` (`date -u`, start and end captured live).

## Verdict

**NO CUT.** The product tree at this tip is byte-identical to the tree passes 22/24/26/27/29/32/33
certified (product-path delta **0 paths**). The exact-SHA hosted gate is **RED** on the **42nd**
consecutive failure of the same arm across product-identical trees (2 new failing push runs since
pass 33). The single landed remedy remains PR #3, open and mergeable since 07:15Z today.

This fire is a fresh tick (not a re-fire) over an unchanged product tree 21 minutes after pass 33.
It mints no new semver census (tree identity), carries every SHA-bound measurement by tree identity,
and re-measures the moving quantities: exact-tip CI, the chronic-arm tally, the release surface, the
pull-request state, and the release driver's read-only preflight — the last one **fresh at this tip**.

No tag, no release object, no version bump, no product edit, no artifact build was made by this pass.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`) |
| Default branch | `main` |
| Candidate / tip | `829b4d055bc541f2d82401c182ddc472947f450c` == `origin/main` (both `rev-parse`d after `git fetch --no-tags origin main`); working tree clean (`git status --porcelain -b` → `## main...origin/main`) |
| Previously certified candidates | `57e2c0c` (22), `536b790` (24), `19dc3a9` (26), `d17c5c6` (27), `1e9d5f6` (29), `9aa962c` (32), `9f358ae` (33) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 829b4d0 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing (exit 0) |
| Product-path delta pass33→tip | **0 paths** — same filtered diff `9f358ae..829b4d0` empty; the two commits in the range (`88caea8` evidence carrier, `829b4d0` board carrier) each touch only `.coding-hermes/` |
| Tip advance since pass 33 | `9f358ae` → `829b4d0`, two commits, bookkeeping only: `88caea8` (pass-33 evidence artifact), `829b4d0` (pass-33 board carrier) |
| Release surface | origin tags `v0.2.0` (annotated `11e9661` → peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `refs/tags/v0.4.0` absent. Forge releases: `v0.3.0` Latest (2026-10-22T22:27:48Z), `v0.2.0` (2026-09-30T21:47:14Z); both non-draft, non-prerelease. No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` in `auger.py` (driver preflight read at this tip: `AUGER_VERSION 0.3 -> 0.4.0`); `CHANGELOG.md` carries one `## Unreleased` section with 44 bullets (driver preflight count) |
| Release tooling | `scripts/release.sh` (nine ordered steps, read-only `--dry-run`) + `docs/RELEASE.md`, both tracked at the tip; no Makefile, no GoReleaser |
| Contention | `contention-census.sh /home/kara/auger` → no cwd owners inside the checkout, no runner naming it; newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ quiet for this measurement |

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `829b4d055bc541f2d82401c182ddc472947f450c` returns exactly one check-run: id `148664652489`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `conclusion=failure`,
   `status=completed`, started 21:04:59Z, completed 21:07:12Z; workflow run **`48404984796`**
   (event `push`, created 2026-12-09T21:04:55Z). Failing step: `run the gate (tests/gate.sh)`.
   Counters and identities read from the JOB log (`gh api .../actions/jobs/148664652489/logs`,
   121,817 bytes):
   `2 failed, 779 passed, 231 skipped in 112.78s (0:01:52)`
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: …`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: …`
   Byte-identical counter shape and identical test identities to the prior 40 ⇒ **same arm, no new
   product finding**. Wall-clock moved (140.21s → 112.78s); counters and identities did not.

2. **FLAKY-ARM TALLY: 40 → 42.** Basis, stated honestly: the 40 is **carried** from pass 33 (which
   carried 37 from pass 32, itself 36 from pass 29). This pass independently re-measured **two**
   further failing push runs on product-identical trees, both on the same step and the same two
   tests:

   | run | head | created | job | counters |
   |---|---|---|---|---|
   | `48404611690` | `88caea8` | 2026-12-09T21:02:59Z | `148663322681` | `2 failed, 779 passed, 231 skipped in 119.88s` |
   | `48404984796` | `829b4d0` | 2026-12-09T21:04:55Z | `148664652489` | `2 failed, 779 passed, 231 skipped in 112.78s` |

   Red of record for this tip: **`48404984796`**. The 20-run window (`gh run list --limit 20`) is
   **20 failure / 0 success** — every entry is a `push` run, all on the single `gate` job.
   Escalation-grade posture unchanged: 42 consecutive one-arm failures across product-identical
   trees with one unchanged, unmerged remedy (PR #3).

3. **Semver census — CARRIED, not re-run (product-path delta 0).** Pass 32's census at `9aa962c`
   remains valid for this tip by tree identity: **683 non-merge commits** from `v0.3.0`'s peel
   (`a0e17ab`), `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5,
   `other_conventional` 383, `non_conventional` 17, `sum_check=683`; breaking subjects 0, breaking
   footers 0 ⇒ `bump_rule=minor`. **Proposal carried: v0.4.0 (MINOR).** No breaking marker ⇒ no
   major-bump confirmation is requested. Absence of breaking markers is not proof of API
   compatibility; the structural review stays with the cut owner.

4. **Candidate-bound GitReins verdict — ABSENT (re-measured at this tip).** `refs/gitreins/history`
   holds **355** `verdict.json` paths (positive control: proven non-empty store).
   `git -C /home/kara/auger grep -l '829b4d055bc541f2d82401c182ddc472947f450c' refs/gitreins/history -- '*/verdict.json'`
   exited **1** with **0** matching paths — a completed search of a proven non-empty store, so
   absence is measured, not unsearched. Gate open.

5. **Dogfood — STALE, unbound (re-measured).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`; its own index records the graded
   tree as `263cdeb`. On that battery's own product path set (`auger.py tests/ scripts/
   pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`), `263cdeb..829b4d0` is **6
   paths** (`auger.py`, `scripts/bind_row_evidence.py`, `tests/gate.sh`, `tests/test_auger.py`,
   `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`) ⇒ candidate coverage
   **UNVERIFIED** — identical to pass 33's reading (same 6 paths, same battery). No dogfood was
   re-run (QA-lane artifact).

6. **Repository release driver, read-only preflight — PASS at this exact tip (fresh receipt).**
   Run in an isolated linked worktree `/home/kara/.hermes/cache/scratch/auger-releng-p34` on scratch
   branch `releng/readiness-p34` at `829b4d0`, repo venv first on `PATH` (`.venv/bin`). Exit **0**.
   Verbatim: `tree: clean at 829b4d0 on 'releng/readiness-p34'`; `tag: v0.4.0 is free`;
   `auger.py: AUGER_VERSION 0.3 -> 0.4.0`; `CHANGELOG.md: '## Unreleased' (44 bullet(s)) ->
   '## v0.4.0' + fresh '## Unreleased'`;
   `DRY RUN — no file was changed, no gate ran, no artifact was built, nothing was committed.`
   Worktree removed after the probe. In a real cut the **first refusing gate is step 5**
   (`GATE_FULL=1 bash tests/gate.sh`) — the red in reading 1.

7. **Pull request 3 (re-measured).** First read this fire returned
   `mergeStateStatus=UNKNOWN, mergeable=UNKNOWN` (GitHub's mergeability cache recomputing — the same
   transient pass 33 recorded); the immediate re-read returned `state=OPEN`,
   `mergeStateStatus=CLEAN`, `mergeable=MERGEABLE`, head
   `releng/qa-auger-23-salvage @ 301d52737fe486511486e248c38d9c83208275b2`, `mergedAt=null`,
   `updatedAt=2026-12-09T07:15:26Z` ⇒ **open ~14.1 h**. Its branch gate is green (run `48250467987`,
   `pull_request` event) — branch evidence, **not** green candidate CI.

8. **CI credential scope (new probe this pass).** `gh secret list --repo coding-hermes/auger` →
   **empty** (0 repository secrets). The workflow supplies `DUCKBRAIN_URL=http://127.0.0.1:3000` and
   the `AUGER_CI=1` honour-flag but **no token**, which is exactly the `SystemExit: no DuckBrain
   token` arm. Repository scope is measured; **organization and environment secret scopes were not
   inspected ⇒ absence there is UNVERIFIED.** This is a restatement of QA-AUGER-23's cause, not a new
   finding.

9. **Board records.** `boardctl -C /home/kara/.hermes/stand-in/releng-lane/auger validate` →
   `RESULT: OK (214 warning(s))`; warnings are legacy shapes (missing event ids on old lines, benign
   legacy duplicate event id `1`). Nonterminal census (`jq -r '.status' | sort | uniq -c`): **28
   pending, 2 blocked, 1 review**, 314 complete, 4 done — unchanged from pass 33.

10. **Deployed-binary staleness — NONE DEPLOYED (re-measured).** No `auger` on `PATH`, none at
    `/usr/local/bin/auger`, none at `~/.local/bin/auger`. There is no deployed artifact to compare
    against the candidate; broader deployment is unknown, not proven absent.

## Blocker order (as the driver's own preflight orders it)

1. **step 5** — the full gate arm is red at the tip (run `48404984796`, tally 42); cleared only by
   landing PR #3 and re-greening `main`;
2. **step 1** — a clean tree with `HEAD` at the published tip for a real cut (true at measurement;
   this pass commits its own carriers, so the next fire sees a clean tree);
3. **authorization** — an explicit v0.4.0 cut instruction. Not the first blocker: naming it first
   would bury the one item a worker can close.

## Lineage and ordinal

- Ledger family `/project/auger/releases/2026-12-09/` enumerated from the `auger` namespace
  (`~/duckbrain/namespaces/auger/event/2026-12/current.jsonl`). The newest key is
  `auger-releng-2026-12-09-20-57-43` (pass 33, attributes `pass: 33`); **no** key carries
  `21-18-22` and no commit names this tick ⇒ **first fire of this tick**; ordinal **pass 34**.
- Pass 33 recovered the stranded pass-29 carrier and landed pass-32/33 carriers; this pass confirms
  the recovery held (both prior carriers present in the log at the tip).
- The predecessor's red of record `48401598474` sits at `9f358ae`; the two runs this pass counted
  post-date it and are attributed to the two bookkeeping carriers landed after it, not to a new
  failure class.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not re-run the semver census (product-path delta 0 — a second census would owe nothing) or the
  full local gate (it is exactly the red arm; the hosted exact-SHA run is the receipt, and the local
  arm is additionally red for the token-scope cause recorded on RELEASE-023).
- Did not re-run the dogfood battery (a QA-lane artifact).
- Did not invoke the release driver in a mutating mode; only its read-only `--dry-run`.
- Did not fix the guard configuration, the token grant, or the CHANGELOG/version state (verify-only
  pass; blockers are carried on RELEASE-019 and RELEASE-023).

## Mutations in this pass (in order)

1. **Evidence artifact** — this file, committed and pushed.
2. **Board carrier** — RELEASE-019 title + note refreshed for pass 34; one audit event appended to
   AUG-225 recording tally 40 → 42 with the red of record, so the CI row states the escalation grade
   on the row itself and not only in this artifact.
3. **Ledger record** — namespace `auger`, key
   `/project/auger/releases/2026-12-09/auger-releng-2026-12-09-21-18-22`, domain `event`,
   attributes project/lane/tick/decision/candidate/ci_run/tally/pass, written and read back after
   the carriers land.
