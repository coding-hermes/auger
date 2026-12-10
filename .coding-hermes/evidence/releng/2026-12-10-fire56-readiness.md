# auger — releng readiness pass 56

- **Tick:** `auger-releng-2026-12-10-15-41-50`
- **Measured by tick:** auger-releng-2026-12-10-15-41-50
- **Pass:** 56 (predecessor: pass 55, tick `auger-releng-2026-12-10-15-14-50`, carrier `bcd3a15`)
- **Mode:** verify-only readiness sweep. No tag, no release, no product edit, no build, no dry-run invocation.
- **Decision:** **NO CUT** — carried on an unchanged product tree. Proposed bump `v0.4.0` (minor) carried; blocked by a red exact-SHA gate and by an environment-blocked publisher preflight.
- **Rule fired:** unchanged-product-tree carry (0 product paths changed), plus the re-measure duties that survive a carry: exact-SHA CI, the chronic one-arm tally (moved this pass), the publisher's own first gate (re-probed, not carried), release surface, and the durable board bindings that had lagged one pass behind.
- **Window (UTC):** 15:41Z – 16:0xZ, 2026-12-10

## 1. Identity and tip binding

| Item | Value |
|---|---|
| Product checkout | `/home/kara/auger` (Git root). Lane stand-in `/home/kara/.hermes/stand-in/releng-lane/auger` is not a repo (by design); its `.coding-hermes/board` symlinks to the live board. |
| Release-authority remote | `origin git@github.com:coding-hermes/auger.git` (single remote — no mirror hop) |
| Forge repository | `github.com/coding-hermes/auger`, default branch `main` |
| Fetch | `git fetch origin --tags` exit **0**, read directly (no pipeline masking) |
| Candidate / tip | `646cb4809b132c9a0ad011d4b6c2ec7b1ebd39ea` — `HEAD == origin/main`, clean tree, no `.git/index.lock` |
| Product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| Product-path delta pass-55 tip → tip | **0 paths** — `git diff --name-only be1d85b 646cb48 -- . ':!releng' ':!.coding-hermes' ':!reports' ':!docs/release-readiness'` exit 0, empty |
| Product-path delta anchor → tip | **0 paths** (same pathspecs) |
| Commits since pass 55 measured tip | 1 — `646cb48` `board(auger): PM pass — file AUG-226 …, record AUG-185 landedness probe` (bookkeeping; touches only `.coding-hermes/board/{tasks,events}.jsonl`) |

Because the product subtree is byte-identical to the tree pass 55 certified, every product gate below is
**re-measured where it is cheap and stable** (CI, tally, publisher probe, release surface) and
**carried, labelled with its measured endpoint**, where it is expensive or unchanged (census, dogfood).

## 2. CI truth — exact SHA, per check-run

Queried as `gh api repos/coding-hermes/auger/commits/<full-sha>/check-runs`; step identity from the job's
own step list; counters from that job's log (`jobs/<id>/logs`; `gh run view --log-failed` returned an empty
body again this pass, the documented trap).

| Tip | Run | Check-run / job | Conclusion | Failing step |
|---|---|---|---|---|
| `646cb48` | `48580833508` (created `2026-12-10T15:28:48Z`) | `149273805028` | **failure** | `run the gate (tests/gate.sh)` |

Job-log counters, this tip: `2 failed, 779 passed, 231 skipped in 109.61s (0:01:49)` — byte-identical shape
to runs `48552306919` (pass 55), `48543207305`, `48543006956` and every run since `47864450775`.

Failing identities (unchanged across passes 49–55):

- `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`
- `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`

Both die `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`.
Mechanism owned by pending **QA-AUGER-23**. Same arm on a product-identical tree ⇒ tally extension, not a
new product finding.

Other arms in the same job: `reject board shrink in the checked-out commit (AUG-194)` **success**,
`test board shrink guard` **success**, lint inside the gate **passed**, `docs-check` and both live arms
**skipped by name** (AUGER_CI=1). A hosted green here would never mean the live arms passed; the run is red
regardless.

**Red of record for this tip:** run `48580833508` / check-run `149273805028`.

**Workflow triggers:** `push` to `main` and `pull_request` only — no tag trigger (RELEASE-015, complete), so
a `v*` tag mints no CI run and "green on the tag commit" can only be inherited.

### Chronic one-arm tally — MOVED this pass: 94

Basis: `gh run list --workflow ci.yml --event push --branch main --limit 100`, filtered to runs created after
the window anchor `2026-12-07T16:59:50Z`.

```
runs 94 / failure 94 / success 0      newest 48580833508 @ 646cb48, 2026-12-10T15:28:48Z
```

Three push runs landed since pass 55 measured 91 — `48579152924` @ `112e761` (15:20:58Z), `48580165823` @
`bcd3a15` (15:25:40Z), `48580833508` @ `646cb48` (15:28:48Z). All three are bookkeeping carriers with a
0-path product delta, so this is a **tally extension on the same arm, not a new failure class**. Because the
number moved, an audit event is owed on the owning row `AUG-225` — appended in the same carrier as this
artifact (event `956`; event `955` is this row's own `task_updated` event).

## 3. Semver census — re-derived at this tip

Product paths are unchanged, but the census is cheap and the range endpoint moved, so it was **recounted**
rather than carried (avoids the "carried count beside a new tip" ambiguity):

| Bucket (range `v0.3.0` peel `a0e17ab` → `646cb48`, non-merge) | Count |
|---|---|
| non-merge commits | **743** |
| feat | 36 |
| fix | 74 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other_conventional (board 320, evidence 40, foreman 26, lifecycle 19, dogfood 13, qa 12, wip 2, housekeeping 1) | 439 |
| non_conventional | 17 |
| recognized_conventional (subtotal) | 287 |
| breaking subjects / breaking footers | **0 / 0** |
| helper `sum_check` | 743 (reconciled) |

Helper prints `bump_rule=minor`. 743 vs pass 53's 736 at `b39c269` is exactly the seven bookkeeping carriers
that have landed since (`4d25047`, `b39c269`, `7d5a…`, `c39de54`, `5a4ab6d`, `be1d85b`, `7d5d8a4`, `646cb48`
class — all board/evidence paths). **feat count is unchanged at 36**, so the proposal does not move:
**`v0.4.0` (minor)**. No breaking marker; absence of breaking markers is not proof of API compatibility.

## 4. Gate verdicts

### GitReins — absent at candidate (positive control PASSED)

- `git grep -l 646cb48… refs/gitreins/history` → **rc 1**, 0 hits (exit status captured to a file, not a
  truncating pipeline).
- Positive control, identical search and pathspec: `git grep -l d53b4a0… refs/gitreins/history` → **rc 0**,
  **16 files**. `refs/gitreins/history` carries **355** `verdict.json` paths — the store is non-empty, so the
  absence search demonstrably works.
- ⇒ **no candidate-bound verdict exists**: this gate is **UNVERIFIED, not green**. The anchor's verdicts grade
  task-scoped work at `d53b4a0` (all `passed=false`) and remain `BOUND-VIA-ANCESTOR` task evidence, never
  release-gate evidence.

### Dogfood — UNVERIFIED (carried, unchanged product tree)

- Newest product-walk battery remains `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, declaring
  tree `790f663`.
- On the battery's own product path set (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/
  docs/openapi.yaml docs/VERBS.md`) the candidate diverges on **6 paths**: `auger.py`,
  `scripts/bind_row_evidence.py`, `tests/gate.sh`, `tests/test_auger.py`,
  `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`.
- ⇒ candidate dogfood coverage **UNVERIFIED** (non-empty surface delta). A clean-install QA battery does not
  upgrade the product-walk gate by class.

### Clean-machine QA — bound by ancestry, still no green coverage

- Battery `auger-qa-2026-12-10-11-47-32` measured `5a4ab6d`; product-path delta `5a4ab6d → 646cb48` is
  **0 paths** ⇒ `BOUND-VIA-ANCESTOR`.
- It contributes no green gate: its `ci-pass` cell never started a container (`QA-AUGER-27`, act/runc cgroup
  refusal) and its native cell reds on the same two QA-AUGER-23 token tests.

### Hosted gate at the tip — RED

See §2. This is the gate that refuses the cut.

## 5. Release surface and version hygiene

| Probe | Result |
|---|---|
| Local tags | `v0.3.0`, `v0.2.0` |
| Remote tags (`git ls-remote --tags origin`) | `v0.2.0` → `11e9661a…` (peels `f8ab77cd…`), `v0.3.0` → `74d9c54c…` (peels `a0e17ab25d…`) |
| GitHub Releases | `v0.3.0` (**Latest**, `2026-10-22T22:27:48Z`), `v0.2.0` (`2026-09-30T21:47:14Z`) |
| `v0.4.0` | **free** locally and on the forge — no sibling publication |
| `AUGER_VERSION` | `"0.3"` (`auger.py:78`, read at the tip commit) — uncut |
| OpenAPI version surfaces | `info.version: 0.1.0`, `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:10-11`) — uncut |
| `CHANGELOG.md` | `## v0.3` (line 3, documents the 2026-10-22 tag), `## Unreleased` (line 19) non-empty |
| Deployed binary | `auger` absent from `/usr/local/bin` and `~/.local/bin`; not on PATH at all this pass — deployed provenance **UNVERIFIED** (worse than pass 55, which saw the build-tree venv entry) |

## 6. Repository release tooling (cited, not invoked)

- `scripts/release.sh` — executable, nine ordered steps: 1 preflight · 2 `AUGER_VERSION` bump · 3 CHANGELOG
  promotion · 4 regenerate `docs/openapi.yaml` · **5 pre-release gates (`tests/gate.sh`, forced full)** ·
  6 sdist+wheel build · 7 artifact digests · 8 release commit + annotated tag · 9 branch/tag push + GitHub
  release.
- `docs/RELEASE.md` — documents the driver and its read-only plan mode.
- No `Makefile`, no `goreleaser.yml`, no root `Dockerfile`: the script is the release path.
- The driver was **not invoked** this pass (readiness mode; its preflight binds HEAD to the published tip and
  later steps rewrite the dist tree).

### Correction: the publisher's FIRST gate refuses on this host (supersedes the carried preflight PASS)

Fresh probe of the driver's own step-1 preflight condition: the release interpreter's build-package probe
**refuses** — rc 1, `No module named build.__main__; 'build' is a package and cannot be directly executed`
(interpreter resolves to the hermes-managed venv). The script's step 1 raises
`'python3 -m build' is unavailable (pip install build)` on exactly that signature.

- This **supersedes** the `driver_preflight: PASS` binding carried in `RELEASE-019`'s structured detail, which
  traced back to the pass-39 read-only dry-run and contradicted the refusal signature measured by fires 9–13.
- It is **interpreter provisioning, not a product defect**, and it is **environment-coupled**: the tree did not
  change, only which interpreter `PATH` resolves to. It is not filed as a repo row.
- Consequence for the blocker order: **step 1/9 is now the first refusing gate**, ahead of step 5, because the
  driver dies before it can even evaluate the pre-release gates. Steps 2–9 are UNVERIFIED (never reached).

## 7. Open blockers (ordered by the driver's own gate order)

1. **Driver step 1/9 — preflight build-package probe refuses** on the release interpreter (§6). First in
   order; provisioning work for whoever owns the release host, not a product change.
2. **Driver step 5/9 — exact-SHA hosted red.** Run `48580833508` / check-run `149273805028` at `646cb48`,
   2 failed / 779 passed / 231 skipped. Sufficient on its own to refuse the cut.
3. **Local Tier-1 commit gate, same product cause.** The repo pre-commit hook runs the full `tests/gate.sh`,
   red on the same two tests; carried receipt from pass 53 on a product-identical tree
   (`2 failed, 1006 passed, 4 skipped in 938.08s`, log `guard-20261210T130204.198552Z.log`). `RELEASE-023`
   owns the guard-scope half.
4. **QA-AUGER-23 — owner of the two failing tests.** Remedy is a **merge, not authoring**: PR **#3** head
   `301d52737fe486511486e248c38d9c83208275b2`, state **OPEN**, `mergeable` **UNKNOWN** (GitHub lazy compute —
   not a conflict signal; passes 52/55 read MERGEABLE), `updatedAt` unchanged since `2026-12-09T07:15:26Z`
   (≈32.6 h at measurement). Not landed. Stranded WIP worktrees `auger-QA-AUGER-23` / `-24` / `auger-AUG-174-R2`
   still sit at base `5b6c9dc` with zero commits past it.
5. **RELEASE-022** — TR-251 completion-gate misfit for `RELEASE-*` readiness rows.
6. **QA-AUGER-27** — clean-machine `ci-pass` cannot start a container (host/harness, no product change).
7. **AUG-225** — owner of the chronic CI arm and its tally (now **94**).
8. **REVIEW-AUGER-010 — LANDED since pass 55 (now in the authority tree).** Row `updated_at`
   `2026-12-10T14:45:01Z`: live substrate reports embeddings disabled (`provider=none`) while `/recall` and
   `start` copy claims "semantic"/"embedded". Release-notes **Known issues** material for `v0.4.0`; pass 55
   correctly listed it as uncommitted, and that caveat is now closed.
9. **AUG-226 (new, `15:26:23Z`)** — two complete rows stand on judge verdicts reading `passed=false`
   (AUG-219 run `97437be2`, AUG-223 run …). Board-integrity material; it also belongs in the Known-issues
   section insofar as it qualifies the evidence behind closed rows.

## 8. Lane hygiene (this pass)

- **Isolated write worktree.** All writes were made in a detached linked worktree
  (`/home/kara/.hermes/cache/scratch/auger-releng-fire56`) pinned to the authority tip `646cb48`, so sibling
  index state in the shared checkout could not be swept into this lane's carriers. The shared checkout stayed
  clean; nothing was staged, restored, or discarded there.
- **Local gate — carried, not re-run.** The full Tier-1 guard costs ≈938 s and is red for the pre-existing
  product cause; its pass-53 receipt stands on a product-identical tree. Carriers are committed with the hook
  bypassed and disclosed, per the repo's established gate trap.
- **Contention census — quiet.** `contention-census.sh` reports no runner naming the checkout; the only
  `/proc/*/cwd` hits are this session's own adjacent helper processes (no `comm` matches a guard, test binary,
  or build). The newest wave manifest the script can see names no worktree.
- **Board census at the authority tree `646cb48`:** **353** rows (32 pending / 2 blocked / 1 review /
  314 complete / 4 done); max numeric event id **954** before this pass's writes. Pass 55 read 351 rows /
  30 pending — the +2 are `REVIEW-AUGER-010` (now committed) and `AUG-226`.
- **`scripts/release.sh` probe result is environment-coupled** and was recorded as such (§6) rather than as a
  repo defect; no row filed for it.

## 9. Decision

**NO CUT.** No tag, no Release, no version-surface change, no artifact build. Wave budget **0 of 2** spent:
the only attributable red is owned by pending `QA-AUGER-23` whose remedy is an open PR (#3), and landing a
product merge is outside a verify-only satellite's boundary; the preflight refusal is host provisioning.

Nothing measured this pass is new work, so **no new `RELEASE-*` row is filed**. The rolling row `RELEASE-019`
is refreshed so its structured bindings (candidate, CI ids, tally, census, preflight) stop describing pass 55,
and the tally movement 91 → 94 is recorded as an audit event on the owning row `AUG-225`.

## 10. Ledger

| Field | Value |
|---|---|
| Artifact | `.coding-hermes/evidence/releng/2026-12-10-fire56-readiness.md` |
| Candidate / tip | `646cb4809b132c9a0ad011d4b6c2ec7b1ebd39ea` |
| CI | run `48580833508` / check-run `149273805028` — failure (2 failed / 779 passed / 231 skipped) |
| Tally | 94 runs / 94 failure / 0 success (**moved** 91 → 94) |
| Census | 743 non-merge, feat 36 / fix 74, 0 breaking → minor `v0.4.0` |
| Pass | 56 |
