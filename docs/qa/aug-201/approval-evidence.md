# AUG-201 approval-leg evidence — live outputs (captured 2026-11-30T20:48:41Z)

Repo: /home/kara/worktrees/auger-AUG-201, branch wt/AUG-201 @ 75f639f
Binding: row AUG-201 (canonical loop row, recording note) + row AUG-201-APPROVAL (bind row)

## Summary (acceptance criteria -> named artifacts)

- AC1 writer path: scripts/bind_row_approval.py ran against the REAL board and ledger. Bound row
  **AUG-201-APPROVAL** (bind row carrying the canonical packet); canonical **AUG-201** carries the
  recording note. Packet id `AUG-201-APPROVAL`, packet digest `ef94f29b67c65ee4534b95a086d6d1ce0159804888300865a43fc35e13cbf5b9`,
  plan digest `5a153f7f5bd4cf286162b98560c7b5a4538ece8e84099ac42d22e130aaadca14` (plan
  `AUG-201-PLAN` v1.0.0). Ledger record: `specs/.auger/plan-approvals.jsonl` line 1
  (approver `auger-foreman-fastbuild-t3`, at `2026-11-30T20:35:24.099467+00:00`, decision
  `approved`). Judge packet: `specs/.auger/judge-packets/AUG-201-PLAN-AUG-201-APPROVAL.json`.
- AC2 judge intake: `auger spec judge-packet specs --plan AUG-201-PLAN --row AUG-201-APPROVAL
  --board .coding-hermes/board` exits 0 with the packet path on stdout (below, twice — once
  before the tamper arm, once after the restore).
- AC3 tamper evidence: one block change in `specs/spec-approval.xml` after approval ->
  `spec error (stale-plan-digest): AUG-201-PLAN: approved plan 5a153f7f... does not match the
  current plan 461f8fe3... — the plan changed after approval, so re-approve the new digest`
  (exit 2, plan id + BOTH digests named). `git checkout` restores; judge-packet exits 0 again.
  No new ledger decision was recorded for the tampered bytes — the row digest cannot be silently
  refreshed (the aligned/tamper recovery arc is proven by the tracked test
  `test_tampered_corpus_refuses_judge_packet_and_cannot_be_silently_refreshed`: a new decision
  for the tampered digest still refuses `board-row-not-approved-packet`, naming the row id).
- AC5 physical diff: `git diff --numstat -- .coding-hermes/board/tasks.jsonl` = 2 additions,
  1 deletion — per-row inspection: the touched row's line replaced in place (AUG-201, 2610 ->
  3304 bytes, note appended) + the bind row appended (AUG-201-APPROVAL, 6954 bytes). Nothing else
  re-serialized (`git diff -U0` names exactly AUG-201 removed / AUG-201 + AUG-201-APPROVAL added;
  hunk headers @@ -304,7 +304,7 @@ and @@ -327,3 +327,4 @@). events.jsonl +1 line (one
  task_created event). boardctl validate error count 0 before and after (RESULT: OK, 450
  pre-existing warnings, none new).
- Boardctl only: every canonical JSONL byte was written by `boardctl create/update`; nothing was
  hand-serialized.

## Disclosure: how the live binding landed

The writer was run against the real board at 2026-11-30T20:35:24Z by a sibling actor
(`auger-foreman-fastbuild-t3`) working this row in this same worktree, which then committed the
staged tree as HEAD `75f639f` ("feat(spec): approval leg binds approved task packets to canonical
board rows — AUG-201", fleet identity + co-author trailer). That commit landed WITHOUT a guard
run (gitreins guard reds at HEAD^ on the stale corpus-census pin, the missing-wheel-venv pip and
formatting drift — all fixed by this repo's subsequent commits), so the landing was UNAUDITED and
is disclosed here. The binding bytes are identical across every run of the writer: the digests
above match a scratch-board dress rehearsal run by the assigned worker earlier the same day, and
the ledger record + judge packet were verified by reading them back (below). origin/main stayed
at b4a625f throughout; this branch is local-only and unpushed.

## pre-write tasks.jsonl line count vs bound lines
$ git status --short -- .coding-hermes/board
 M .coding-hermes/board/events.jsonl
 M .coding-hermes/board/tasks.jsonl

[exit=0]

## AC5 tasks.jsonl physical diff (--numstat: 1 removed, 1 added for the touched row)
$ git diff --numstat -- .coding-hermes/board/tasks.jsonl
2	1	.coding-hermes/board/tasks.jsonl

[exit=0]

## AC5 board dir full diff --stat
$ git diff --stat -- .coding-hermes/board
 .coding-hermes/board/events.jsonl | 1 +
 .coding-hermes/board/tasks.jsonl  | 3 ++-
 2 files changed, 3 insertions(+), 1 deletion(-)

[exit=0]
boardctl validate [error] count PRE-TAMPER: 0

## AC5 boardctl validate post-write
$ boardctl validate
board: /home/kara/worktrees/auger-AUG-201/.coding-hermes/board (topology A)
rows: 330 tasks, 769 events, 1 fixtures, header parsed
key uniformity: 50/330 rows carry only canon keys; drift 280 row(s): accept(2), acceptance(31), artifact(2), blocker(1), ch_trace(3), commit(1), evidence_none_reason(1), evidence_run_id(272), files_to_modify(3), fix(3), guard(1), initiative(3), reader(2), reason(3), reasoning_source(1), resolution(5), surface(2), verdict(2) — 0 fixable by 'boardctl update <id> --normalize'
[warn] tasks.jsonl line 1 (task NEVER-DONE): key(s) {acceptance} outside the declared canon
[warn] tasks.jsonl line 2 (task AUG-001): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 3 (task AUG-002): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 4 (task AUG-003): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 5 (task AUG-004): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 6 (task AUG-005): guard_result "PARTIAL" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 6 (task AUG-005): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 7 (task AUG-006): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 8 (task AUG-007): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 9 (task AUG-008): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 10 (task GITREINS-JUDGE): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 11 (task AUG-009): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 12 (task AUG-010): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 13 (task AUG-011): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 14 (task AUG-012): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 15 (task AUG-013): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 16 (task AUG-014): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 17 (task AUG-015): title carries "P1" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-015 --title', or fix the field with 'boardctl update AUG-015 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-015 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 17 (task AUG-015): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 18 (task AUG-016): title carries "P0" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-016 --title', or fix the field with 'boardctl update AUG-016 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-016 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 18 (task AUG-016): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 19 (task AUG-017): title carries "P1" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-017 --title', or fix the field with 'boardctl update AUG-017 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-017 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 19 (task AUG-017): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 20 (task AUG-018): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-018 --title', or fix the field with 'boardctl update AUG-018 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-018 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 20 (task AUG-018): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 21 (task AUG-019): guard_result "PARTIAL" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 21 (task AUG-019): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-019 --title', or fix the field with 'boardctl update AUG-019 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-019 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 21 (task AUG-019): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 22 (task AUG-020): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-020 --title', or fix the field with 'boardctl update AUG-020 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-020 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 22 (task AUG-020): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 23 (task REVIEW-AUGER-001): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 24 (task AUG-021): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 25 (task AUG-022): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 26 (task AUG-023): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-023 --title', or fix the field with 'boardctl update AUG-023 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-023 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 26 (task AUG-023): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 27 (task AUG-024): title carries "P3" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-024 --title', or fix the field with 'boardctl update AUG-024 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-024 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 27 (task AUG-024): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 28 (task AUG-025): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-025 --title', or fix the field with 'boardctl update AUG-025 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-025 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 28 (task AUG-025): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 29 (task AUG-026): title carries "P3" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-026 --title', or fix the field with 'boardctl update AUG-026 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-026 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 29 (task AUG-026): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 30 (task AUG-027): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 31 (task AUG-028): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 32 (task AUG-029): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 33 (task AUG-030): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 34 (task AUG-031): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 35 (task AUG-032): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 36 (task AUG-033): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 37 (task AUG-034): title carries "P1" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-034 --title', or fix the field with 'boardctl update AUG-034 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-034 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 37 (task AUG-034): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 38 (task AUG-035): title carries "P1" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-035 --title', or fix the field with 'boardctl update AUG-035 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-035 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 38 (task AUG-035): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 39 (task AUG-036): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-036 --title', or fix the field with 'boardctl update AUG-036 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-036 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 39 (task AUG-036): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 40 (task AUG-037): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-037 --title', or fix the field with 'boardctl update AUG-037 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-037 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 40 (task AUG-037): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 41 (task AUG-038): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-038 --title', or fix the field with 'boardctl update AUG-038 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-038 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 41 (task AUG-038): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 42 (task AUG-039): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-039 --title', or fix the field with 'boardctl update AUG-039 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-039 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 42 (task AUG-039): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 43 (task AUG-040): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-040 --title', or fix the field with 'boardctl update AUG-040 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-040 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 43 (task AUG-040): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 43 (task AUG-040): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 44 (task RELEASE-001): depends_on is not an array (null) — treated as no dependencies
[warn] tasks.jsonl line 44 (task RELEASE-001): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 45 (task RELEASE-002): title carries "P1" but priority is "P2" — the priority field wins; rewrite the title with 'boardctl update RELEASE-002 --title', or fix the field with 'boardctl update RELEASE-002 --priority <Pn>', or re-file the row with 'boardctl create --id RELEASE-002 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 45 (task RELEASE-002): depends_on is not an array (null) — treated as no dependencies
[warn] tasks.jsonl line 45 (task RELEASE-002): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 46 (task AUG-041): title carries "P1" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-041 --title', or fix the field with 'boardctl update AUG-041 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-041 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 46 (task AUG-041): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 47 (task AUG-042): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-042 --title', or fix the field with 'boardctl update AUG-042 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-042 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 47 (task AUG-042): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 48 (task AUG-043): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-043 --title', or fix the field with 'boardctl update AUG-043 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-043 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 48 (task AUG-043): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 49 (task AUG-044): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-044 --title', or fix the field with 'boardctl update AUG-044 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-044 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 49 (task AUG-044): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 50 (task AUG-045): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-045 --title', or fix the field with 'boardctl update AUG-045 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-045 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 50 (task AUG-045): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 51 (task AUG-046): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-046 --title', or fix the field with 'boardctl update AUG-046 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-046 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 51 (task AUG-046): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 52 (task AUG-047): title carries "P3" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-047 --title', or fix the field with 'boardctl update AUG-047 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-047 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 52 (task AUG-047): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 53 (task AUG-048): title carries "P2" but priority is "" — the priority field wins; rewrite the title with 'boardctl update AUG-048 --title', or fix the field with 'boardctl update AUG-048 --priority <Pn>', or re-file the row with 'boardctl create --id AUG-048 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 53 (task AUG-048): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 54 (task AUG-049): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 55 (task AUG-050): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 56 (task AUG-051): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 57 (task AUG-052): key(s) {commit, evidence_run_id, reason} outside the declared canon
[warn] tasks.jsonl line 58 (task AUG-053): key(s) {evidence_run_id, reason} outside the declared canon
[warn] tasks.jsonl line 59 (task AUG-054): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 60 (task AUG-055): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 61 (task AUG-056): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 62 (task AUG-057): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 63 (task AUG-058): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 64 (task AUG-059): key(s) {evidence_run_id, resolution} outside the declared canon
[warn] tasks.jsonl line 65 (task AUG-060): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 66 (task RELEASE-003): title carries "P1" but priority is "P2" — the priority field wins; rewrite the title with 'boardctl update RELEASE-003 --title', or fix the field with 'boardctl update RELEASE-003 --priority <Pn>', or re-file the row with 'boardctl create --id RELEASE-003 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 66 (task RELEASE-003): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 67 (task AUG-061): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 68 (task AUG-062): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 69 (task AUG-063): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 70 (task AUG-064): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 71 (task RELEASE-004): title carries "P1" but priority is "P2" — the priority field wins; rewrite the title with 'boardctl update RELEASE-004 --title', or fix the field with 'boardctl update RELEASE-004 --priority <Pn>', or re-file the row with 'boardctl create --id RELEASE-004 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 71 (task RELEASE-004): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 72 (task AUG-065): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 73 (task AUG-066): guard_result "PASS-secrets-lint; test-arm env-timeout (REVIEW-AUGER-005 pattern, 6th this week)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 73 (task AUG-066): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 74 (task AUG-067): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 75 (task AUG-068): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 76 (task AUG-069): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 77 (task AUG-070): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 78 (task AUG-071): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 79 (task AUG-072): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 80 (task AUG-073): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 81 (task AUG-074): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 82 (task AUG-075): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 83 (task AUG-076): guard_result "GATE PASS (gate.sh rc=0, 2026-09-29 ~09:55)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 83 (task AUG-076): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 84 (task AUG-077): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 85 (task AUG-078): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 86 (task AUG-079): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 87 (task RELEASE-005): title carries "P1" but priority is "P2" — the priority field wins; rewrite the title with 'boardctl update RELEASE-005 --title', or fix the field with 'boardctl update RELEASE-005 --priority <Pn>', or re-file the row with 'boardctl create --id RELEASE-005 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 87 (task RELEASE-005): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 88 (task RELEASE-006): title carries "P1" but priority is "P2" — the priority field wins; rewrite the title with 'boardctl update RELEASE-006 --title', or fix the field with 'boardctl update RELEASE-006 --priority <Pn>', or re-file the row with 'boardctl create --id RELEASE-006 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 88 (task RELEASE-006): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 89 (task AUG-080): guard_result "PASS (focused: 4 leak tests + ruff + docs_check)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 89 (task AUG-080): ci_result "GREEN (HEAD runs success)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 89 (task AUG-080): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 90 (task AUG-081): key(s) {evidence_run_id, reason} outside the declared canon
[warn] tasks.jsonl line 91 (task AUG-082): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 92 (task AUG-083): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 93 (task AUG-084): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 94 (task AUG-085): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 95 (task AUG-086): ci_result "PENDING" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 95 (task AUG-086): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 96 (task AUG-087): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 97 (task DOC-001): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 98 (task DOC-002): guard_result "PARTIAL" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 98 (task DOC-002): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 99 (task DOC-003): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 100 (task README-001): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 101 (task README-002): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 102 (task README-003): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 103 (task QA-AUGER-1): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 104 (task QA-AUGER-2): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 105 (task QA-AUGER-3): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 106 (task AUG-088): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 107 (task QA-AUGER-4): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 108 (task INT-GITREINS-20260927-01): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 109 (task QA-AUGER-5): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 110 (task REVIEW-AUGER-002): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 111 (task REVIEW-AUGER-003): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 112 (task REVIEW-AUGER-004): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 113 (task REVIEW-AUGER-005): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 114 (task AUG-089): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 115 (task AUG-090): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 116 (task AUG-091): ci_result "PENDING" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 116 (task AUG-091): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 117 (task RELEASE-007): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 118 (task QA-AUGER-6): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 119 (task QA-AUGER-7): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 120 (task QA-AUGER-8): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 121 (task RELEASE-008): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 122 (task RELEASE-009): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 123 (task AUG-092): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 124 (task AUG-093): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 125 (task RELEASE-010): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 126 (task QA-AUGER-9): ci_result "PASS" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 126 (task QA-AUGER-9): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 126 (task QA-AUGER-9): key(s) {evidence_run_id, guard} outside the declared canon
[warn] tasks.jsonl line 127 (task README-004): key(s) {evidence_run_id, fix} outside the declared canon
[warn] tasks.jsonl line 128 (task README-005): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 128 (task README-005): key(s) {evidence_run_id, fix} outside the declared canon
[warn] tasks.jsonl line 129 (task README-006): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 129 (task README-006): key(s) {evidence_run_id, fix} outside the declared canon
[warn] tasks.jsonl line 130 (task QA-AUGER-10): guard_result "n/a (no code change)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 130 (task QA-AUGER-10): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 131 (task RELEASE-011): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 132 (task DOC-004): key(s) {accept, artifact, ch_trace, evidence_run_id, reader, surface} outside the declared canon
[warn] tasks.jsonl line 133 (task DOC-005): key(s) {accept, artifact, ch_trace, evidence_run_id, reader, surface} outside the declared canon
[warn] tasks.jsonl line 134 (task DOC-006): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 134 (task DOC-006): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 135 (task DOC-007): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 135 (task DOC-007): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 136 (task RELEASE-012): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 137 (task QA-AUGER-11): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 138 (task RELEASE-013): key(s) {acceptance, evidence_run_id, resolution} outside the declared canon
[warn] tasks.jsonl line 139 (task AUG-094): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 140 (task AUG-095): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 141 (task DOC-008): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 142 (task DOC-009): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 143 (task DOC-010): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 144 (task AUG-096): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 145 (task AUG-097): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 146 (task AUG-098): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 147 (task AUG-099): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 148 (task AUG-100): created_at unparseable "2026-10-12" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 148 (task AUG-100): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 149 (task AUG-101): created_at unparseable "2026-10-12" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 149 (task AUG-101): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 150 (task SUP-DEPS-20261013-AUGER): guard_result "n/a (no code change)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 150 (task SUP-DEPS-20261013-AUGER): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 151 (task TEST-DEP-AUG100): created_at unparseable "2026-10-14" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 151 (task TEST-DEP-AUG100): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 152 (task AUG-102): created_at unparseable "2026-10-15" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 152 (task AUG-102): key(s) {acceptance, evidence_run_id, resolution} outside the declared canon
[warn] tasks.jsonl line 153 (task AUG-103): created_at unparseable "2026-10-15" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 153 (task AUG-103): key(s) {evidence_run_id, resolution} outside the declared canon
[warn] tasks.jsonl line 154 (task AUG-104): created_at unparseable "2026-10-15" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 154 (task AUG-104): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 155 (task AUG-105): created_at unparseable "2026-10-15" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 155 (task AUG-105): key(s) {acceptance, evidence_run_id, resolution} outside the declared canon
[warn] tasks.jsonl line 156 (task AUG-106): created_at unparseable "2026-10-15" — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 156 (task AUG-106): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 157 (task AUG-107): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 158 (task AUG-108): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 159 (task AUG-109): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 160 (task AUG-110): ci_result "QUEUED" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 160 (task AUG-110): priority "PERF" is not in vocabulary {P0,P1,P2,P3,P4,P5} (writes reject this value; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 160 (task AUG-110): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 161 (task README-007): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 162 (task README-008): ci_result "RED (infrastructure: gate.sh pytest arm timeout on hosted runner, REVIEW-AUGER-005 class)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 162 (task README-008): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 163 (task README-009): ci_result "RED (infrastructure: gate.sh pytest arm timeout on hosted runner, REVIEW-AUGER-005 class)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 163 (task README-009): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 164 (task README-010): ci_result "RED (infrastructure: gate.sh pytest arm timeout on hosted runner, REVIEW-AUGER-005 class)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 164 (task README-010): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 165 (task README-011): ci_result "RED (infrastructure: gate.sh pytest arm timeout on hosted runner, REVIEW-AUGER-005 class)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 165 (task README-011): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 166 (task README-012): ci_result "RED (infrastructure: gate.sh pytest arm timeout on hosted runner, REVIEW-AUGER-005 class)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 166 (task README-012): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 167 (task README-013): ci_result "RED (infrastructure: gate.sh pytest arm timeout on hosted runner, REVIEW-AUGER-005 class)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 167 (task README-013): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 168 (task README-014): ci_result "RED (infrastructure: gate.sh pytest arm timeout on hosted runner, REVIEW-AUGER-005 class)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 168 (task README-014): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 169 (task DOC-011): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 170 (task DOC-012): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 171 (task DOC-013): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 172 (task DOC-014): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 173 (task DOC-015): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 174 (task DOC-016): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 175 (task DOC-017): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 176 (task DOC-018): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 177 (task DOC-019): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 178 (task SUP-DEPS-20261018-AUGER): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 179 (task CI-001): ci_result "PENDING" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 179 (task CI-001): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 180 (task QA-AUGER-12): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 181 (task RELEASE-014): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 182 (task RELEASE-015): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 183 (task RELEASE-016): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 184 (task RELEASE-017): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 185 (task QA-AUGER-13): key(s) {blocker, evidence_run_id, files_to_modify, verdict} outside the declared canon
[warn] tasks.jsonl line 186 (task QA-AUGER-14): ci_result "PENDING/RATE-LIMITED" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 186 (task QA-AUGER-14): key(s) {acceptance, evidence_run_id, files_to_modify, reasoning_source} outside the declared canon
[warn] tasks.jsonl line 187 (task GATE-RED-001): guard_result "PARTIAL (documented bypass: guard killed mid-pytest arm by dispatch timeout; py_compile + ruff + 12 live scope tests PASS)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 187 (task GATE-RED-001): key(s) {ch_trace, evidence_run_id, files_to_modify, verdict} outside the declared canon
[warn] tasks.jsonl line 188 (task AUG-074-R2): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 189 (task AUG-111): status "done" is a read alias for "complete" — canonicalize with 'boardctl update AUG-111 --normalize'
[warn] tasks.jsonl line 189 (task AUG-111): key(s) {acceptance} outside the declared canon
[warn] tasks.jsonl line 190 (task AUG-106-R2): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 191 (task README-015): status "done" is a read alias for "complete" — canonicalize with 'boardctl update README-015 --normalize'
[warn] tasks.jsonl line 191 (task README-015): key(s) {acceptance} outside the declared canon
[warn] tasks.jsonl line 192 (task README-016): status "done" is a read alias for "complete" — canonicalize with 'boardctl update README-016 --normalize'
[warn] tasks.jsonl line 192 (task README-016): key(s) {acceptance} outside the declared canon
[warn] tasks.jsonl line 193 (task README-017): status "done" is a read alias for "complete" — canonicalize with 'boardctl update README-017 --normalize'
[warn] tasks.jsonl line 193 (task README-017): key(s) {acceptance} outside the declared canon
[warn] tasks.jsonl line 194 (task DOC-020): guard_result "PASS (doc-only gate; pytest/e2e skipped by documented fast path)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 194 (task DOC-020): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 195 (task QA-AUGER-12-R2): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 196 (task QA-AUGER-11-R2): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 197 (task RELEASE-018): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 198 (task SUP-DEPS-20261027-AU): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 199 (task AUG-059-R2): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 200 (task AUG-112): guard_result "PASS (py_compile, ruff, 12 domain tests)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 200 (task AUG-112): ci_result "green (CI not yet re-run; local gate green)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 200 (task AUG-112): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 201 (task AUG-113): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 202 (task AUG-114): guard_result "PASS (landing guard green 2026-10-30 12:48; re-judge 5be1ad20 tier2 COMPLETE; its tier1 red = gitleaks .gitreins/** scope-exclusion artifact + unexplained tests red, harness noise only, not this delta)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 202 (task AUG-114): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 203 (task AUG-115): guard_result "PASS (py_compile, ruff, 13 domain tests)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 203 (task AUG-115): ci_result "green (not re-run yet; local gate green)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 203 (task AUG-115): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 204 (task QA-AUGER-11-R3): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 205 (task AUG-116): guard_result "PASS (merged-tree gate battery green on 2707973: tests(full) clean; guard log .gitreins/logs/guard-20261030T214542.305447Z.log)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 205 (task AUG-116): ci_result "GREEN (run for 2707973 dispatched 21:46Z; prior run 5b1f3af success)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 205 (task AUG-116): key(s) {acceptance} outside the declared canon
[warn] tasks.jsonl line 206 (task AUG-117): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 207 (task GATE-RED-002): guard_result "PASS (pytest 6 passed on merged tree)" is free-form — not in the guard_result vocabulary {PASS,FAIL,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 207 (task GATE-RED-002): ci_result "green (CI runs all success)" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 207 (task GATE-RED-002): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 208 (task QA-AUGER-15): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 208 (task QA-AUGER-15): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 209 (task AUG-118): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 210 (task AUG-119): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 211 (task AUG-120): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 212 (task AUG-121): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 213 (task AUG-122): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 214 (task AUG-123): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 215 (task AUG-124): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 216 (task QA-AUGER-16): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 217 (task QA-AUGER-REVIEW-1): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 217 (task QA-AUGER-REVIEW-1): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 218 (task QA-AUGER-RELENG-1): created_at absent — the report parser excludes this row from time-based metrics; hand-edit the row to add a parseable created_at
[warn] tasks.jsonl line 218 (task QA-AUGER-RELENG-1): key(s) {acceptance, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 219 (task AUG-125): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 220 (task AUG-126): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 221 (task AUG-127): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 222 (task AUG-128): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 223 (task AUG-129): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 224 (task AUG-130): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 225 (task AUG-131): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 226 (task AUG-132): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 227 (task AUG-133): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 228 (task AUG-134): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 229 (task AUG-135): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 230 (task AUG-136): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 231 (task AUG-137): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 232 (task AUG-138): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 233 (task AUG-139): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 234 (task AUG-140): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 235 (task AUG-141): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 236 (task AUG-142): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 237 (task AUG-143): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 238 (task AUG-144): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 239 (task AUG-145): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 240 (task AUG-146): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 241 (task AUG-147): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 242 (task AUG-148): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 243 (task AUG-149): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 244 (task AUG-150): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 245 (task AUG-151): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 246 (task AUG-152): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 248 (task AUG-154): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 249 (task AUG-155): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 250 (task AUG-156): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 251 (task AUG-157): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 252 (task AUG-158): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 253 (task AUG-159): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 255 (task AUG-161): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 256 (task AUG-162): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 259 (task AUG-165): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 261 (task AUG-167): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 262 (task REVIEW-AUGER-006): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 267 (task QA-AUGER-17): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 269 (task AUG-169): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 271 (task AUG-171): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 273 (task AUG-173): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 274 (task AUG-174): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 276 (task AUG-176): key(s) {evidence_run_id, initiative} outside the declared canon
[warn] tasks.jsonl line 277 (task AUG-177): key(s) {initiative} outside the declared canon
[warn] tasks.jsonl line 279 (task AUG-179): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 280 (task DOC-021): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 281 (task DOC-022): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 283 (task AUG-181): key(s) {initiative} outside the declared canon
[warn] tasks.jsonl line 285 (task AUG-183): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 288 (task AUG-186): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 290 (task AUG-188): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 292 (task INT-CI-001): key(s) {evidence_none_reason, evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 294 (task AUG-191): ci_result "hosted CI green on the merged commit: run 44909915634 (d767561) conclusion=success; the earlier fix commit 9aceb87 is green too (run 44903993057). Local: audit_board_evidence.py RESULT: OK at both commits." is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 294 (task AUG-191): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 296 (task INT-CI-002): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 298 (task AUG-194): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 299 (task AUG-195): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 300 (task AUG-196): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 303 (task AUG-197): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 306 (task AUG-200): key(s) {evidence_run_id} outside the declared canon
[warn] tasks.jsonl line 317 (task INT-CI-003): ci_result "PASS" is free-form — not in the ci_result vocabulary {GREEN,RED,SKIP} (valid: that vocabulary or the structured form {"status":"pass|fail|skip|pending","details":"<prose>"}; writes now enforce this; hand-edit the row or rewrite via boardctl update)
[warn] tasks.jsonl line 317 (task INT-CI-003): title carries "P1" but priority is "P2" — the priority field wins; rewrite the title with 'boardctl update INT-CI-003 --title', or fix the field with 'boardctl update INT-CI-003 --priority <Pn>', or re-file the row with 'boardctl create --id INT-CI-003 --force --priority <Pn>' if it should be re-filed
[warn] tasks.jsonl line 317 (task INT-CI-003): key(s) {evidence_run_id} outside the declared canon
[warn] events.jsonl line 152: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 153: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 154: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 155: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 156: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 157: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 158: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 159: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 160: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 190: duplicate event id 181 (also line 189) — benign legacy duplicates exist on live boards
[warn] events.jsonl line 194: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 195: event id "auger-2026-09-29-00-41-00" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 196: event id "auger-2026-09-29-02-47-35" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 197: event id "auger-2026-09-29-03-09-30" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 198: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 199: event id "auger-2026-09-29-08-28-18" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 200: event id "EVT-AUG059-MERGE-01" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 201: event id "EVT-AUG088-CLOSE-01" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 202: event id "auger-pm-2026-09-29-16-56-36" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 203: event id "auger-qa-2026-09-29-18-05-04" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 204: event id "auger-foreman-auger-2026-09-29-20-18-31" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 205: event id "EV-README-002-close" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 206: event id "EV-README-003-close" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 207: event id "EVT-AUG058-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 209: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 212: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 213: event id "EVT-AUG093-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 215: event id "EVT-AUG080-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 216: event id "EVT-AUG086-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 218: event id "EVT-STALE-REVIEW002" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 219: event id "EVT-STALE-REVIEW003" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 220: event id "EVT-STALE-RELEASE007" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 221: event id "EVT-STALE-RELEASE008" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 222: event id "EVT-STALE-RELEASE009" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 223: event id "EVT-STALE-AUG039" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 224: event id "EVT-QA-AUGER-9" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 225: event id "EVT-AUG090-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 226: event id "EVT-AUG060-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 229: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 231: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 233: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 239: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 242: event id "EVT-1791367502" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 243: event id "EVT-aug045-close" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 244: event id "EVT-aug053-decision" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 245: event id "EVT-aug065-scope" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 246: event id "EVT-df14-rows" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 247: event id "AUG-094" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 248: event id "EVT-aug066-close" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 249: event id "EVT-aug067-close" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 253: event id "evt-20261011-050422" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 255: event id "evt-doc010-close" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 261: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 262: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 263: event id "evt-20261012-0738-idle" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 265: event id "evt-20261012-092829-idle" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 266: event id "evt-20261012-095546-idle" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 267: event id "evt-20261012-143403-idle" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 268: event id "evt-20261012-150816-idle" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 271: event id "evt-20261012-174021-idle" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 272: event id "" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 273: event id "evt-aug101-failed-dispatch-2026-10-13-02-50-41" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 278: event id "evt-20261013-172800-aug096-099" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 280: event id "evt-20261014-041740-idle" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 281: event id "evt-20261014-121553-deps" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 282: duplicate event id 1 (also line 1) — benign legacy duplicates exist on live boards
[warn] events.jsonl line 283: event id "evt-20261015-120500-qa10" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 284: event id "evt-20261015-194738-rev005" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 285: duplicate event id 1 (also line 1) — benign legacy duplicates exist on live boards
[warn] events.jsonl line 286: event id "evt-20261017-aug104-close" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 287: event id "evt-auger-foreman-2026-10-17-22-34-23" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 311: event id "EVT-AUG073-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 312: event id "EVT-AUG063-CLOSE" is not a JSON number (legacy shape tolerated)
[warn] events.jsonl line 387: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 388: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 389: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 390: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 402: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 403: event has no id field (legacy shape tolerated)
[warn] events.jsonl line 428: duplicate event id 1 (also line 1) — benign legacy duplicates exist on live boards
RESULT: OK (450 warning(s))

[exit=0]

## tamper diff (one block changed in specs/spec-approval.xml, uncommitted)
$ git diff -- specs/spec-approval.xml
diff --git a/specs/spec-approval.xml b/specs/spec-approval.xml
index 6cada02..9aa5d5a 100644
--- a/specs/spec-approval.xml
+++ b/specs/spec-approval.xml
@@ -18,7 +18,7 @@
   <requirement id="SPEC-APPROVAL-BIND" kind="requirement" status="active" version="1.0.0"
                applies-to="auger.spec.approval" verification="test"
                verifies="SPEC-APPROVAL-V1 SPEC-APPROVAL-V2 SPEC-APPROVAL-V3">
-    The approval leg binds an approved task packet to canonical board rows: a writer path runs
+    TAMPERED AFTER APPROVAL: the approval leg binds an approved packet to canonical rows: a writer path runs
     `auger spec task-packet`, records the plan decision with `auger spec plan-approve --digest`,
     stamps packet id, packet digest, the generated trace marker and the ledger path onto the
     canonical loop row through `boardctl update --note` — never a hand-serialized JSONL edit —

[exit=0]

## tampered judge-packet MUST refuse (exit 2, stale-plan-digest naming both digests)
$ .venv/bin/python auger.py spec judge-packet specs --plan AUG-201-PLAN --row AUG-201-APPROVAL --board .coding-hermes/board
spec error (stale-plan-digest): AUG-201-PLAN: approved plan 5a153f7f5bd4cf286162b98560c7b5a4538ece8e84099ac42d22e130aaadca14 does not match the current plan 461f8fe36fa62f7449818c716a233c02a79a2282ec3a1b2c90130f14bdc15cbe — the plan changed after approval, so re-approve the new digest

[exit=2]

## restore: git checkout -- specs/spec-approval.xml (no silent refresh)
$ git checkout -- specs/spec-approval.xml

[exit=0]

## restored judge-packet succeeds again (exit 0 on the approved digest)
$ .venv/bin/python auger.py spec judge-packet specs --plan AUG-201-PLAN --row AUG-201-APPROVAL --board .coding-hermes/board
{
  "digest": "5a153f7f5bd4cf286162b98560c7b5a4538ece8e84099ac42d22e130aaadca14",
  "packet": {
    "acceptance": [
      {
        "id": "SPEC-APPROVAL-AC1",
        "text": "a writer path that for a spec-bearing row runs auger spec task-packet SPECSROOT --task TASKID, records the approval via auger spec plan-approve --plan PLANID --digest DIGEST --approver NAME --ledger DIR, and writes packet id, digest, trace and ledger path onto the canonical board row with boardctl update (style-preserving one-line physical diff)."
      },
      {
        "id": "SPEC-APPROVAL-AC2",
        "text": "after the write, auger spec judge-packet --plan PLANID --row ROWID --board .coding-hermes/board succeeds (exit 0, packet path on stdout) against the real board, proving the row carries what judge intake requires."
      },
      {
        "id": "SPEC-APPROVAL-AC3",
        "text": "tamper evidence proven: change one block in the spec corpus after approval and judge-packet refuses with a typed refusal naming the offending ids; the row digest cannot be silently refreshed - a new ledger decision is required."
      },
      {
        "id": "SPEC-APPROVAL-AC4",
        "text": "proven end-to-end on one real row in this repo with the row id, packet digest and ledger record named in the evidence."
      },
      {
        "id": "SPEC-APPROVAL-AC5",
        "text": "no full-file re-serialization of tasks.jsonl (one removed plus one added physical line for the touched row); boardctl validate error count stays at the pre-write baseline of 0."
      }
    ],
    "acceptance_criteria": "SPEC-APPROVAL-AC1: a writer path that for a spec-bearing row runs auger spec task-packet SPECSROOT --task TASKID, records the approval via auger spec plan-approve --plan PLANID --digest DIGEST --approver NAME --ledger DIR, and writes packet id, digest, trace and ledger path onto the canonical board row with boardctl update (style-preserving one-line physical diff).\nSPEC-APPROVAL-AC2: after the write, auger spec judge-packet --plan PLANID --row ROWID --board .coding-hermes/board succeeds (exit 0, packet path on stdout) against the real board, proving the row carries what judge intake requires.\nSPEC-APPROVAL-AC3: tamper evidence proven: change one block in the spec corpus after approval and judge-packet refuses with a typed refusal naming the offending ids; the row digest cannot be silently refreshed - a new ledger decision is required.\nSPEC-APPROVAL-AC4: proven end-to-end on one real row in this repo with the row id, packet digest and ledger record named in the evidence.\nSPEC-APPROVAL-AC5: no full-file re-serialization of tasks.jsonl (one removed plus one added physical line for the touched row); boardctl validate error count stays at the pre-write baseline of 0.",
    "board_acceptance_criteria": "SPEC-APPROVAL-AC1: a writer path that for a spec-bearing row runs auger spec task-packet SPECSROOT --task TASKID, records the approval via auger spec plan-approve --plan PLANID --digest DIGEST --approver NAME --ledger DIR, and writes packet id, digest, trace and ledger path onto the canonical board row with boardctl update (style-preserving one-line physical diff).\nSPEC-APPROVAL-AC2: after the write, auger spec judge-packet --plan PLANID --row ROWID --board .coding-hermes/board succeeds (exit 0, packet path on stdout) against the real board, proving the row carries what judge intake requires.\nSPEC-APPROVAL-AC3: tamper evidence proven: change one block in the spec corpus after approval and judge-packet refuses with a typed refusal naming the offending ids; the row digest cannot be silently refreshed - a new ledger decision is required.\nSPEC-APPROVAL-AC4: proven end-to-end on one real row in this repo with the row id, packet digest and ledger record named in the evidence.\nSPEC-APPROVAL-AC5: no full-file re-serialization of tasks.jsonl (one removed plus one added physical line for the touched row); boardctl validate error count stays at the pre-write baseline of 0.",
    "board_id": "AUG-201-APPROVAL",
    "ch_trace": {
      "row": "AUG-201-APPROVAL",
      "spec": [
        "SPEC-APPROVAL-BIND"
      ],
      "test": [
        "SPEC-APPROVAL-V1",
        "SPEC-APPROVAL-V2",
        "SPEC-APPROVAL-V3"
      ]
    },
    "digests": {
      "SPEC-APPROVAL-AC1": "05844764ca3057779a9e4c834b206d1d5949a88a53f671fb2f394953e2b6a16e",
      "SPEC-APPROVAL-AC2": "10c90180228f124b459eaa48067da163f03b21934ce3853f68c6af69e7bc2d83",
      "SPEC-APPROVAL-AC3": "66bb8afc64cced1dbf99f4c809bde58c9393d7009eecd319dfae5189d2dd9c8b",
      "SPEC-APPROVAL-AC4": "f7c2569d71374546a35889d2975f539ec0eefeced871f89e7bc1957eb7d3e32d",
      "SPEC-APPROVAL-AC5": "65e5ba97f8ae74c8767baa2e5cd1a2250bf61c8534d4ddb75db6d2a84f8416ae",
      "SPEC-APPROVAL-BIND": "7d310e0479f0d3b1294c4603964b12e0254f6f0ad7949751ae19b6f6aa3b5f35",
      "SPEC-APPROVAL-V1": "c9922ed8f508e3ba79f1638c7df281139e6964de04accb46650b8033a4a5ec8f",
      "SPEC-APPROVAL-V2": "6ed085c6f5b69f7f379dd12fa98195511c17374a7f7fee68a5d0ed9a8049b0d4",
      "SPEC-APPROVAL-V3": "2938b0c91f004eea7b278692b9f44c93b33d9556f8c4762084b32dffe3000313",
      "packet": "ef94f29b67c65ee4534b95a086d6d1ce0159804888300865a43fc35e13cbf5b9",
      "plan": "5a153f7f5bd4cf286162b98560c7b5a4538ece8e84099ac42d22e130aaadca14"
    },
    "id_mapping": {
      "auger_task_id": "AUG-201-APPROVAL",
      "board_id": "AUG-201-APPROVAL",
      "gitreins_task_id": "AUG-201-APPROVAL"
    },
    "packet_version": "1.0",
    "plan": {
      "digest": "5a153f7f5bd4cf286162b98560c7b5a4538ece8e84099ac42d22e130aaadca14",
      "plan": "AUG-201-PLAN",
      "version": "1.0.0"
    },
    "scope": {
      "in_scope": [
        "SPEC-APPROVAL-BIND"
      ],
      "out_of_scope": [
        "SPEC-APPROVAL-DISPATCH"
      ]
    },
    "sources": {
      "spec-approval.xml": "546f6c631ddb96c85c03f9b8b3a3be8932958f92238e4c64c7cee9662a41171a",
      "spec-graph.xml": "e5f9f79ce23511b15c256be6290c2edde08054a53c51a29f92f7b2ac3969f974",
      "spec-verbs.xml": "a90d4e4a8446c2c65713a28c5d7a7bd9c52abb14d9f70becc7aad36a3624df86",
      "verification.xml": "c7351162e3cec86bcde85efc118daefcdde9ecadf4c438934a984a1328ae623c"
    },
    "spec_blocks": [
      {
        "digest": "7d310e0479f0d3b1294c4603964b12e0254f6f0ad7949751ae19b6f6aa3b5f35",
        "id": "SPEC-APPROVAL-BIND",
        "kind": "requirement",
        "source": "spec-approval.xml#SPEC-APPROVAL-BIND",
        "status": "active",
        "version": "1.0.0"
      },
      {
        "digest": "05844764ca3057779a9e4c834b206d1d5949a88a53f671fb2f394953e2b6a16e",
        "id": "SPEC-APPROVAL-AC1",
        "kind": "acceptance",
        "source": "spec-approval.xml#SPEC-APPROVAL-AC1",
        "status": "active",
        "version": "1.0.0"
      },
      {
        "digest": "10c90180228f124b459eaa48067da163f03b21934ce3853f68c6af69e7bc2d83",
        "id": "SPEC-APPROVAL-AC2",
        "kind": "acceptance",
        "source": "spec-approval.xml#SPEC-APPROVAL-AC2",
        "status": "active",
        "version": "1.0.0"
      },
      {
        "digest": "66bb8afc64cced1dbf99f4c809bde58c9393d7009eecd319dfae5189d2dd9c8b",
        "id": "SPEC-APPROVAL-AC3",
        "kind": "acceptance",
        "source": "spec-approval.xml#SPEC-APPROVAL-AC3",
        "status": "active",
        "version": "1.0.0"
      },
      {
        "digest": "f7c2569d71374546a35889d2975f539ec0eefeced871f89e7bc1957eb7d3e32d",
        "id": "SPEC-APPROVAL-AC4",
        "kind": "acceptance",
        "source": "spec-approval.xml#SPEC-APPROVAL-AC4",
        "status": "active",
        "version": "1.0.0"
      },
      {
        "digest": "65e5ba97f8ae74c8767baa2e5cd1a2250bf61c8534d4ddb75db6d2a84f8416ae",
        "id": "SPEC-APPROVAL-AC5",
        "kind": "acceptance",
        "source": "spec-approval.xml#SPEC-APPROVAL-AC5",
        "status": "active",
        "version": "1.0.0"
      }
    ],
    "task": "AUG-201-APPROVAL",
    "test_refs": [
      {
        "digest": "c9922ed8f508e3ba79f1638c7df281139e6964de04accb46650b8033a4a5ec8f",
        "id": "SPEC-APPROVAL-V1",
        "kind": "verification",
        "path": "tests/test_row_approval_binding.py",
        "runner": "pytest",
        "selector": "test_align_writer_binds_approved_packet_and_judge_packet_succeeds",
        "source": "spec-approval.xml#SPEC-APPROVAL-V1",
        "status": "active",
        "version": "1.0.0"
      },
      {
        "digest": "6ed085c6f5b69f7f379dd12fa98195511c17374a7f7fee68a5d0ed9a8049b0d4",
        "id": "SPEC-APPROVAL-V2",
        "kind": "verification",
        "path": "tests/test_row_approval_binding.py",
        "runner": "pytest",
        "selector": "test_tampered_corpus_refuses_judge_packet_and_cannot_be_silently_refreshed",
        "source": "spec-approval.xml#SPEC-APPROVAL-V2",
        "status": "active",
        "version": "1.0.0"
      },
      {
        "digest": "2938b0c91f004eea7b278692b9f44c93b33d9556f8c4762084b32dffe3000313",
        "id": "SPEC-APPROVAL-V3",
        "kind": "verification",
        "path": "tests/test_row_approval_binding.py",
        "runner": "pytest",
        "selector": "test_the_checker_resolves_a_marker_exported_from_the_spec_root",
        "source": "spec-approval.xml#SPEC-APPROVAL-V3",
        "status": "active",
        "version": "1.0.0"
      }
    ],
    "worker_summary": null
  },
  "path": "specs/.auger/judge-packets/AUG-201-PLAN-AUG-201-APPROVAL.json"
}

[exit=0]

## ledger record (specs/.auger/plan-approvals.jsonl)
$ cat specs/.auger/plan-approvals.jsonl
{"approver": "auger-foreman-fastbuild-t3", "at": "2026-11-30T20:35:24.099467+00:00", "decision": "approved", "digest": "5a153f7f5bd4cf286162b98560c7b5a4538ece8e84099ac42d22e130aaadca14", "plan": "AUG-201-PLAN", "version": "1.0.0"}

[exit=0]

## boardctl show AUG-201 (canonical loop row note)
$ boardctl -C .coding-hermes/board show AUG-201
{
  "status": "pending",
  "id": "AUG-201",
  "title": "Approval leg of the spec-to-build loop: record the approved task-packet digest and trace on the canonical board row so the approved bytes are tamper-evidently bound",
  "detail": {
    "metadata": {},
    "fingerprint": "7f7229e1792eac72e7b7a89bf600ab5ca0d65f9a44ca9154606da2a65de4b5bc"
  },
  "priority": "P2",
  "source": null,
  "reasoning": "auger spec judge-packet refuses unless the canonical row carries the approved packet and the marker resolves to this row, this task and its own obligations; the approval ledger (spec plan-approve --digest) already binds decisions to the current digest. The missing piece is the write path: run spec task-packet, approve the digest into the ledger, and record packet id, digest, trace and ledger path on the canonical row via boardctl update - no hand-serialized JSONL edits. docs/XML-SPEC-COVERAGE.md lists approval-bound board write (R9) as designed only. This is the leg that makes worker and judge see the same bytes.",
  "review_notes": null,
  "ts": null,
  "complexity": 2,
  "created_at": "2026-11-22T15:38:16+00:00",
  "updated_at": "2026-11-30T20:35:24+00:00",
  "foreman_note": "auger-approval-binding: packet=AUG-201-APPROVAL digest=ef94f29b67c65ee4534b95a086d6d1ce0159804888300865a43fc35e13cbf5b9 plan=AUG-201-PLAN plan-digest=5a153f7f5bd4cf286162b98560c7b5a4538ece8e84099ac42d22e130aaadca14 ledger=/home/kara/worktrees/auger-AUG-201/specs/.auger/plan-approvals.jsonl judge-packet=/home/kara/worktrees/auger-AUG-201/specs/.auger/judge-packets/AUG-201-PLAN-AUG-201-APPROVAL.json trace=ch:trace row=AUG-201-APPROVAL spec=spec-approval.xml#AUG-201-APPROVAL test=tests/test_row_approval_binding.py::test_align_writer_binds_approved_packet_and_judge_packet_succeeds evidence=none:no-evidence-recorded verdict=none:not-judged commit=none:not-implemented witness=none:not-exported",
  "capability_tags": [
    "spec",
    "boardctl",
    "gitreins"
  ],
  "depends_on": [
    "AUG-200"
  ],
  "worker_status": "pending",
  "commit_hash": null,
  "guard_result": null,
  "ci_result": null,
  "worktree": null,
  "branch": null,
  "sessions": [
    "auger-spec-loop-filing-2026-11-22"
  ],
  "type": "feat",
  "acceptance_criteria": "AC1: a writer path that for a spec-bearing row runs auger spec task-packet SPECSROOT --task TASKID, records the approval via auger spec plan-approve --plan PLANID --digest DIGEST --approver NAME --ledger DIR, and writes packet id, digest, trace and ledger path onto the canonical board row with boardctl update (style-preserving one-line physical diff). AC2: after the write, auger spec judge-packet --plan PLANID --row ROWID --board .coding-hermes/board succeeds (exit 0, packet path on stdout) against the real board, proving the row carries what judge intake requires. AC3: tamper evidence proven: change one block in the spec corpus after approval and judge-packet refuses with a typed refusal naming the offending ids; the row digest cannot be silently refreshed - a new ledger decision is required. AC4: proven end-to-end on one real row in this repo with the row id, packet digest and ledger record named in the evidence. AC5: no full-file re-serialization of tasks.jsonl (one removed plus one added physical line for the touched row); boardctl validate error count stays at the pre-write baseline of 0.",
  "worker_summary": null,
  "completed_at": null
}

[exit=0]

## boardctl show AUG-201-APPROVAL (bind row carries the approved packet)
$ boardctl -C .coding-hermes/board show AUG-201-APPROVAL
{
  "status": "pending",
  "id": "AUG-201-APPROVAL",
  "title": "[scoped task] AUG-201-APPROVAL: Bind the approved AUG-201 task packet, its plan digest and its ledger record to the cano",
  "detail": {
    "fingerprint": "bef9708002974924a25b50e2364258332b5396bf31224879d951e584757ea8ef"
  },
  "priority": "P2",
  "source": null,
  "reasoning": "{\"acceptance\":[{\"applies_to\":[\"auger.spec.approval\"],\"edge\":\"acceptance\",\"id\":\"SPEC-APPROVAL-AC1\",\"kind\":\"acceptance\",\"method\":\"test\",\"path\":\"\",\"selector\":\"\",\"source\":\"spec-approval.xml#SPEC-APPROVAL-AC1\",\"status\":\"active\",\"text\":\"a writer path that for a spec-bearing row runs auger spec task-packet SPECSROOT --task TASKID, records the approval via auger spec plan-approve --plan PLANID --digest DIGEST --approver NAME --ledger DIR, and writes packet id, digest, trace and ledger path onto the canonical board row with boardctl update (style-preserving one-line physical diff).\",\"version\":\"1.0.0\"},{\"applies_to\":[\"auger.spec.approval\"],\"edge\":\"acceptance\",\"id\":\"SPEC-APPROVAL-AC2\",\"kind\":\"acceptance\",\"method\":\"test\",\"path\":\"\",\"selector\":\"\",\"source\":\"spec-approval.xml#SPEC-APPROVAL-AC2\",\"status\":\"active\",\"text\":\"after the write, auger spec judge-packet --plan PLANID --row ROWID --board .coding-hermes/board succeeds (exit 0, packet path on stdout) against the real board, proving the row carries what judge intake requires.\",\"version\":\"1.0.0\"},{\"applies_to\":[\"auger.spec.approval\"],\"edge\":\"acceptance\",\"id\":\"SPEC-APPROVAL-AC3\",\"kind\":\"acceptance\",\"method\":\"test\",\"path\":\"\",\"selector\":\"\",\"source\":\"spec-approval.xml#SPEC-APPROVAL-AC3\",\"status\":\"active\",\"text\":\"tamper evidence proven: change one block in the spec corpus after approval and judge-packet refuses with a typed refusal naming the offending ids; the row digest cannot be silently refreshed - a new ledger decision is required.\",\"version\":\"1.0.0\"},{\"applies_to\":[\"auger.spec.approval\"],\"edge\":\"acceptance\",\"id\":\"SPEC-APPROVAL-AC4\",\"kind\":\"acceptance\",\"method\":\"test\",\"path\":\"\",\"selector\":\"\",\"source\":\"spec-approval.xml#SPEC-APPROVAL-AC4\",\"status\":\"active\",\"text\":\"proven end-to-end on one real row in this repo with the row id, packet digest and ledger record named in the evidence.\",\"version\":\"1.0.0\"},{\"applies_to\":[\"auger.spec.approval\"],\"edge\":\"acceptance\",\"id\":\"SPEC-APPROVAL-AC5\",\"kind\":\"acceptance\",\"method\":\"test\",\"path\":\"\",\"selector\":\"\",\"source\":\"spec-approval.xml#SPEC-APPROVAL-AC5\",\"status\":\"active\",\"text\":\"no full-file re-serialization of tasks.jsonl (one removed plus one added physical line for the touched row); boardctl validate error count stays at the pre-write baseline of 0.\",\"version\":\"1.0.0\"}],\"acknowledges\":[],\"applies_to\":[\"auger.spec.approval\"],\"in_scope\":[{\"applies_to\":[\"auger.spec.approval\"],\"edge\":\"in-scope\",\"id\":\"SPEC-APPROVAL-BIND\",\"kind\":\"requirement\",\"method\":\"test\",\"path\":\"\",\"selector\":\"\",\"source\":\"spec-approval.xml#SPEC-APPROVAL-BIND\",\"status\":\"active\",\"text\":\"The approval leg binds an approved task packet to canonical board rows: a writer path runs `auger spec task-packet`, records the plan decision with `auger spec plan-approve --digest`, stamps packet id, packet digest, the generated trace marker and the ledger path onto the canonical loop row through `boardctl update --note` — never a hand-serialized JSONL edit — exports the approval-bound bind row through `auger spec task-export`, and then `auger spec judge-packet` accepts that row, because the bytes worker and judge read are the bytes that were approved. The checker that gates the recorded rows resolves the exporter's spec-root-relative provenance (`file.xml#ID`, the source the corpus loader itself stamps) before refusing it, so the write path's own output is committable.\",\"version\":\"1.0.0\"}],\"method\":\"test\",\"out_of_scope\":[{\"applies_to\":[],\"edge\":\"out-of-scope\",\"id\":\"SPEC-APPROVAL-DISPATCH\",\"kind\":\"requirement\",\"method\":\"inspection\",\"path\":\"\",\"reason\":\"the scheduler dispatch seam is a later wave's scope\",\"selector\":\"\",\"source\":\"spec-approval.xml#SPEC-APPROVAL-DISPATCH\",\"status\":\"active\",\"text\":\"A later wave owns the scheduler-dispatch surface; the approval leg writes no dispatch and starts no judge.\",\"version\":\"1.0.0\"}],\"prose\":\"Bind the approved AUG-201 task packet, its plan digest and its ledger record to the canonical board row, so worker and judge read the same bytes.\",\"scope_version\":null,\"source\":\"spec-approval.xml#AUG-201-APPROVAL\",\"status\":\"active\",\"task\":\"AUG-201-APPROVAL\",\"version\":\"1.0.0\"}\nch:trace row=AUG-201-APPROVAL spec=spec-approval.xml#AUG-201-APPROVAL test=tests/test_row_approval_binding.py::test_align_writer_binds_approved_packet_and_judge_packet_succeeds evidence=none:no-evidence-recorded verdict=none:not-judged commit=none:not-implemented witness=none:not-exported",
  "review_notes": null,
  "ts": null,
  "complexity": 3,
  "created_at": "2026-11-30T20:35:24Z",
  "updated_at": "2026-11-30T20:35:24Z",
  "foreman_note": null,
  "capability_tags": [
    "in-scope:SPEC-APPROVAL-BIND@1.0.0",
    "acceptance:SPEC-APPROVAL-AC1@1.0.0",
    "acceptance:SPEC-APPROVAL-AC2@1.0.0",
    "acceptance:SPEC-APPROVAL-AC3@1.0.0",
    "acceptance:SPEC-APPROVAL-AC4@1.0.0",
    "acceptance:SPEC-APPROVAL-AC5@1.0.0",
    "out-of-scope:SPEC-APPROVAL-DISPATCH@1.0.0"
  ],
  "depends_on": [],
  "worker_status": "pending",
  "commit_hash": null,
  "guard_result": null,
  "ci_result": null,
  "worktree": null,
  "branch": null,
  "sessions": null,
  "type": null,
  "worker_summary": null,
  "completed_at": null,
  "acceptance_criteria": "SPEC-APPROVAL-AC1: a writer path that for a spec-bearing row runs auger spec task-packet SPECSROOT --task TASKID, records the approval via auger spec plan-approve --plan PLANID --digest DIGEST --approver NAME --ledger DIR, and writes packet id, digest, trace and ledger path onto the canonical board row with boardctl update (style-preserving one-line physical diff).\nSPEC-APPROVAL-AC2: after the write, auger spec judge-packet --plan PLANID --row ROWID --board .coding-hermes/board succeeds (exit 0, packet path on stdout) against the real board, proving the row carries what judge intake requires.\nSPEC-APPROVAL-AC3: tamper evidence proven: change one block in the spec corpus after approval and judge-packet refuses with a typed refusal naming the offending ids; the row digest cannot be silently refreshed - a new ledger decision is required.\nSPEC-APPROVAL-AC4: proven end-to-end on one real row in this repo with the row id, packet digest and ledger record named in the evidence.\nSPEC-APPROVAL-AC5: no full-file re-serialization of tasks.jsonl (one removed plus one added physical line for the touched row); boardctl validate error count stays at the pre-write baseline of 0.",
  "blocked_reason": null
}

[exit=0]
