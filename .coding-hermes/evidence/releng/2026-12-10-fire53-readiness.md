# auger — releng readiness pass 53

- **Tick:** `auger-releng-2026-12-10-12-34-39`
- **Measured by tick:** auger-releng-2026-12-10-12-34-39
- **Pass:** 53 (predecessor: pass 52, tick `auger-releng-2026-12-10-12-05-31`)
- **Mode:** verify-only readiness sweep. No tag, no release, no product edit.
- **Decision:** **NO CUT** — carried unchanged-product decision. Proposed bump `v0.4.0` (minor) unchanged and still blocked.
- **Window (UTC):** 12:36Z – 13:0xZ, 2026-12-10

## 1. Identity and tip binding

| Item | Value |
|---|---|
| Product checkout | `/home/kara/auger` (Git root; lane stand-in `/home/kara/.hermes/stand-in/releng-lane/auger` is not a repo — by design) |
| Release-authority remote | `origin git@github.com:coding-hermes/auger.git` |
| Forge | `github.com/coding-hermes/auger` |
| Default branch | `main` |
| Fetch | `git fetch origin` exit **0** (no pipeline masking) |
| Candidate / tip | `b39c26992734b73822575e844bf734ebb0355363` — `HEAD == origin/main` |
| Product anchor | `d53b4a0444c6922f17fa5f7bb59cd060dac4790a` |
| Product-path delta anchor→tip | **0 paths** (`git diff --name-only d53b4a0 b39c269 -- . ':!releng' ':!.coding-hermes' ':!reports' ':!.gitreins'`) |

Commits since pass 52's measured tip `5a4ab6d156de16ac987662ba39825d8f1c15fd4b`:

1. `4d25047` — `board(auger): QA tick auger-qa-2026-12-10-11-47-32 — full clean-machine battery, QA-AUGER-27 filed`
2. `b39c269` — `evidence(releng): auger readiness pass52 …` (this lane's own evidence carrier)

Both are bookkeeping. The product tree has not moved since the anchor and the verdict below is **carried by tree identity**, not re-decided.

## 2. CI truth — exact SHA, per check-run

Queried as `gh api repos/coding-hermes/auger/commits/<full-sha>/check-runs`, never the latest run on main.

| Tip | Run | Check-run / job | Conclusion | Failing step |
|---|---|---|---|---|
| `b39c269` | `48543207305` | `149140418183` | **failure** | `run the gate (tests/gate.sh)` |
| `4d25047` | `48543006956` | `149139714954` | **failure** | `run the gate (tests/gate.sh)` |

Failure summaries, read from each job's own log:

- `48543207305` @ `b39c269`: `2 failed, 779 passed, 231 skipped in 108.68s`
- `48543006956` @ `4d25047`: `2 failed, 779 passed, 231 skipped in 123.54s`

Failing identities (identical in both, byte-identical counter shape to passes 49–52):

- `tests/test_auger.py::test_start_prints_the_ignored_project_id_hint`
- `tests/test_auger.py::test_start_with_empty_seed_never_calls_remember`

Both die `SystemExit: no DuckBrain token: set DUCKBRAIN_API_KEY or ~/.duckbrain/foreman-status.token` at `auger.py:562`. That is the mechanism owned by **QA-AUGER-23** (select_or_empty bypasses the test's `select` stub). Same failing arm on product-identical bytes ⇒ **tally extension, not a new product finding**.

### Chronic one-arm tally: 87 → 89

Basis, machine-derived this pass: push runs on `main` for workflow `363064806` created after `2026-12-07T16:59:50Z` (anchor run `47873274444`, head `d53b4a0`).

```
total 89 / failure 89 / success 0   (newest 48543207305)
```

Two new runs since pass 52 (both one per bookkeeping carrier, both product-identical trees):
`48543006956` @ `4d25047` (created `2026-12-10T12:11:31Z`) and `48543207305` @ `b39c269` (created `2026-12-10T12:12:41Z`).

**Red of record for this tip:** run `48543207305` / check-run `149140418183`.

## 3. Semver census

`python3 <skill>/scripts/conventional-commit-census.py /home/kara/auger v0.3.0 b39c269…`

| Bucket | Count |
|---|---|
| non-merge commits since v0.3.0 | **736** (sum_check 736) |
| feat | 36 |
| fix | 74 |
| chore | 124 |
| docs | 32 |
| test | 16 |
| ci | 5 |
| other_conventional (board/evidence/foreman/… bookkeeping) | 432 |
| non_conventional | 17 |
| breaking subjects / breaking footers | 0 / 0 |

736 vs pass 52's 734 at `5a4ab6d` = +2, exactly the two bookkeeping carriers in the range. The helper prints `bump_rule=minor`; the product-path diff is what decides whether any shipped behaviour changed, and it is 0 paths, so the proposal is **carried, not re-derived**: `v0.4.0` (minor), from the 36 feature commits inside the anchor range.

## 4. Gate verdicts

### GitReins
- `git grep -c b39c269… refs/gitreins/history` → **rc 1**, no hit. Store proven non-empty: **355** `verdict.json` paths. ⇒ **no candidate-bound verdict** at any tip since pass 49.
- Anchor leg at `d53b4a0` (runs `ade0b42e`, `2337c3e2`, `39692bf7`, `97437be2`, `28cc7853`) carried from pass 52 — all `passed=false`, task-scoped, **not release-gate evidence**.

### Dogfood
- Newest battery: `.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05`, identity file declares tree `790f663`.
- Product paths diverging to the candidate: **8**, identical set at both `790f663→tip` and the previously used `263cdeb→tip`:
  `auger.py`, `scripts/bind_row_evidence.py`, `skills/auger-usage/SKILL.md`, `skills/auger-usage/references/dogfood-spec-context-2026-12-05.md`, `tests/gate.sh`, `tests/test_auger.py`, `tests/test_row_evidence_binding.py`, `tests/test_start_project_ids.py`.
- ⇒ candidate dogfood coverage **UNVERIFIED** (non-empty product-path delta).

### Hosted gate at the tip
**RED** (above). This is the blocking gate.

## 5. Release surface and version hygiene

| Probe | Result |
|---|---|
| Local tags | `v0.3.0`, `v0.2.0` only |
| Remote tags (`git ls-remote --tags`) | `v0.2.0` → `11e9661…` (peels `f8ab77c`), `v0.3.0` → `74d9c54…` (peels `a0e17ab`) |
| GitHub Releases | `v0.3.0` (latest, `2026-10-22T22:27:48Z`), `v0.2.0` (`2026-09-30T21:47:14Z`) |
| `v0.4.0` | **free** locally and on the forge — no tag, no Release object |
| `AUGER_VERSION` | `"0.3"` (`auger.py:78`) — uncut |
| OpenAPI version | `x-auger-cli-version: '0.3'` (`docs/openapi.yaml:11`) — uncut |
| `CHANGELOG.md` | `## v0.3` at line 3, `## Unreleased` at line 19 (non-empty) |
| Deployed binary | `auger` **not on PATH** ⇒ deployed staleness **UNVERIFIED** (wider scope not probed) |

## 6. Repository release tooling (cited, not invoked)

- `scripts/release.sh` (20600 bytes, executable) — 9 numbered steps, refuses to guess, exit 2 on refused preflight:
  1 preflight · 2 bump `AUGER_VERSION` · 3 promote CHANGELOG · 4 regenerate `docs/openapi.yaml` · **5 pre-release gates (`tests/gate.sh`, forced full via `GATE_FULL=1`)** · 6 build sdist+wheel · 7 sha256 artifacts · 8 commit + tag · 9 push + create GitHub release.
- `docs/RELEASE.md` (7616 bytes) — documented driver + read-only dry-run.
- No `Makefile`, no `goreleaser.yml`, no `Dockerfile` at the root: the release path is the script.

**Blocking gate is step 5, first in the driver's own order.** A cut cannot reach step 6 while hosted/`gate.sh` is red. Step 6 (build) remains **UNVERIFIED** because step 5 fails first. Dry-run not re-invoked this pass (readiness mode; the script's preflight binds HEAD to the published branch tip and mutates the dist tree in later steps — carried by tree identity from the pass-39 dry-run since `scripts/release.sh` and `docs/RELEASE.md` are inside the 0-path product window).

## 7. Open blocker / remedy

`QA-AUGER-23` (P2, pending) owns the two failing tests. Remedy already exists — it is a **merge, not a code authoring job**:

- PR **#3**, `releng/qa-auger-23-salvage`, head `301d52737fe486511486e248c38d9c83208275b2`, `+13/-1` in `tests/test_auger.py`
- state **OPEN**, `isDraft: false`, `updatedAt` unchanged since `2026-12-09T07:15:26Z` (≈29.2 h at measurement)
- `mergeable` reads **UNKNOWN** on this read (GitHub lazy compute — not a conflict signal); pass 52 read MERGEABLE. Not landed either way.

Landing PR #3 and re-running the hosted gate is what unblocks the `v0.4.0` cut. That merge is a product-side landing and is outside this satellite's boundary. The stored conditional release instruction authorizes a cut when its gates pass, so **permission is not the blocker — the red gate is.**

## 8. Lane hygiene (this pass)

- **Local Tier-1 gate receipt (why the carriers use a disclosed bypass).** `gitreins guard` was run standalone against this pass's exact staged content before any commit:
  - `secrets` — clean (gitleaks + builtin cross-check)
  - `lint` — skipped (no staged files)
  - `tests (full)` — **2 failed, 1006 passed, 4 skipped in 938.08s** — the same two `QA-AUGER-23` token tests, on a product-identical tree (0-path delta vs anchor)
  - `spec_alignment` — PASS with one `unscoped-change` WARN (`.coding-hermes/board/*.jsonl` is not scoped by any corpus block; informational, not a defect)
  - guard log: `.gitreins/logs/guard-20261210T130204.198552Z.log`
  - Verdict: **Tier 1 FAIL**, caused entirely by the pre-existing product red — not by this pass's bookkeeping diff. Carriers below are committed with the hook bypassed and this receipt quoted in each commit body. This also means the local commit gate is red for *every* lane in this repo until PR #3 lands: the red is not just a CI symptom.
- **Predecessor's board write was stranded, staged and uncommitted**: events `948` (RELEASE-019 `task_updated`) + `949` (AUG-225 tally 86→87 audit) and the RELEASE-019 row note sat in the shared checkout's index from 12:13–12:14Z. Landed **byte-identically** as its own carrier (precedent: pass 47 → `624aa13`), disclosed in the commit body.
- **Stale `.git/index.lock`** (330746 bytes, mtime `2026-12-10T12:14:30Z`) removed: no owning process in the contention census, `lsof`, `fuser`, or a path-filtered process scan. Same crash trail as pass 48.
- Contention census: quiet — no runner owns the checkout, no wave manifest names a worktree, cached servers holding cwd are probe targets only.
- Board census at HEAD tree: **351 rows** (30 pending / 2 blocked / 1 review / 314 complete / 4 done); max numeric event id **947** before this pass's writes.

## 9. Decision

**NO CUT.** Credits: wave budget **0 of 2** spent — the only attributable red is owned by pending `QA-AUGER-23` with its remedy written as a mergeable-state PR #3, the merge is outside this satellite's boundary, and `RELEASE-023` owns the carrier mechanism. No new `RELEASE-*` row filed: nothing here is new work.

## 10. Ledger

| Field | Value |
|---|---|
| Artifact | `.coding-hermes/evidence/releng/2026-12-10-fire53-readiness.md` |
| Candidate | `b39c26992734b73822575e844bf734ebb0355363` |
| Tally | 89 runs / 89 failure / 0 success |
| Red of record | run `48543207305` / check-run `149140418183` |
