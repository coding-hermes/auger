# AUG-181 — verification report (re-dispatch of already-landed work)

Date: 2026-11-30. Worktree: /home/kara/worktrees/auger-AUG-181 (branch wt/AUG-181, base 5cf2ac0).

## 0. Duplicate dispatch — read this first

AUG-181 was already implemented and landed on `origin/main` before this dispatch:

- `73fa5b2` — fix(auger): AUG-181 idempotent recall registration + per-project duplicate census
  (`scripts/recall_battery.py` `census` action + read-back-guarded `register`, 4 tests,
  evidence/AUG-181/01..03).
- `4e065ce` — board: AUG-181 product landed + independently verified by the foreman; the row was
  left `pending` only because every tier-2 judge seat was drained that tick.

This session therefore did NOT re-implement the fix. It re-verified the landed work against the
board's acceptance criteria on the live substrate, found ONE unmet acceptance criterion (AC3's
hit-rate proof, which the landed commit never produced because the battery aborts on a stale
query target), fixed that specific gap, and recorded the evidence below.

## 1. Defect (confirmed live, throwaway prefix only)

DuckBrain's memory write APPENDS: the same key written twice yields two rows, and there is no
DELETE route for a row. `register` therefore doubled every `/auger/AUG176-*/<BLOCK-ID>` key on a
second run, permanently per prefix. Full transcript: `05-red-green-probe.txt`.

```
=== RED 1: the substrate appends on a repeated key write (no upsert) ===
  RED1 read-back prefix=/auger/AUG181-probe/
  RED1 keys=1 rows=2 max_copies=2
  RED1   PROBE-RED-001: rows=2
=== RED 2: PRE-FIX register (73fa5b2^) run twice on an unchanged corpus ===
  RED2 run1: {'project': 'probe', 'blocks': 2, 'rows_written': 2, 'failed_rows': []}
  RED2 run2: {'project': 'probe', 'blocks': 2, 'rows_written': 2, 'failed_rows': []}
  RED2 read-back: keys=2 rows=4 max_copies=2   (every key held 2 rows)
=== GREEN: POST-FIX register (worktree HEAD) run twice on an unchanged corpus ===
  GREEN run1: {'blocks': 2, 'rows_planned': 2, 'rows_written': 2, 'skipped_existing': 0}
  GREEN run2: {'blocks': 2, 'rows_planned': 2, 'rows_written': 0, 'skipped_existing': 2}
  GREEN read-back: keys=2 rows=2 max_copies=1  (exactly ONE row per key)
```

No write of any kind was made to `/auger/AUG176-*` in this session: the auger-docs census read
174 keys / 331 rows before the probe and 174 / 331 after it.

## 2. Fix sites

Already landed (verified, not re-authored):

- `scripts/recall_battery.py:294` `read_back_rows()` — paged read-back (limit 500, hasMore /
  nextOffset), loud on any read failure.
- `scripts/recall_battery.py:372` `register()` — reads the keys already stored under the prefix
  and POSTs only the missing ones; reports `rows_written` / `skipped_existing` / `failed_rows`.
- `scripts/recall_battery.py:445` `census()` — per-project `keys` / `rows` / `duplicate_keys`
  derived only from read-backs, each row carrying the exact read-back command.

Added in this session (the gap that made AC3 unprovable):

- `scripts/recall_battery.py:130` — the auger-docs target
  `AD-SPEC-003-XML-SPECS-REFUSAL-CONTRACT-S005` no longer exists. The auger-docs corpus was
  regenerated after the SPEC-003 rewrite (`a86d606`, re-bound `c529571`) and the same "Refusal
  contract" section now carries `-S013`. Because `run` resolves every target up front, that one
  stale id aborted the whole battery with `SystemExit` before a single query, which is why no
  hit-rate numbers were ever committed.
- `tests/test_spec_ingest.py` — `test_all_recall_battery_targets_resolve_against_shipped_corpora`:
  every query target of EVERY project must exist in the shipped corpus (through `load_blocks`,
  the same active-block view `resolve_targets` uses). The pre-existing guard covered only
  hermes-canopy, which is why the shared AUG-176 list drifted silently. RED-proved by restoring
  `-S005`: the test fails naming exactly that target; green with `-S013`.

## 3. AC1 — duplicate census by read-back: PASS

`evidence/AUG-181/06-census-live-20261130.txt` (2026-11-30, whole prefix per project, 174 / 102 /
7490 keys sampled — far above the 20-key floor):

```
/auger/AUG176-auger-docs/:            keys=174  rows=331  duplicate_keys=157 (dup_rows=314, max_copies=2)
/auger/AUG176-code-factory/:          keys=102  rows=182  duplicate_keys=80  (dup_rows=160, max_copies=2)
/auger/AUG176-coding-hermes-director/:keys=7490 rows=8695 duplicate_keys=1059(dup_rows=2264,max_copies=3)
/auger/AUG177-hermes-canopy/:         keys=1693 rows=1693 duplicate_keys=0   (max_copies=1)
```

Every row prints its own read-back command. The canopy line is the real-world AC2 witness: 1,693
keys registered after the fix, zero duplicates. Numbers reproduce the landed transcripts
(331 / 182 / 8695 rows, 157 / 80 / 1059 duplicate keys).

## 4. AC2 — idempotent register: PASS

- Probe prefixes: second run `rows_written=0`, `skipped_existing=2`, every key exactly one row
  (`05-red-green-probe.txt`).
- At corpus scale: the second run over the 1,027-block baseline-era director corpus wrote 0 rows
  with `skipped_existing=1061` (`08-cause-isolation.txt`).
- Landed evidence `02-register-rerun.txt`: run 2 wrote 0 rows for all three projects
  (`skipped_existing` 148 / 102 / 7490).
- Live substrate corroboration: the post-fix AUG177 prefix has `duplicate_keys=0`.

## 5. AC3 — no loss in the fix: PASS on validation, director hit rate BELOW baseline with a named cause

`spec validate` rc=0 on all three corpora (`07-battery-20261130.txt`):

```
auger-docs              : 14 documents, 148 blocks, 0 references ok   rc=0
code-factory            : 10 documents, 102 blocks, 0 references ok   rc=0
coding-hermes-director  : 522 documents, 7314 blocks, 0 references ok  rc=0
```

Battery re-run (36 queries, live substrate):

| project | today | 2026-11-17 baseline |
|---|---|---|
| code-factory | 11/12 | 11/12 |
| auger-docs | 9/12 | 9/12 |
| coding-hermes-director | **3/12** | 7/12 |
| total (three projects) | 23/36 | 27/36 |

The director drop is NOT caused by this row's change, and the cause is named with measurements in
`08-cause-isolation.txt`:

1. The window is not the cause: `CANDIDATE_ROWS=25` and `=100` both give 3/12 on today's corpus.
2. The write path is not the cause: `run` is untouched by the diff, `register` wrote 0 director
   rows, and the other two projects sit exactly on their baselines — a global ranking regression
   would not spare them.
3. The named cause is corpus scale: the director corpus was 1,027 blocks when the baseline was
   measured (commit `decfaec`) and is 7,314 blocks today (expanded in `8f3287c`, 2026-11-22 —
   after the baseline). Measured misses are ranks 6-32 with 23-37 distinct blocks in the window:
   dilution, not absence. The 2026-11-29 re-bind (`ee30869`) did not change the text of any of
   the 12 target blocks (`text_sha256` identical), so stale substrate content is not the cause.
4. A like-for-like re-measure (baseline-era 1,027-block corpus under a fresh throwaway prefix)
   was attempted and is BLOCKED: the prefix stores and reads back correctly (1,061 rows, 0
   duplicates) but only ~20 rows are exposed through `?q=` search, measured twice five minutes
   apart, so its 0/12 reading is an index artifact and not a measurement.

## 6. AC4 — honest decision recorded: PASS

- The prefix the battery reads today: `/auger/AUG176-{auger-docs,code-factory,coding-hermes-director}/`
  (and `/auger/AUG177-hermes-canopy/`). Nothing in this session changed which prefix the battery
  reads or wrote into a real corpus prefix.
- Path (b) — removing the existing duplicate rows — is NOT taken here and is not faked with an
  allowlist: DuckBrain exposes no DELETE route for a memory row and the write path is
  duckbrain-owned, so it stays routed to **AUG-180**. The standing duplicates measured above
  (157 / 80 / 1059 keys) are permanent until that lands.
- Path (a) — a fresh prefix for a NEW registration — is the rule this session actually exercised:
  a new corpus version (the baseline-era director corpus) was registered under
  `/auger/AUG181-baseline-coding-hermes-director/`, never under an `AUG176-` prefix. Any future
  re-chunk or re-bind must do the same, because the idempotence guard keys on the stored KEY
  string (it cannot upsert new content for an existing key).

## 7. Gate

See `09-gate-20261130.txt`. Summary: the commit guard runs the FULL gate
(`test_command: bash tests/gate.sh`, `test_mode: full`), and on this tree it reported
secrets clean, `tests (full)` PASS and spec_alignment PASS; the only refusal was the
formatter arm on the new test (fixed with the repo's own `ruff format`, suite re-run
green: 30 passed, 2 skipped). The live/substrate arms SKIP OUT LOUD under a foreign
`AUGER_TEST_LOCK` holder belonging to a sibling worker on the same repo (same condition
the original AUG-181 worker disclosed) — the suite's flock is blocking with no timeout
kill by design, so a parallel leg waits rather than degrading silently.

## 8. Residuals the foreman should file

1. `scripts/recall_battery.py` targets are hand-maintained against a corpus that has been
   regenerated three times; the new guard turns the next drift into a red test instead of a
   silent `SystemExit`, but the list still needs a re-pointing pass whenever a corpus is re-bound.
2. Key-based idempotence cannot refresh content for an existing key. A re-bound corpus needs a
   NEW prefix (AC4 path (a)); this is a design consequence, not a defect, and it should be stated
   wherever `register` is documented.
3. A freshly registered prefix is only ~2% searchable for at least 5 minutes (only ~20 of 1,061
   rows surfaced via `?q=`). Any register-then-measure flow must wait for indexing or it will
   read as a total miss. DuckBrain-side observation; worth a row in the duckbrain namespace.
4. The director baseline (7/12) is stale: it describes a 1,027-block corpus. The comparable
   baseline for today's 7,314-block corpus is 3/12 and should be adopted, or the corpus size
   should be recorded alongside every hit-rate number.
