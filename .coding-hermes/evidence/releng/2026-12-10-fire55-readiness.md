# auger — releng readiness pass 55

- **Tick:** `auger-releng-2026-12-10-15-14-50`
- **Measured by tick:** auger-releng-2026-12-10-15-14-50
- **Pass:** 55 (predecessor: pass 54, tick `auger-releng-2026-12-10-13-56-09`; two ledger-only fires since — `13-16-18`, `14-56-27` — measured the same decision and minted no carrier)
- **Mode:** verify-only readiness sweep. No tag, no release, no product edit, no build.
- **Decision:** **NO CUT** — carried on an unchanged product tree. Proposed bump `v0.4.0` (minor) carried and still blocked by the exact-SHA hosted red.
- **Rule fired:** unchanged-product-tree carry — the product-path diff against the certified anchor is 0 paths, so the gate verdict is re-measured (CI, tally, gates) and carried, not re-decided. Product-path census is carried at its last measured tip and labelled as such.
- **Window (UTC):** 15:15Z – 15:3xZ, 2026-12-10

## 1. Identity and tip binding

| Item | Value |
|---|---|
| Product checkout | `/home/kara/auger` (Git root). Lane stand-in `/home/kara/.hermes/stand-in/releng-lane/auger` is not a repo (by design); its `.coding-hermes/board` symlinks to the live board. |
| Release-authority remote | `origin git@github.com:coding-hermes/auger.git` (single remote) |
| Forge / default branch | `github.com/coding-hermes/auger` / `main` (from `git ls-remote --symref`) |
| Fetch | `git fetch origin --tags` exit **0**, read directly (no pipeline masking) |
| Candidate / tip | `be1d85bb6e9d4dde86b9fbe5ed9515aef36aefdf` — `HEAD == origin/main`, no `.git/index.lock` |
| Product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| Product-path delta anchor→tip | **0 paths** — `git diff --name-only d53b4a0 be1d85b -- . ':!releng' ':!.coding-hermes' ':!reports' ':!.gitreins'` |
| Commits since pass 54's measured tip | 0 (tip is the same SHA pass 54 measured) |

The shared checkout also carried **uncommitted sibling index state** (see §8): it is not part of the authority tree and is not measured as board content here.

## 2. CI truth — exact SHA, per check-run

Queried as `gh api repos/coding-hermes/auger/commits/<full-sha>/check-runs`; step identity from the job's own step list; counters from that job's log.

| Tip | Run | Job / check-run | Conclusion | Failing step |
|---|---|---|---|---|
| `be1d85b` | `48552306919` (created `2026-12-10T13:04:45Z`) | `149172261914` | **failure** | `run the gate (tests/gate.sh)` |

Job-log counters, this tip: `2 failed, 779 passed, 231 skipped in 107.33s`.

Failing identities (unchanged from passes 49–54):

- `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`
- `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`

Both die `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token`. Mechanism owned by **QA-AUGER-23**. Same failing arm on a product-identical tree ⇒ no new product finding.

**Red of record for this tip:** run `48552306919` / check-run `149172261914`.

**Publisher vs product red:** this is a PRODUCT red on the single gate workflow, not a publisher-preflight red — there is no separate publish workflow to separate out.

### Chronic one-arm tally (unchanged this pass: 91)

Basis: `gh run list --workflow ci.yml --event push --branch main --limit 200`, filtered to runs created after the anchor run's timestamp `2026-12-07T16:59:50Z`.

```
runs 91 / failure 91 / success 0      newest 48552306919 @ be1d85bb, 2026-12-10T13:04:45Z
```

The tally did **not** move this pass (91 → 91): no carrier landed and no push run was created after `13:04:45Z`. It moved 89 → 91 during the pass-53 carriers (`7d5d8a4` run `48552095523`, `be1d85b` run `48552306919`), both product-identical. Because the number is static, **no audit event is owed on AUG-225 this pass** — the owning row already carries the current value.

## 3. Semver census — carried at its measured tip, labelled

Product paths are unchanged, so the census is **carried**, not re-derived: last measured at tip `b39c269` (pass 53), and 0 product paths have changed since.

| Bucket (range `v0.3.0..b39c269`) | Count |
|---|---|
| non-merge commits | **736** |
| feat | 36 |
| fix | 74 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other_conventional (board/evidence/foreman/qa/lifecycle bookkeeping) | 432 |
| non_conventional | 17 |
| breaking subjects / breaking footers | 0 / 0 |

Helper prints `bump_rule=minor`. Three bookkeeping commits have landed since that measured tip (`d03f206`, `7d5d8a4`, `be1d85b`), which raises a whole-range recount to 739 — a bookkeeping count, not shipped behaviour, and it does not change the bump. Proposed release: **`v0.4.0`** (minor), from the 36 feature commits inside the anchor range.

## 4. Gate verdicts

### GitReins — absent at candidate (positive control PASSED)

- `git grep -q <full-tip-sha> refs/gitreins/history` → **rc 1** (no hit).
- Positive control, identical search and pathspec: `git grep -q d53b4a0… refs/gitreins/history` → **rc 0**, hitting `history/2026-12-07/{2337c3e2,28cc7853,39692bf7,97437be2,ade0b42e,ee19bbd3}`. Store is non-empty (355 `verdict.json` paths at `refs/gitreins/history`).
- ⇒ **no candidate-bound verdict exists** — this gate is UNVERIFIED, not green. The anchor's five verdicts grade task-scoped work at `d53b4a0` (all `passed=false`) and are `BOUND-VIA-TREE` task evidence, never release-gate evidence.

### Dogfood — UNVERIFIED

- Newest battery still `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, declaring tree `790f663`.
- On the battery's own product path set (`auger.py tests/ scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md`) the candidate diverges on **6 paths**: `auger.py`, `scripts/bind_row_evidence.py`, `tests/gate.sh`, `tests/test_auger.py`, `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`.
- Basis note: pass 53 reported 8 divergent paths using a wider set that also included `skills/auger-usage/**`. Both readings are non-empty; the difference is the chosen path set, not tree movement.
- ⇒ candidate dogfood coverage **UNVERIFIED** (non-empty surface delta).

### Clean-machine QA — bound by ancestry, but no green coverage

- Battery `auger-qa-2026-12-10-11-47-32` measured `5a4ab6d`; `5a4ab6d` is an ancestor of the tip and the product-path delta `5a4ab6d → be1d85b` is **0 paths** ⇒ binding is `BOUND-VIA-ANCESTOR`.
- It still carries no green gate: its `ci-pass` cell never started a container (`QA-AUGER-27`, act/runc cgroup refusal) and its native cell reds on the same two QA-AUGER-23 token tests.

### Hosted gate at the tip

**RED** (§2). This is the blocking gate.

## 5. Release surface and version hygiene

| Probe | Result |
|---|---|
| Local tags | `v0.3.0`, `v0.2.0` |
| Remote tags | `v0.2.0` → `11e9661…` (peels `f8ab77c`), `v0.3.0` → `74d9c54…` (peels `a0e17ab`) |
| GitHub Releases | `v0.3.0` (latest, `2026-10-22T22:27:48Z`), `v0.2.0` (`2026-09-30T21:47:14Z`) |
| `v0.4.0` | **free** locally and on the forge |
| `AUGER_VERSION` | `"0.3"` (`auger.py:78`) — uncut |
| OpenAPI version | `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`) — uncut |
| `CHANGELOG.md` | `## v0.3` at line 3, `## Unreleased` at line 19, non-empty (bullets present) |
| Deployed binary | `auger` absent from `/usr/local/bin` and `~/.local/bin`; a PATH hit is the repo's own `.venv/bin/auger` (build tree). Broader deployment UNVERIFIED. |

## 6. Repository release tooling (cited, not invoked)

- `scripts/release.sh` — 20600 bytes, executable. Nine ordered steps: 1 preflight · 2 `AUGER_VERSION` bump · 3 CHANGELOG promotion · 4 regenerate `docs/openapi.yaml` · **5 pre-release gates (`tests/gate.sh`, forced full)** · 6 sdist+wheel build · 7 `SHA256SUMS` · 8 release commit + annotated tag · 9 branch/tag push + GitHub release. Refuses at step 1 with exit 2, before any mutation.
- `docs/RELEASE.md` — 7616 bytes, documents the driver and its read-only plan mode.
- No `Makefile`, no `goreleaser.yml`, no root `Dockerfile`: the script is the release path.

**Blocking gate is step 5 and it fires before any build step.** Steps 6–9 remain UNVERIFIED because step 5 fails first. The driver was not invoked this pass (readiness mode; its preflight binds HEAD to the published tip and later steps rewrite the dist tree). The pass-39 read-only dry-run reading remains carried by tree identity: `scripts/release.sh` and `docs/RELEASE.md` are inside the 0-path product window.

## 7. Open blockers (ordered by the driver's own gate order)

1. **Driver step 5 — exact-SHA hosted red.** Run `48552306919` / check-run `149172261914` at `be1d85b`. Sufficient on its own to refuse the cut.
2. **Local Tier-1 commit gate, same cause.** The repository pre-commit hook runs the full `tests/gate.sh`; it is red on the same two tests, so every lane's commit in this repo is red until the fix lands (`RELEASE-023` owns the guard-scope half).
3. **QA-AUGER-23 — owner of the two failing tests.** Remedy exists and is a **merge, not authoring**: PR **#3** (`releng/qa-auger-23-salvage`), head `301d52737fe486511486e248c38d9c83208275b2`, state **OPEN**, `mergeable` **MERGEABLE**, `updatedAt` unchanged since `2026-12-09T07:15:26Z` (≈32.1 h at measurement). PR CI run `48250467987` is **success** at that head. Not landed.
4. **RELEASE-022** — TR-251 completion-gate misfit for `RELEASE-*` readiness rows.
5. **QA-AUGER-27** — clean-machine `ci-pass` cannot start a container (host/harness, no product change).
6. **REVIEW-AUGER-010 (new material, still uncommitted).** A review lane filed a P2 at `14:17Z`: live substrate `/health` reports `embedding.healthy=true` with `provider=none` (embeddings explicitly disabled, keyword search only) while `/recall` and `start` copy claims "semantic"/"embedded". If it lands, it is release-notes "Known issues" material for `v0.4.0`; it is **not yet in the authority tree**.
7. **AUG-225** — owner of the chronic CI arm and its tally (91 now).

## 8. Lane hygiene (this pass)

- **Sibling index state in the shared checkout, left untouched.** The shared checkout's index holds another lane's staged write: `events.jsonl` line `952` (`REVIEW-AUGER-010` `task_created`) plus `tasks.jsonl` additions (`REVIEW-AUGER-010` row, `QA-AUGER-27` metadata refresh with `updated_at 14:43:48Z`). It is **not** at the authority tip (`be1d85b`) and is therefore not counted as board state in this artifact. It was not staged, altered, committed or discarded by this pass. Every write below was made in an isolated linked worktree at the authority tip so that index could not be swept into this lane's carriers.
- **Local gate receipt — carried, not re-run.** The full Tier-1 guard costs ≈938 s and is red for the pre-existing product cause. Its pass-53 receipt stands on a product-identical tree (0-path delta vs the same anchor): `2 failed, 1006 passed, 4 skipped in 938.08s`, log `.gitreins/logs/guard-20261210T130204.198552Z.log`, same two token tests. This pass therefore commits carriers with the hook bypassed and discloses it here, per the repo's established trap (`references/auger-gate-and-crash-trail.md`).
- **Contention census:** quiet — no runner owns the checkout, the only checkout-cwd hits are long-lived servers (probe targets), and the newest wave manifest (`.coding-hermes/waves/auger-2026-09-26-02-49-00-nudge2.json`, mtime 2026-12-07) names no worktree.
- **Board census at the authority tree `be1d85b`:** 351 rows (30 pending / 2 blocked / 1 review / 314 complete / 4 done); max numeric event id **951** before this pass's writes.
- **Barrier rows 351 vs 352:** the shared working copy shows 352 rows only because of the uncommitted sibling row above; the authority tree is 351.

## 9. Decision

**NO CUT.** Wave budget **0 of 2** spent. There is no dispatchable work this lane may own: the single attributable red is owned by pending `QA-AUGER-23` whose remedy is an open mergeable PR (#3), and the merge is a product-side landing outside a verify-only satellite's boundary. No new `RELEASE-*` row is filed — nothing measured here is new work. The rolling row `RELEASE-019` is refreshed in the same charge so its candidate/tally/CI bindings stop lagging two passes behind.

## 10. Ledger

| Field | Value |
|---|---|
| Artifact | `.coding-hermes/evidence/releng/2026-12-10-fire55-readiness.md` |
| Candidate | `be1d85bb6e9d4dde86b9fbe5ed9515aef36aefdf` |
| CI | run `48552306919` / check-run `149172261914` — failure |
| Tally | 91 runs / 91 failure / 0 success (unchanged this pass) |
| Pass | 55 |
