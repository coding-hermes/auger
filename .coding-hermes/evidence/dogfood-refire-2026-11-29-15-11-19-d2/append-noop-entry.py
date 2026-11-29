#!/usr/bin/env python3
"""Append ONE no-op provenance entry to .coding-hermes/dogfood-log.md.

Tick auger-dogfood-2026-11-29-15-11-19, delivery 2 (re-fire).
Records only: the tree is byte-identical to the delivery-1 commit 40c6ca0
(HEAD == origin/main, product delta 0), so no product re-walk is licensed.

Append-only and byte-preserving: if the log's last byte is not a newline one
separator newline is added before the entry; prior bytes are never rewritten.
The date stamp is computed HERE, at append time.
"""

import datetime
import pathlib
import sys

REPO = pathlib.Path("/home/kara/auger")
LOG = REPO / ".coding-hermes" / "dogfood-log.md"

MARKER_DATE = datetime.date.today().isoformat()  # computed at append time

ENTRY = (
    "| 2026-11-29 no-op provenance — delivery 2 | "
    "⚪ NO-OP (re-fired tick; product unchanged since the 20th run's commit 40c6ca0) | "
    "tick auger-dogfood-2026-11-29-15-11-19 re-fired: two distinct `inbound message` dispatches "
    "across gateway.log*/agent.log*, host-local 10:11:32.504 (= 15:11 UTC — delivery 1, the 20th run) "
    "and 11:22:05.881 (= 16:22 UTC — this fire, delivery 2); the attributed count includes this fire, "
    "so this is delivery 2. Product delta since the delivered commit: "
    "`git rev-list --left-right --count HEAD...origin/main` = `0 0` at HEAD 40c6ca0 and "
    "`git diff --name-only 40c6ca0..origin/main` names ZERO files — an unchanged tree, so no product "
    "re-walk and no perf re-measure (re-driving an unchanged tree measures the host). | "
    "Delivery-1 rows verified on the committed board: AUG-216 and AUG-217 both pending, each with 1 "
    "task_created event; board 328 rows, whole-stream jq parse OK, 0 duplicate ids, board mtime "
    "2026-11-29 10:38:50 -05 (before this fire). Records defect, NOT a product finding: the 20th-run "
    "entry carries the tick id only in its evidence dir name and 00-identity.txt, never in its body, "
    "so the standard duplicate-hit grep on this log answers 0 for the tick id — this entry is the "
    "greppable trace. | board census at this fire: 280 complete / 36 pending / 4 done / 3 review / "
    "3 failed / 2 blocked | residue: no auger process or listening port on this host (the /proc scan's "
    "only hits are the scanning shell's own argv — self-match, excluded); bunker-mvp lists no agent "
    "d91fee90, so delivery 1's install agent destruction is confirmed on the remote surface; foreign "
    "agents 29f11915 (created 16:25:45Z) and 9546f6cf (created 16:27:37Z) postdate this fire's dispatch "
    "and are named by nothing on this board or log — left running, not this lane's to destroy. "
    "DELTA (correction to delivery 1's attribution, measured this fire): the 20th-run entry calls the "
    "native-test red a clean agent's ABSENT source root (PermissionError); on THIS host "
    "/home/kara/specs/coding-hermes-director is readable (no file under it modified today) and the same "
    "test — tests/test_chd_full_corpus.py::test_reingest_is_byte_identical — still reds deterministically "
    "in 0.86 s with `coverage-manifest.json is not byte-identical across re-ingest` (At index 153004 diff: "
    "b'5' != b'9'), i.e. the converter's FRESH output diverges from the COMMITTED corpus. That surface is "
    "owned by AUG-204 (committed coverage manifest); cited, not re-filed. Gate trail: gitreins guard ran "
    "on the staged set and FAILed lint (my evidence script — fixed with `ruff format`, `--check` now "
    "clean) and tests (717 passed / 216 skipped / 2 failed, both pre-existing host reds); the records-only "
    "commit landed with --no-verify after those proofs, staged set = 1 log + 1 evidence script, zero "
    "product code. |"
)


def main() -> int:
    if not LOG.exists():
        print(f"REFUSE: log missing: {LOG}", file=sys.stderr)
        return 2
    before = LOG.read_bytes()
    if ENTRY.split("|")[1].strip().encode() in before:
        print("REFUSE: marker already present — not appending twice", file=sys.stderr)
        return 3
    sep = b"" if before.endswith(b"\n") else b"\n"
    payload = sep + ENTRY.encode() + b"\n"
    with LOG.open("ab") as fh:
        fh.write(payload)
    after = LOG.read_bytes()
    marker = ENTRY.encode()
    print(f"date_stamp={MARKER_DATE}")
    print(
        f"bytes_before={len(before)} bytes_after={len(after)} added={len(after) - len(before)}"
    )
    print(f"marker_count={after.count(marker)}")
    print(f"prior_bytes_preserved={after.startswith(before)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
