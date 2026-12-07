# DRIVER auger fast loop (AUG- rows) — armed 2026-12-07, owner green light

## Mission
Rip the open AUG- rows on the auger board (open=N printed at arm is the authoritative
census — 23 pending + 2 review expected). Board rows are the authoritative spec.
Known priority rows: AUG-166 (real-consumer HTTP adoption), AUG-178/AUG-180 (DuckBrain
search reliability — coordinate with DuckBrain owners, do not patch duckbrain from this
repo), AUG-220 (GitReins Go-packet consumer), AUG-224 (stale claim — verify in tree,
close-on-evidence if the named test passes: already re-proven PASS 2026-12-07,
tests/test_board_evidence_audit.py::test_no_complete_row_carries_a_fabricated_label).
RELEASE-019 (release held for candidate-bound evidence) is owner-gated: do NOT cut a
release from this rip; verify ACs only.

## Auger laws (BINDING)
- Workdir: /home/kara/auger on main (origin/main parity required before each push).
- Test suite: `.venv/bin/python -m pytest -q -p no:cacheprovider` (1,043 collected);
  a row's gate = full suite green at the MERGED tip in the canonical checkout,
  not just the worktree.
- Close order: gitreins judge -> FF merge -> boardctl update --status complete
  --evidence-run-id <bare-hex> --commit-hash <graded tip> -> gitreins task complete.
  REBASE BEFORE JUDGE, ALWAYS.
- AUG-224 is a CLOSE-ON-EVIDENCE row: verify the named test passes at the current tip
  (it does, proven 2026-12-07), bind evidence, close — do NOT re-implement.
- AUG-178/180 are DuckBrain-owned findings: diagnosis from THIS side only
  (reproduce + document); any store-side repair files a duckbrain board row instead.
- AUG-220 touches the GitReins consumer: if the fix belongs to gitreins, file a GR row
  there with the exact repro; land auger-side changes only.
- RELEASE-019 is owner-gated (first v0.4.0 cut needs his confirmation): verify + document,
  never tag.
- Waves <=4, workers on morph lanes (morph-kimik31 / morph-dsv41flash), foreman
  morph-kimik31. Verify seats from state.db session_model_usage, never labels.
- Board is git-tracked: board-only commits separate from code commits.
- auger-foreman scheduler lane was ALREADY disabled at arm (pre-paused, not by this
  rip): if this loop dies mid-flight, restore it MANUALLY via
  scheduler-lane.py + fleet-sync, do not assume an EXIT trap owns it.

## Co-existence
- code-factory fast loop (proc_19aed0f4e4b7) is live on a DIFFERENT board/workdir:
  do not touch CF rows; if dispatch contends at session.create, rotate lanes and
  hold (loop retry/backoff covers it) — never kill the sibling fleet's loop.

## Bounds
- MAX_ITERS=14; on BOARD CLEAR print and exit 0. Lane rotation: morph-kimik31@morph,
  morph-dsv41flash-1017@morph, glm-5.3-flash@ollama-cloud, deepseek-v4-flash@deepseek
  (PAYG last).
