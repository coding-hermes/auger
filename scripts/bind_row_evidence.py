#!/usr/bin/env python3
"""Bind a board row's evidence run at BOTH levels (AUG-185).

``boardctl update ... --evidence-run-id`` records the run under
``detail.evidence[].run_id`` only; ``tests/test_board_evidence_audit.py`` also
demands the machine-readable TOP-LEVEL ``evidence_run_id``. This helper writes
that field on the row named by id, and if the row already carries the run at the
detail level it auto-completes to both levels without changing any other row:

    python3 scripts/bind_row_evidence.py QA-AUGER-17 a379ebfa

Run id may be omitted when the detail level already carries one; the first
``detail.evidence[].run_id`` is then promoted. The board file is rewritten
atomically; every untouched line is byte-identical.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

BOARD = (
    Path(__file__).resolve().parent.parent / ".coding-hermes" / "board" / "tasks.jsonl"
)


def _detail_run_ids(row: dict) -> list[str]:
    detail = row.get("detail")
    if isinstance(detail, str):
        try:
            detail = json.loads(detail)
        except (ValueError, TypeError):
            detail = {}
    evidence = detail.get("evidence") if isinstance(detail, dict) else None
    if not isinstance(evidence, list):
        return []
    out: list[str] = []
    for item in evidence:
        if isinstance(item, dict):
            run = item.get("run_id")
            if isinstance(run, str) and run.strip():
                out.append(run.strip())
    return out


def bind(row_id: str, run_id: str | None, path: Path = BOARD) -> tuple[str, str, int]:
    """Return (row_id, run_id, changed_row_count) after binding in place."""
    if not path.exists():
        raise SystemExit(f"board file not found: {path}")
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    row_index: int | None = None
    for i, line in enumerate(lines):
        try:
            row = json.loads(line)
        except (ValueError, TypeError):
            continue
        if not isinstance(row, dict) or row.get("id") != row_id:
            continue
        row_index = i
        break
    if row_index is None:
        raise SystemExit(f"row {row_id!r} not found on {path}")

    row = json.loads(lines[row_index])
    detail_runs = _detail_run_ids(row)
    if run_id is None:
        if not detail_runs:
            raise SystemExit(
                f"row {row_id!r} carries no detail.evidence[].run_id to promote; "
                "pass the run id explicitly"
            )
        run_id = detail_runs[0]
    changed = 0
    if row.get("evidence_run_id") != run_id:
        row["evidence_run_id"] = run_id
        changed += 1
    # One command binds both levels: promote the top-level field onto `detail`
    # too when the detail level is empty, never overwrite a richer detail entry.
    if not detail_runs:
        detail = row.get("detail")
        if isinstance(detail, str):
            try:
                detail = json.loads(detail)
            except (ValueError, TypeError):
                detail = {}
        if not isinstance(detail, dict):
            detail = {}
        detail.setdefault("evidence", []).append({"run_id": run_id})
        row["detail"] = detail
        changed += 1

    if changed:
        lines[row_index] = (
            json.dumps(
                row, ensure_ascii=False, separators=(", ", ": "), sort_keys=False
            )
            + "\n"
        )
    staging = path.with_name(f"{path.name}.bind-row-evidence.tmp")
    with open(staging, "w", encoding="utf-8") as fh:
        fh.writelines(lines)
    os.replace(staging, path)
    return row_id, run_id, changed


def _board_path(argv: list[str]) -> tuple[list[str], Path]:
    if "--board" not in argv:
        return argv, BOARD
    index = argv.index("--board")
    if index + 1 >= len(argv):
        raise SystemExit("--board requires a path")
    path = Path(argv[index + 1])
    argv = argv[:index] + argv[index + 2 :]
    return argv, path


def main(argv: list[str]) -> int:
    argv, board_path = _board_path(list(argv))
    if len(argv) not in (1, 2):
        sys.exit(__doc__)
    row_id = argv[0]
    run_id = argv[1] if len(argv) == 2 else None
    _row, resolved, _changed = bind(row_id, run_id, board_path)
    print(f"{row_id}: evidence_run_id={resolved}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
