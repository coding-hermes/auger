# auger releng readiness — pass 26 (tick auger-releng-2026-12-09-17-43-44)

Measured by tick `auger-releng-2026-12-09-17-43-44` (releng satellite, verify-only).
Host clock at the end of measurement: `2026-12-09T17:49:07Z` (`date -u`).

## Verdict

**NO CUT.** The product tree at the tip is byte-identical to the tree pass 22 certified:
the product-path delta over the whole range is **0 paths**. The exact-SHA hosted gate is
**RED** at this tip on its **32nd** consecutive failure of the same arm across
product-identical trees. The single remedy is PR #3, still unmerged after **10h33m**.

This pass is the second consecutive fire that lands a committed carrier. Pass 25
(tick `auger-releng-2026-12-09-16-52-02`) minted a ledger record and wrote an evidence draft
into scratch, but committed nothing and touched no board row — its draft is landed verbatim
here with that attribution, and its measurements are re-derived below rather than inherited.

No product-path change, no tag, no release object, no version bump, no product edit was made
by this pass. No deployed binary exists to measure for staleness.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (from `git remote -v`, not the folder name) |
| Default branch | `main` (`git ls-remote --symref origin HEAD` → `ref: refs/heads/main`) |
| Candidate / tip | `19dc3a9fd99e60c5a96ecf8927368634c0887993` == `origin/main` (both `rev-parse`d after fetch; working tree clean) |
| Prior certified candidate | `57e2c0c880fbcf2646279a9f84a350b794f69909` (pass 22) — pass 24 certified the same product tree at `536b790151b30522b7ada82f6e0f28c8849d93eb` |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only 57e2c0c 19dc3a9 -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing |
| Tip advance since pass 24 | `536b790` → `19dc3a9`, 2 non-merge commits, **2 paths, both bookkeeping**: `.coding-hermes/evidence/releng/2026-12-09-fire24-readiness.md`, `.coding-hermes/board/events.jsonl` + `.coding-hermes/board/tasks.jsonl`; product-path subset = 0 |
| Release surface | origin tags `v0.2.0` (peels `f8ab77c`), `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `refs/tags/v0.4.0` absent from `ls-remote`. Forge releases: `v0.3.0` Latest (2026-10-22T22:27:48Z), `v0.2.0`. No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78`) — the v0.3.0 family, distinct from the proposed 0.4.0 |
| Release tooling | `scripts/release.sh` (nine ordered steps, has a read-only dry-run mode) + `docs/RELEASE.md`, both tracked at the tip; no Makefile release target, no GoReleaser |
| Contention | `contention-census.sh /home/kara/auger` → no runner matches; newest wave manifest (mtime 2026-12-07) names no worktree ⇒ checkout quiet for this measurement |

Because the product-path delta from the last product anchor is empty, the semver reasoning
and publisher contracts below are bound to the tip by **tree identity**; only tip-bound
receipts were re-measured.

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).**
   `check-runs` for `19dc3a9fd99e60c5a96ecf8927368634c0887993` returns exactly one check-run:
   id `148451331591`, name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`,
   `conclusion=failure`, `status=completed`; workflow run `48345498764` (event `push`,
   created 2026-12-09T16:09:52Z, started 16:09:55Z, completed 16:12:13Z). The job's only
   failing step is `run the gate (tests/gate.sh)`; `docs-check` and both live arms were
   skipped. Annotations: one warning (Node 20 deprecation, `.github` line 2) and one failure
   (`.github` line 386, "Process completed with exit code 1") — the failing arm is the gate
   step, not a workflow defect.
   Job log (fetched, 121,816 bytes) counters and identities, verbatim:
   `2 failed, 779 passed, 231 skipped in 107.88s (0:01:47)`
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: …`
   Byte-identical counter shape and identical test identities to the prior 29 runs ⇒ **same
   arm, no new product finding**.

2. **FLAKY-ARM TALLY: 30 → 32** (pass 24 counted 30 at `536b790`). Two further failing runs
   landed on product-identical trees since:
   - `48338221633` @ `44f7e0d8e37c5f4f4ea9fb93127bb12124648c18` — check-run `148425070025`,
     step `run the gate (tests/gate.sh)` failed, `2 failed, 779 passed, 231 skipped in
     105.12s (0:01:45)`, same two test identities (job log fetched, 121,816 bytes);
   - `48345498764` @ `19dc3a9` — reading 1.
   Both commits carry an empty product-path delta from `57e2c0c` with the board/vcs/evidence
   exclusions (0 paths each). Red of record: **`48345498764` at `19dc3a9`**. Escalation-grade:
   a sustained 32-run one-arm tally is stated on AUG-225 with this movement.
   The eight most recent runs on the repository are all `failure` (run list, limit 8,
   `48345498764`, `48338221633`, `48334667094`, `48334461054`, `48330271500`, `48319817743`,
   `48314060216`, `48309477482`) — this is not proof of determinism, it is a one-arm tally.

3. **Candidate-bound GitReins verdict — ABSENT.** `refs/gitreins/history` holds **355**
   `verdict.json` paths (`git ls-tree -r --name-only`). `git grep` for the full 40-character
   tip across that ref exited **1** with **0** matching paths — a completed search of a proven
   non-empty store, so absence is measured, not unsearched. No candidate-bound verdict exists
   ⇒ gate open.

4. **Dogfood — STALE, unbound.** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/install-coverage.txt`, which
   declares `graded tree at launch: 263cdeb`. Re-measured on that battery's own product path
   set (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml
   docs/VERBS.md`), `263cdeb..19dc3a9` is **6 paths**. Non-empty product delta ⇒ candidate
   coverage **UNVERIFIED**. No battery was re-run. The battery's own index records
   install/launch OK with tests FAIL — it is not a full pass.

5. **Repository release driver, read-only dry-run — PASS at this exact tip (fresh receipt).**
   Run in an isolated linked worktree at `19dc3a9` on scratch branch `releng/readiness-p26`
   (the driver warns and would push to main; it refuses a detached HEAD by design), with the
   system interpreter first on PATH. Exit **0**. Output, verbatim excerpts:
   `tree: clean at 19dc3a9 on 'releng/readiness-p26'`; `tag: v0.4.0 is free`;
   `auger.py: AUGER_VERSION 0.3 -> 0.4.0`; `CHANGELOG.md: '## Unreleased' (44 bullet(s)) ->
   '## v0.4.0' + fresh '## Unreleased'`; the nine-step plan printed; `DRY RUN — no file was
   changed, no gate ran, no artifact was built, nothing was committed.`;
   `git status --porcelain` empty immediately after (HEAD unmoved). The preflight's only
   network read is a remote tag query; it performs no fetch, so no tracking ref moved. In a
   real cut the **first refusing gate stays step 5** (the full gate arm), which is the red
   measured in reading 1.

6. **Semver census — re-run at this tip** (replaces the carried census; helper
   `conventional-commit-census.py` from the releng skill, base = `v0.3.0`'s remote peel
   `a0e17ab25d7f493948a1321c302574ac579a5ce5`, tip = `19dc3a9`): **678 non-merge commits** —
   `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5, `other_conventional` 378,
   `non_conventional` 17; `recognized_conventional` 283 (a subtotal, not a bucket); bucket sum
   678/678; breaking subjects **0**, breaking footers **0** ⇒ `bump_rule=minor`. Unrecognized
   prefixes: `board` 286, `foreman` 26, `lifecycle` 19, `evidence` 13, `dogfood` 13, `qa` 12,
   `wip` 2, `housekeeping` 1. The +2 over pass 24's 676 is exactly this window's two
   bookkeeping carriers (attributed above), not a new commit class.
   **Proposal carried: v0.4.0 (MINOR) from v0.3.0.** No breaking change ⇒ no major-bump
   confirmation is required and none is requested.

7. **Board records (premise re-measured).** `boardctl validate -C /home/kara/auger` →
   `RESULT: OK (214 warning(s))`; warnings are legacy shapes (missing event ids on old lines,
   benign legacy duplicate id `1`). RELEASE-020/021 remain supportably complete.

8. **Pull request 3 (re-measured).** `state=OPEN`, `mergeable=MERGEABLE`,
   `mergeStateStatus=CLEAN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2` (unchanged since pass 24), base `main`, created
   `2026-12-09T07:15:26Z`, `mergedAt=null` ⇒ **open 10h33m**. Its branch-head gate is green
   (run `48250467987`, a `pull_request` event) — that is branch evidence, **not** green
   candidate CI. PR #2 (`AUG-204` handoff) is OPEN with `mergeStateStatus=DIRTY`; pre-existing
   docs/handoff scope, not release-blocking, not touched.

9. **Deployed-binary staleness — NONE DEPLOYED.** No `auger` on PATH, none at
   `/usr/local/bin/auger`, none at `~/.local/bin/auger`. There is no deployed artifact to
   compare against the candidate (this does not prove absence of every possible install).

## Lineage and ordinal

- Ledger family `/project/auger/releases/2026-12-09/` enumerated in full (not by suffix):
  twenty keys, newest before this fire `auger-releng-2026-12-09-16-52-02` (minted
  16:58:20.511Z); no key carries this tick id, so this is a first fire of this tick, not a
  re-fire.
- Pass 23 (`15-11-11`) and pass 25 (`16-52-02`) are the two key-less / carrier-less fires;
  pass 23's draft was landed by pass 24, pass 25's is landed here.
- Board carriers: `44f7e0d` (pass 24 evidence) and `19dc3a9` (pass 24 board) are the only
  commits after the tip pass 24 measured.

## Blocker order (as the driver's own preflight orders them)

1. step 5 — the full gate arm is red at the tip (run `48345498764`, tally 32); cleared only by
   landing PR #3 and getting the gate green again on `main`;
2. step 1 — the tree must be clean and HEAD at the published tip for a real cut (currently
   true; this pass commits its own artifact and board edits, so the following fire sees a
   clean tree);
3. authorization — an explicit cut instruction for v0.4.0. **Not** the first blocker: naming
   it first would bury the one item a worker can close.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no push of
  product code.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not run the full gate locally: it is exactly the red arm, and the hosted exact-SHA run
  is the receipt; a local duplicate would repeat it under host load.
- Did not re-run the dogfood battery (a QA-lane artifact).
- Did not invoke the release driver in a mutating mode; only its read-only dry-run.

## Mutations in this pass

- Evidence artifact: `.coding-hermes/evidence/releng/2026-12-09-fire26-readiness.md` (this file).
- Inherited draft landed verbatim: `.coding-hermes/evidence/releng/2026-12-09-165202-readiness.md`,
  authored by tick `auger-releng-2026-12-09-16-52-02` (pass 25). It sat in the lane's scratch
  tree, uncommitted and invisible to any board reader.
- Board: RELEASE-019 title + note refreshed for this pass; audit event appended to AUG-225
  recording tally 30 → 32 with the reds of record named.
- DuckBrain ledger record minted for this pass (namespace `auger`, family
  `/project/auger/releases/2026-12-09/`), read back after write.
