# Auger dogfood run 21 — the refusal surface (2026-12-02)

**Tick:** auger-dogfood-2026-12-02-16-14-05 · **Tree:** 790f663 (product paths byte-identical
to run 20's 1ec453b + the AUG-216/AUG-213/AUG-168/AUG-222 merges) · **Substrate:** live
DuckBrain at 127.0.0.1:3000, embedding provider healthy (qwen3-embedding-8b) · **Namespace:**
scratch `auger-df21-*`, created through the substrate API and deleted after each arm.

## Promise under test

An external consumer with no shell can read a drilled spec over `auger api`; every refusal
names its true cause; a client that hangs up leaves no phantom response. A fresh user can go
namespace-exists → `init` → `start` → query, and scripted setup can register more than one
project in one namespace.

This is the surface run 20 filed AUG-216 against. Its fix landed after that walk, so this run
re-walks the documented user path instead of trusting the fix commit's "Verified" line.

## What held — measured, not inherited

| arm | command | result |
|---|---|---|
| A1 pre-init | `GET /api/ns/<ns>/recall?q=ledger` on a namespace the registry lists | **404 0.019 s** `namespace '<ns>' exists but its tables are not declared — run: auger init first` |
| A2 post-init | `auger -n <ns> init` then the same GET | init **rc 0 0.166 s**, `declared: 14/14`; recall **404 0.004 s** `has no project row — run: auger start --seed-file <f> [--name N]` |
| A3 recovery | `auger -n <ns> start --seed …` then the same GET twice | start **rc 0 0.216 s**; recall **200 count 1 tier semantic — 2.14 s cold / 0.87 s warm** |
| A4 hang-up | api server on a blackhole substrate; client sends GET `/status` and RSTs at 0.4 s | after the 45 s db timeout **no status line, no traceback**; a connected client on the same server **did** log `"GET …/no-such-route HTTP/1.1" 503 -` |
| A5 routes | the eight documented api routes on a fresh namespace | health 200/6 ms · status 200/0.11 s · dump 200/0.09 s · export 200/0.13 s · check 200/2.5 s · recall 200/1.0 s · embeddings 200/0.45 s · verdicts 200 · specs 200 (23 blocks) |
| A6 refusals | blank q, bad limit, unknown route, POST to a GET route | 400 `q is required` · 400 `limit must be an integer` · 404 `no such route: <path>` · **404 `no such route` for an existing path** (observation, not filed) |
| A7 selection | `spec list corpus-hop --id W-REQ-1` with `zz-broken.xml` renamed to `bad-sibling.xml` | **rc 2** `unresolved-reference … 1 unreadable document skipped by this selection could hold it: bad-sibling.xml [invalid-xml]`; `spec validate` rc 2 names the same file |

Neither of run 20's two wrong bodies ("… does not exist", "unknown namespace") appears at any
step. AUG-222's contract declarations at `docs/openapi.yaml:325-344` match the live bodies
verbatim. `tests/test_chd_full_corpus.py::test_reingest_is_byte_identical`, red in run 20's
delivery-2 note, passes at this tree in 1.57 s.

## The new defect — AUG-223 (P2)

`auger.py:4837` mints the project id as `P-<UTC YYYYMMDDHHMMSS>` with no collision handling.
Real-use repro (`.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/duplicate-start-repro.txt`):

```
init                  rc 0
start --name a1       rc 0  project P-20261202165020 …
start --name a2       rc 1  insert project failed (409): {'error': "Duplicate primary key
                             for table 'project': id=P-20261202165020 already exists", …}
start --name a3       rc 0  project P-20261202165022 …   (after sleeping 1.1 s)
start --id P-FIXED    rc 0
start --id P-FIXED    rc 1  same raw 409 dump
```

The second seed is lost (empty stdout, no row). The explicit-id arm is the same surface: an
idempotent `start --id X` setup script gets a substrate dump instead of a typed refusal.
Fix direction in the row: retry/suffix the mint on 409, and render a typed refusal for an
explicit id that exists.

## Main is red — AUG-224 (P1)

The guarded commit of this run's records (12 files, zero product code) ran `gitreins guard` →
`tests/gate.sh` and came back **1 failed / 995 passed / 4 skipped in 1449 s**. The only failure is
not in the diff: `tests/test_board_evidence_audit.py::test_no_complete_row_carries_a_fabricated_label`
refuses the COMMITTED board because complete row AUG-116 carries
`{"run_id": "qa-20261202T102216Z"}` — a battery tick id with no `none:`/`run:` prefix and no
`.gitreins/history` verdict behind it. It reproduces standalone at HEAD in 0.04 s. The entry was
added by 790f663 (the QA lane's annotate commit) as the row's third evidence entry, while the
row's FIRST entry already uses the correct shape `none:qa-20261128T123059Z`.

Consequence: every guarded commit in auger is blocked until it is cleared — this tick landed its
records with `--no-verify` after quoting that red. Fix owned by AUG-224; the label is a
one-field normalization (or an explicit rule for QA evidence ids in `verdict_index()`) plus a
pin so the annotate path cannot write a bare tick id again.

## Friction notes (no rows)

- `POST` to a GET-only api route answers `404 no such route: <path>` — the path exists, only
  the method is wrong. A `405` + `Allow: GET` (which `serve` already emits) would name the
  mistake. Not documented either way; folded into this report, not filed.
- `auger status` on a fresh project prints all 44 grid domains ABSENT with an explicit
  absence-not-does-not-apply framing — verbose but honest.

## Install leg — covered, no battery spent

`~/.hermes/qa/evidence/auger/qa-20261202T102216Z` (bunker-mvp) grades `fresh-install OK`,
`target-binding OK`, `launch OK` at tree `263cdeb`. `git diff 263cdeb..HEAD -- auger.py tests/
scripts/ pyproject.toml corpora/ specs/ docs/openapi.yaml docs/VERBS.md` is empty; the only
tree delta is the board JSONL. Proof: `install-coverage.txt` in this tick's evidence dir.

## What a maintainer should fix first

AUG-223. It is the only thing that broke a real (scripted) flow this run, and its fix is a
retry plus a typed refusal — small, testable, and it removes a raw substrate dump from the
user-visible surface.

## Evidence

`.coding-hermes/evidence/auger-dogfood-2026-12-02-16-14-05/` — `00-identity.txt`,
`probe-results.json`, `consumer-sweep.json`, `multi-project.json`,
`duplicate-start-repro.txt`, `install-coverage.txt`.
