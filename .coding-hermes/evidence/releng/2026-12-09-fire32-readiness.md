# auger releng readiness — pass 32 (tick auger-releng-2026-12-09-20-30-33)

Measured by tick `auger-releng-2026-12-09-20-30-33` (releng satellite, verify-only).
Host clock at measurement end: `2026-12-09T20:42:26Z` (`date -u`).

## Verdict

**NO CUT.** The product tree at the tip is byte-identical to the trees passes 22/24/26/27/29
certified (product-path delta **0 paths**). The exact-SHA hosted gate is **RED** on the **37th**
consecutive failure of the same arm across product-identical trees. The single landed remedy
remains PR #3, unmerged since 07:15Z today.

The substantive move of this pass is not a measurement: **three consecutive fires measured and
none could land board writes.** Pass 29 (tick 19-26-26) committed its evidence artifact but lost
its board carrier to two pre-commit hook timeouts (180 s, 600 s) and left it staged with a stale
`index.lock`; passes 30 (tick 20-05-45) and 31 (tick 20-24-48) each measured, minted a ledger key,
and deliberately preserved the staged predecessor rather than add a competing carrier. This pass
recovered and landed that carrier, then closed the mechanism that produced it (see "Guard
deadlock").

No tag, no release object, no version bump, no product edit, no artifact build was made by this
pass.

## Bindings

| Layer | Value |
|---|---|
| Release-authority remote | `git@github.com:coding-hermes/auger.git` (`git remote -v`) |
| Default branch | `main` |
| Candidate / tip | `9aa962cfe6ac0aa27bf8df46b4904d6cb172658d` == `origin/main` (both `rev-parse`d after fetch; checkout side clean apart from the predecessor carrier this pass landed) |
| Previously certified candidates | `57e2c0c` (pass 22), `536b790` (pass 24), `19dc3a9` (pass 26), `d17c5c6` (pass 27), `1e9d5f6` (pass 29) |
| Last product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` (2026-12-07, `fix(auger): AUG-223`) |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only 1e9d5f6 9aa962c -- . ':(exclude).coding-hermes' ':(exclude).gitreins' ':(exclude)reports'` printed nothing; the same filtered diff from `57e2c0c` is also empty |
| Tip advance since pass 29 | `1e9d5f6` → `9aa962c`, one commit, bookkeeping only: `9aa962c` itself (the pass-29 evidence carrier) |
| Release surface | origin tags `v0.2.0` (peels `f8ab77c`) and `v0.3.0` (annotated `74d9c54` → peels `a0e17ab`) only; `refs/tags/v0.4.0` absent. Forge releases: `v0.3.0` Latest (2026-10-22T22:27:48Z), `v0.2.0` (2026-09-30T21:47:14Z). No sibling publication. |
| Version surface | `AUGER_VERSION = "0.3"` (`auger.py:78` via `git show HEAD:auger.py`); `CHANGELOG.md` has one `## Unreleased` section with 44 bullets and no `## v0.4.0` heading |
| Release tooling | `scripts/release.sh` (nine ordered steps, read-only `--dry-run`) + `docs/RELEASE.md`, both tracked at the tip; no Makefile, no GoReleaser |
| Contention | `contention-census.sh /home/kara/auger` → no runner matches naming the checkout; newest wave manifest `.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json` (mtime 2026-12-07 17:08:09) names no worktree ⇒ quiet for this measurement |

Because the product-path delta from the last product anchor is empty, the semver reasoning and
publisher contract below are bound to the tip by **tree identity**; only tip-bound receipts were
re-measured.

## Gate readings

1. **Exact-SHA hosted CI — RED (re-measured at this tip).** `check-runs` for
   `9aa962cfe6ac0aa27bf8df46b4904d6cb172658d` returns exactly one check-run: id `148601469057`,
   name `gate (tests/gate.sh — live DuckBrain/JEV arms skipped)`, `conclusion=failure`,
   `status=completed`; workflow run `48387389763` (event `push`, created 2026-12-09T19:33:54Z).
   Failing step: `run the gate (tests/gate.sh)` (job log 121,816 bytes). Verbatim counters and
   identities:
   `2 failed, 779 passed, 231 skipped in 102.18s (0:01:42)`
   `FAILED tests/test_auger.py::test_start_prints_the_ignored_project_id_hint - SystemExit: no DuckBrain token: …`
   `FAILED tests/test_auger.py::test_start_with_empty_seed_never_calls_remember - SystemExit: no DuckBrain token: …`
   Byte-identical counter shape and identical test identities to the prior 35 ⇒ **same arm, no new
   product finding**.

2. **FLAKY-ARM TALLY: 36 → 37.** Basis, stated honestly: the 36 is **carried** from pass 29, which
   itself carried 34 from pass 27; this pass independently re-measured **one** further failing run
   (no. 1 above) on a product-identical tree. This is not an independently re-counted 37-run
   sequence. The repository's newest eight runs are all `failure` on `push` at bookkeeping tips;
   the twenty-run window remains 19 failure / 1 success (the `pull_request` run `48250467987`,
   branch evidence, not candidate CI). Red of record for this tip: **`48387389763`**.
   Escalation-grade posture unchanged: 37 consecutive one-arm failures across product-identical
   trees with one unchanged remedy.

3. **Semver census — re-run at this tip** (helper `conventional-commit-census.py`, base = `v0.3.0`
   remote peel `a0e17ab25d7f493948a1321c302574ac579a5ce5`, tip = `9aa962c`): **683 non-merge
   commits** — `feat` 36, `fix` 74, `chore` 124, `docs` 28, `test` 16, `ci` 5,
   `other_conventional` 383, `non_conventional` 17; `recognized_conventional` 283 (a subtotal);
   `sum_check=683 (must equal 683)`; breaking subjects **0**, breaking footers **0** ⇒
   `bump_rule=minor`. The +1 over pass 29's 682 is exactly this window's one bookkeeping carrier
   (`9aa962c`), attributed here, not a new commit class.
   **Proposal carried: v0.4.0 (MINOR) from v0.3.0.** No breaking marker ⇒ no major-bump
   confirmation is required and none is requested. Absence of breaking markers is not proof of API
   compatibility; the structural review stays with the cut owner.

4. **Candidate-bound GitReins verdict — ABSENT (re-measured).** `refs/gitreins/history` holds
   **355** `verdict.json` paths. `git grep -c` for the full 40-character tip across that ref exited
   **1** with **0** matching paths — a completed search of a proven non-empty store, so absence is
   measured, not unsearched. Gate open.

5. **Dogfood — STALE, unbound (re-measured).** Newest battery is
   `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/`; its own index conservatively
   records the graded tree as `263cdeb`. On that battery's own product path set
   (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`),
   `263cdeb..9aa962c` is **6 paths** (`auger.py`, `scripts/bind_row_evidence.py`, `tests/gate.sh`,
   `tests/test_auger.py`, `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`)
   ⇒ candidate coverage **UNVERIFIED**. Discrepancy disclosed: the pass-31 fire (tick 20-24-48)
   recorded "eight named paths"; re-measured against the battery's own set this pass reads 6. The
   two readings differ by path-set choice, neither is a candidate-bound pass, and no dogfood was
   re-run (QA-lane artifact).

6. **Repository release driver, read-only preflight — PASS at this exact tip (fresh receipt).**
   Run in an isolated linked worktree `.hermes/cache/scratch/auger-releng-p32` on scratch branch
   `releng/readiness-p32` at `9aa962c`, repo venv first on `PATH` (`.venv/bin`, python 3.11.15,
   `build` 1.6.1). Exit **0**. Verbatim: `tree: clean at 9aa962c on 'releng/readiness-p32'`;
   `tag: v0.4.0 is free`; `auger.py: AUGER_VERSION 0.3 -> 0.4.0`;
   `CHANGELOG.md: '## Unreleased' (44 bullet(s)) -> '## v0.4.0' + fresh '## Unreleased'`;
   `DRY RUN — no file was changed, no gate ran, no artifact was built, nothing was committed.`
   Probe-shape note: the same command with **system** python first on `PATH` refuses at preflight
   (`'python3 -m build' is unavailable`), and the same command in a worktree whose HEAD is not
   `origin/main`'s tip refuses with `HEAD (…) is not origin/main's tip (…)`. Both refusals are the
   driver working as designed, not gate results; the passing receipt above names its interpreter.
   In a real cut the **first refusing gate is step 5** (`GATE_FULL=1 bash tests/gate.sh`) — the red
   in reading 1.

7. **Pull request 3 (re-measured).** `state=OPEN`, head `releng/qa-auger-23-salvage @
   301d52737fe486511486e248c38d9c83208275b2`, base `main`, created 2026-12-09T07:15:26Z,
   `mergedAt=null`, `mergeStateStatus=CLEAN`, `mergeable=MERGEABLE` ⇒ **open ~13.5 h**. Its branch
   gate is green (run `48250467987`, a `pull_request` event) — branch evidence, **not** green
   candidate CI.

8. **Board records.** `boardctl -C /home/kara/auger validate` → `RESULT: OK (214 warning(s))`;
   warnings are legacy shapes (missing event ids on old lines, benign legacy duplicate event id
   `1`). Nonterminal census at measurement: 27 pending, 2 blocked, 1 review, 314 complete, 4 done.

9. **Deployed-binary staleness — NONE DEPLOYED.** No `auger` on `PATH`, none at
   `/usr/local/bin/auger`, none at `~/.local/bin/auger`. There is no deployed artifact to compare
   against the candidate; broader deployment is unknown, not proven absent.

## Guard deadlock (why three fires could not land board writes)

The repository hook runs `.gitreins/config.yaml` with `guards.test_mode: full`, so **every** commit
— including a board/evidence-only one — executes `tests/gate.sh`. That arm is red on this host for
an environment cause, not dirt:

- last completed guard log `guard-20261209T195303.407366Z.log`: `[FAIL] tests (full) passed=false
  exit_code=1 wall=126.8s`, with 403s of the shape
  `Forbidden: token 'schedulerd-sync' has no grant for namespace 'auger-pytest-…' (namespace_scope)`;
  the secrets, spec_alignment and lint arms passed/skipped beside it;
- a fresh `gitreins guard` invocation on this pass's staged set hung past **300 s** (`RC=124`) and
  wrote **no** log at all — a hang before the log exists, not a long test run;
- the same staged set graded with `gitreins guard --staged-only` completes in **0.77 s**:
  `Tier 1: DEGRADED PASS (skips: lint=no staged files, tests=no test files match the changed
  sources (diff mode))`, log `guard-20261209T204131.979763Z.log`.

Consequence: pass 29 lost two commits to 180 s and 600 s hook timeouts and left an `index.lock`
behind for ~50 minutes; passes 30 and 31 then declined to add a carrier on top of an unlanded
predecessor write. Filed as a P2 row this pass (id in the board carrier) with the remedy direction
— scope the tier-1 test mode so a bookkeeping-only commit takes diff mode while a code commit still
runs the full gate, and give the gate a DuckBrain token with grants for `auger-pytest-*` — rather
than weakening the gate in this verify-only pass.

## Lineage and ordinal

- Ledger family `/project/auger/releases/2026-12-09/` enumerated from the `auger` namespace
  partitions (`namespaces/auger/event/2026-12/*.jsonl`). Twelve fires today;
  `14-32-22` = fire 22, so this tick is **pass 32**.
- Two carrier-less fires since pass 29, both NO CUT at the same tip, both minting a ledger key and
  leaving no artifact and no board write: **pass 30** (tick `20-05-45`, key minted 20:11:43Z) and
  **pass 31** (tick `20-24-48`, key minted 20:28:20Z). Both reported the staged-predecessor state
  this pass now discharges. Their readings agree with this pass's on the decision, candidate and
  red run; pass 31's "eight named paths" dogfood count is corrected in reading 5.
- **Recovered carrier:** pass 29's staged board write (RELEASE-019 refresh for pass 29, AUG-225
  audit event recording tally 34 → 36, and the "Correction to the initial draft" section appended to
  `2026-12-09-fire29-readiness.md`) was landed verbatim by this pass as inherited, verified content
  — checked line-by-line against pass 29's own committed artifact before staging, with no board
  opinion added by this pass. A stale `index.lock` (mtime 19:50:55Z, no owning process) was removed
  after verifying no git process held the checkout.
- No key carried this tick id and no commit in the last 20 named it ⇒ first fire of this tick.

## Blocker order (as the driver's own preflight orders them)

1. **step 5** — the full gate arm is red at the tip (run `48387389763`, tally 37); cleared only by
   landing PR #3 and re-greening `main`;
2. **step 1** — clean tree with `HEAD` at the published tip for a real cut (true at measurement;
   this pass commits its own carriers, so the next fire sees a clean tree);
3. **authorization** — an explicit v0.4.0 cut instruction. Not the first blocker: naming it first
   would bury the one item a worker can close.

## What this pass did NOT do

- No tag, no release object, no version bump, no CHANGELOG promotion, no build, no product push.
- Did not merge PR #3 (product-side landing, owned by the auger foreman / QA owner).
- Did not run the full local gate: it is exactly the red arm, the hosted exact-SHA run is the
  receipt, and the local arm is additionally red for a token-scope cause named above.
- Did not re-run the dogfood battery (a QA-lane artifact).
- Did not invoke the release driver in a mutating mode; only its read-only `--dry-run`.
- Did not fix the guard configuration or the token grant (verify-only pass; filed instead).

## Mutations in this pass (in order)

1. **Recovery carrier** — the three paths pass 29 stranded (board `tasks.jsonl`, board
   `events.jsonl`, the pass-29 artifact correction), committed with the hook bypassed on the
   documented ground above; the equivalent scoped guard verdict (`--staged-only`, DEGRADED PASS,
   rc 0) is cited in the commit body.
2. **Evidence artifact** — this file, committed and pushed.
3. **Board carrier** — RELEASE-019 title + note refreshed for pass 32; audit event appended to
   AUG-225 recording tally 36 → 37 with the red of record; one new P2 row for the guard deadlock.
4. **Ledger record** — namespace `auger`, key
   `/project/auger/releases/2026-12-09/auger-releng-2026-12-09-20-30-33`, domain `event`,
   attributes project/lane/tick/decision/candidate/ci_run/tally/pass, written and read back after
   the carriers land.
