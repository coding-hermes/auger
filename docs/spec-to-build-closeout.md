# The spec-to-build closeout flow (AUG-202: the judge leg)

The spec-to-build loop has three legs, and the first two landed:

- build (AUG-200) — the worker brief is resolved from the row's spec query
  (`auger spec context` / `recall` through `scripts/dispatch_spec_enrich.py`);
- approval (AUG-201) — the approved task packet is bound to the canonical board
  row: packet id, digest, plan digest, trace, ledger path and the emitted
  judge-packet path are recorded on the row by `scripts/bind_row_approval.py`.
- judge (AUG-202, this document) — a row CLOSES through its judge packet, so the
  tier-2 judge grades the same approved scope the worker built from.

## The flow, one command at a time

`scripts/judge_packet_closeout.py` chains the three steps that were previously
four separate operator actions (emit, read, dispatch, record) into one
typed-refusal-or-evidence flow:

```
python3 scripts/judge_packet_closeout.py \
  --spec-root specs --plan AUG-201-PLAN --row AUG-201-APPROVAL \
  --board .coding-hermes/board --ledger specs/.auger \
  --repo-root . \
  [--packet-file PATH] [--skip-judge] [--skip-tier2] [--record] [--out PATH]
```

1. **Emit** — `auger spec judge-packet` produces the GitReins packet from the
   APPROVED row (exit 0 = packet path on stdout; exit 2 = a typed refusal). The
   emitter is the verb; the flow never re-derives a scope or a digest.
2. **Parity (AC2)** — the digest is read three ways, and all three must name
   the same value or the flow refuses before any judge runs:
   - `brief_digest`: sha256 of the approved packet bytes the row's `reasoning`
     carries (what the worker brief was built from);
   - `packet_digest`: the `digests.packet` value inside the judge packet file;
   - `ledger_digest`: the digest the latest record for the plan in
     `plan-approvals.jsonl` decided (this must equal the packet's `plan` digest).
   Two more readbacks bind the packet to the row: `board_id` parity and the
   board's acceptance criteria carried VERBATIM.
3. **Judge (AC3/AC4)** — the packet is handed to the REAL GitReins judge the
   way `tests/test_auger_task_packet.py` wires it (`task.board_task` +
   `task.auger_packet`), under the GitReins checkout's own interpreter
   (`--gitreins-root/--judge-python`, default `/home/kara/gitreins/.venv/bin/python`).
   The packet's tracked test obligations are graded at tier 1; a packet that
   fails `TaskPacketAdapter` validation degrades to a tier-1-only FAIL and
   tier 2 is never invoked; tier 2 (when reached) reads the packet's scope,
   criteria and digests from the prepared task context.
4. **Record (AC1)** — `--record` appends one note onto the row through
   `boardctl update` (a style-preserving one-line note append; the row's
   criteria, identity and reasoning are untouched) and reads it back. The note
   carries the row, the judge run id, the verdict (PASS/FAIL), the verdict
   file path, the packet path and both digests. The flow never flips a row
   status: board closeout is the foreman's act.

Exit codes: `0` PASS closeout, `3` FAIL verdict (recorded honestly), `1` the
judge leg could not run (never a fake success), `2` a typed refusal
(`emit-refused`, `packet-file-corrupt`, `parity-refused`, `board-row-missing`,
`approval-ledger-missing`, `record-refused`).

## Why parity is the point

The row's reasoning carries the approved task packet byte for byte, and the
digest an approval is bound to is the sha256 of those canonical bytes. Recomput
ing that digest from the row and comparing it with the packet metadata and the
ledger decision proves worker and judge grade the same approved data — the
"AUG-200 brief and the judge criteria come from one packet digest" property this
row exists to make operational (its `parity` block is the recorded proof).

## Closeout rules (the foreman's part)

The real row closeout reuses the existing evidence-run-id convention:
`evidence_run_id` = the GitReins run id (the `<date>/<run>` directory under
`.gitreins/history/` whose `verdict.json` carries `passed`), recorded on the row
with the packet digest and the judge-packet path. The flow's printed record
contains exactly these values for `boardctl update`.
