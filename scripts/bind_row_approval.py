#!/usr/bin/env python3
"""AUG-201: the approval leg — bind an approved task packet's bytes to canonical board rows.

The write path between the packet producer, the approval ledger and the judge consumer:

  1. `auger spec plan-draft <root> --plan <PLAN>`     -> plan digest + the task's packet digest
  2. `auger spec task-packet <root> --task <TASK>`    -> packet bytes, packet digest, ch:trace
     (cross-checked against the plan entry: two derivations of the same approved scope)
  3. `auger spec plan-approve --digest <PLAN DIGEST>` -> the append-only ledger decision
  4. `boardctl update <CANONICAL ROW> --note`         -> packet id, digest, trace, ledger and
     judge-packet path recorded on the canonical loop row (a note append; the row's criteria,
     identity and reasoning are untouched)
  5. `auger spec task-export --plan-digest <PACKET DIGEST>` -> the approval-bound bind row
     carrying the canonical packet byte for byte (boardctl `create`; refused, never overwrites,
     when a differing row of that id exists)
  6. `auger spec judge-packet`                        -> exit 0 with the packet path, or the
     writer fails with the refusal — AC2 is asserted, never assumed

Every canonical JSONL byte is written by `boardctl`; nothing here hand-serializes a row line.
Re-running is idempotent: the note is appended only once per digest, the bind row reads back
`unchanged`, and a fresh ledger decision is appended each run (append-only by design).

Usage (from the repository that owns both the corpus and the board):

  python3 scripts/bind_row_approval.py \
    --spec-root specs --task AUG-201-APPROVAL --plan AUG-201-PLAN \
    --board .coding-hermes/board --ledger specs/.auger \
    --canonical-row AUG-201 --approver <name>

Exit codes: 0 bound (judge-packet exited 0); 2 a typed refusal on the way; otherwise the
judge-packet exit code (2) with the refusal on stderr.
"""

from __future__ import annotations

import argparse
import difflib
import json
import subprocess
import sys
from pathlib import Path

NOTE_KEYWORD = "auger-approval-binding"
LEDGER_NAME = "plan-approvals.jsonl"


class BindingRefused(Exception):
    """A typed refusal with the step that refused, before the judge packet could bind."""


def _run(argv: list[str], step: str) -> subprocess.CompletedProcess:
    done = subprocess.run(argv, capture_output=True, text=True, check=False)
    done.argv = argv  # type: ignore[attr-defined]
    done.step = step  # type: ignore[attr-defined]
    return done


def _spec_json(auger: Path, argv: list[str], step: str) -> dict:
    done = _run([sys.executable, str(auger), "spec", *argv], step)
    if done.returncode != 0:
        raise BindingRefused(
            f"{step} exited {done.returncode}: {(done.stderr or done.stdout).strip()[:600]}"
        )
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise BindingRefused(
            f"{step} printed no JSON ({exc}): {done.stdout.strip()[:300]}"
        ) from None


def _boardctl(boardctl: str, board: Path, argv: list[str], step: str) -> dict | None:
    done = _run([boardctl, "-C", str(board), *argv], step)
    if step == "show" and done.returncode != 0:
        return None
    if done.returncode != 0:
        raise BindingRefused(
            f"{step} exited {done.returncode}: {(done.stderr or done.stdout).strip()[:600]}"
        )
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError:
        return None


def _row_lines(board: Path) -> list[str]:
    path = board / "tasks.jsonl"
    if not path.is_file():
        return []
    return (
        path.read_text(encoding="utf-8").rstrip("\n").split("\n")
        if path.stat().st_size
        else []
    )


def _line_delta(before: list[str], after: list[str]) -> dict:
    changed: list[str] = []
    added: list[str] = []
    removed: list[str] = []

    def ids(lines: list[str], window: tuple[int, int]) -> list[str]:
        found = []
        for line in lines[window[0] : window[1]]:
            try:
                found.append(json.loads(line).get("id") or "?")
            except json.JSONDecodeError:
                found.append("?")
        return found

    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
        None, before, after
    ).get_opcodes():
        if tag in ("replace", "delete"):
            changed.extend(ids(before, (i1, i2)))
        if tag in ("replace", "insert"):
            added.extend(ids(after, (j1, j2)))

    removed = [row_id for row_id in changed if row_id not in added]
    return {
        "before_lines": len(before),
        "after_lines": len(after),
        "added_ids": added,
        "changed_ids": changed,
        "removed_ids": removed,
    }


def bind(args: argparse.Namespace) -> dict:
    repo = Path(__file__).resolve().parents[1]
    auger = Path(args.auger).resolve() if args.auger else repo / "auger.py"
    spec_root = Path(args.spec_root).resolve()
    board = Path(args.board).resolve()
    ledger_dir = Path(args.ledger).resolve()
    boardctl = args.boardctl or "boardctl"

    before_lines = _row_lines(board)

    # 1+2. The approved scope, derived twice: as a plan entry and as a packet. The two digests
    # must agree, or the corpus moved between the derivations — refuse before any write.
    plan = _spec_json(
        auger, ["plan-draft", str(spec_root), "--plan", args.plan], "plan-draft"
    )
    entry = next((t for t in plan["tasks"] if t["task"] == args.task), None)
    if entry is None:
        raise BindingRefused(
            f"unknown-plan-task: {args.task} is not a task of plan {args.plan} (its tasks: "
            + ", ".join(t["task"] for t in plan["tasks"])
            + ")"
        )
    packet_run = _spec_json(
        auger, ["task-packet", str(spec_root), "--task", args.task], "task-packet"
    )
    if packet_run["digest"] != entry["packet_digest"]:
        raise BindingRefused(
            f"packet-derived-scope-drift: task-packet digest {packet_run['digest']} does not "
            f"match the plan entry digest {entry['packet_digest']} — re-draft before binding"
        )
    digest = packet_run["digest"]
    plan_digest = plan["digest"]
    trace = packet_run["trace"]

    # 3. The ledger decision: the LATEST record for the plan is the decision, and it is bound
    # to this plan's current version+digest (the verb refuses a stale or unreviewed digest).
    approve_argv = [
        "plan-approve",
        str(spec_root),
        "--plan",
        args.plan,
        "--approve",
        "--digest",
        plan_digest,
        "--approver",
        args.approver,
        "--ledger",
        str(ledger_dir),
    ]
    if args.at:
        approve_argv.extend(["--at", args.at])
    approve_run = _spec_json(auger, approve_argv, "plan-approve")
    approval_file = ledger_dir / LEDGER_NAME
    ledger_line = 0
    if approval_file.is_file():
        for number, line in enumerate(
            approval_file.read_text(encoding="utf-8").splitlines(), 1
        ):
            if not line.strip():
                continue
            try:
                if json.loads(line).get("plan") == args.plan:
                    ledger_line = number
            except json.JSONDecodeError:
                continue
    if ledger_line == 0:
        raise BindingRefused(
            f"approval-ledger-unverified: {approval_file} carries no record for {args.plan} "
            "after plan-approve reported recorded"
        )
    record = approve_run["record"]

    # 4. The canonical row's recording note. boardctl update appends a note and rewrites that
    # one row's physical line: packet id, packet digest, plan id, plan digest, the trace marker,
    # the ledger path and the judge-packet path, so every reader of the row sees the binding.
    judge_packet_path = ledger_dir / "judge-packets" / f"{args.plan}-{args.task}.json"
    note = (
        f"{NOTE_KEYWORD}: packet={args.task} digest={digest} plan={args.plan} "
        f"plan-digest={plan_digest} ledger={approval_file} "
        f"judge-packet={judge_packet_path} trace={trace}"
    )
    canonical = _boardctl(boardctl, board, ["show", args.canonical_row], "show")
    if canonical is None:
        raise BindingRefused(
            f"canonical-row-missing: {args.canonical_row} has no row on {board} to record the "
            "binding onto"
        )
    note_key = f"packet={args.task} digest={digest}"
    previous_note = str(canonical.get("foreman_note") or "")
    note_applied = False
    if note_key not in previous_note:
        _boardctl(
            boardctl, board, ["update", args.canonical_row, "--note", note], "update"
        )
        updated = _boardctl(boardctl, board, ["show", args.canonical_row], "show")
        if updated is None or note_key not in str(updated.get("foreman_note") or ""):
            raise BindingRefused(
                f"note-unverified: the recording note {note_key!r} did not read back from "
                f"{args.canonical_row} — the write is unproven"
            )
        note_applied = True

    # 5. The bind row: the approval-bound export. Boardctl `create` only — a differing row of
    # the same id is a `board-row-conflict` refusal, never an overwrite behind its owner.
    export = _spec_json(
        auger,
        [
            "task-export",
            str(spec_root),
            "--task",
            args.task,
            "--board",
            str(board),
            "--plan-digest",
            digest,
        ],
        "task-export",
    )
    bind_row = _boardctl(boardctl, board, ["show", args.task], "show")
    if bind_row is None:
        raise BindingRefused(
            f"bind-row-missing: {args.task} did not read back after task-export reported "
            f"{export.get('status')!r}"
        )
    bind_reasoning = str(bind_row.get("reasoning") or "")
    trace_bound = trace in bind_reasoning and digest in bind_reasoning
    criteria_match = (bind_row.get("acceptance_criteria") or "") == (
        export.get("readback", {}).get("acceptance_criteria") or ""
    )

    # 6. The judge intake: the assertion that worker and judge see the same bytes. Its exit
    # code is the writer's contract — a refusal here is the writer's answer, not a warning.
    done = _run(
        [
            sys.executable,
            str(auger),
            "spec",
            "judge-packet",
            str(spec_root),
            "--plan",
            args.plan,
            "--row",
            args.task,
            "--board",
            str(board),
            "--ledger",
            str(ledger_dir),
        ],
        "judge-packet",
    )
    summary = {
        "status": "bound" if done.returncode == 0 else "refused",
        "canonical_row": args.canonical_row,
        "bind_row": args.task,
        "row": args.task,
        "packet_id": args.task,
        "digest": digest,
        "plan": args.plan,
        "plan_digest": plan_digest,
        "trace": trace,
        "ledger": str(approval_file),
        "ledger_line": ledger_line,
        "ledger_record": record,
        "note": note,
        "note_applied": note_applied,
        "note_already_present": note_key in previous_note,
        "export_status": export.get("status"),
        "bind_row_trace_bound": trace_bound,
        "bind_row_criteria_match": criteria_match,
        "judge-packet-path": str(judge_packet_path),
        "judge_exit": done.returncode,
        "judge_stdout_path": "",
        "judge_stderr": (done.stderr or "").strip()[:600] if done.returncode else "",
        "board_diff": _line_delta(before_lines, _row_lines(board)),
    }
    if done.returncode == 0:
        try:
            summary["judge_stdout_path"] = json.loads(done.stdout)["path"]
        except (json.JSONDecodeError, KeyError):
            summary["judge_stdout_path"] = ""
            summary["status"] = "refused"
            summary["judge_stderr"] = "judge-packet printed no packet path"
    print(json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=False))
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bind an approved AUG-201 task packet to canonical board rows"
    )
    parser.add_argument("--auger", help="path to auger.py (default: this repo's)")
    parser.add_argument("--spec-root", required=True, help="the spec root directory")
    parser.add_argument(
        "--task", required=True, help="the <task> block id (= the bind row id)"
    )
    parser.add_argument("--plan", required=True, help="the plan id the task carries")
    parser.add_argument("--board", required=True, help="the canonical board dir")
    parser.add_argument(
        "--ledger", required=True, help="the plan approval ledger directory"
    )
    parser.add_argument(
        "--canonical-row",
        required=True,
        help="the existing canonical row id that receives the recording note",
    )
    parser.add_argument("--approver", required=True, help="who is approving the digest")
    parser.add_argument(
        "--boardctl", help="the boardctl binary (default: boardctl on PATH)"
    )
    parser.add_argument(
        "--at",
        help="the decision timestamp (default: the current UTC time, recorded by plan-approve)",
    )
    args = parser.parse_args()
    try:
        summary = bind(args)
    except BindingRefused as exc:
        print(json.dumps({"status": "refused", "refusal": str(exc)}), file=sys.stderr)
        return 2
    return 0 if summary["status"] == "bound" else (summary.get("judge_exit") or 1)


if __name__ == "__main__":
    raise SystemExit(main())
