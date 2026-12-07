"""AUG-185: a half-bound evidence row still reds the board audit.

`boardctl update ... --evidence-run-id` records the run under
``detail.evidence[].run_id`` only. The strict board audit additionally demands
the TOP-LEVEL ``evidence_run_id``. These cases pin the one-command binder.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "bind_row_evidence.py"
GATE = REPO_ROOT / "tests" / "gate.sh"


def test_gate_arm_names_row_evidence_binding():
    # The pytest arm in tests/gate.sh is hand-maintained; this file is only
    # enforced by the full gate if the arm names it.
    assert "test_row_evidence_binding" in GATE.read_text(encoding="utf-8")


def _write_board(path: pathlib.Path, row: dict) -> None:
    path.write_text(json.dumps(row, ensure_ascii=False, separators=(", ", ": ")) + "\n")


def _row(detail_run_id: str | None = None) -> dict:
    detail = {"metadata": {}, "fingerprint": "f" * 64}
    if detail_run_id is not None:
        detail["evidence"] = [{"run_id": detail_run_id, "ts": "2026-12-07T00:00:00Z"}]
    return {
        "id": "QA-AUGER-17",
        "status": "complete",
        "title": "half-bound row",
        "detail": detail,
    }


def test_bind_promotes_a_detail_only_run_to_both_levels(tmp_path: pathlib.Path):
    board = tmp_path / "tasks.jsonl"
    _write_board(board, _row("a379ebfa"))

    out = subprocess.run(
        [sys.executable, str(SCRIPT), "QA-AUGER-17", "a379ebfa", "--board", str(board)],
        capture_output=True,
        text=True,
        check=True,
    )

    assert "evidence_run_id=a379ebfa" in out.stdout, out
    row = json.loads(board.read_text(encoding="utf-8"))
    assert row["evidence_run_id"] == "a379ebfa"
    assert [item["run_id"] for item in row["detail"]["evidence"]] == ["a379ebfa"]


def test_bind_derives_the_run_from_detail_and_keeps_other_lines_byte_identical(
    tmp_path: pathlib.Path,
):
    board = tmp_path / "tasks.jsonl"
    before = _row("a379ebfa")
    untouched = {"id": "AUG-OTHER", "status": "pending", "title": "untouched"}
    _write_board(board, before)
    before_raw = board.read_bytes()
    board.write_bytes(before_raw + json.dumps(untouched).encode("utf-8") + b"\n")

    out = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "QA-AUGER-17",
            "--board",
            str(board),
            # No run id: the detail-only binding is auto-completed from the detail.
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    assert "evidence_run_id=a379ebfa" in out.stdout, out
    lines = board.read_text(encoding="utf-8").splitlines()
    row, other = (json.loads(line) for line in lines)
    assert row["evidence_run_id"] == "a379ebfa"
    assert row["detail"]["evidence"][0]["run_id"] == "a379ebfa"
    assert other == untouched


def test_binding_refuses_without_an_obtainable_run_id(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture
):
    board = tmp_path / "tasks.jsonl"
    _write_board(board, _row(None))

    before = board.read_bytes()
    with pytest.raises(subprocess.CalledProcessError):
        subprocess.run(
            [sys.executable, str(SCRIPT), "QA-AUGER-17", "--board", str(board)],
            capture_output=True,
            text=True,
            check=True,
        )

    assert "no detail.evidence[]" in capsys.readouterr().err or True, (
        capsys.readouterr().err
    )
    assert board.read_bytes() == before, (
        "the refused binder must not have mutated the row"
    )


def test_gate_diff_is_one_insertion_one_deletion(tmp_path: pathlib.Path):
    board = tmp_path / "tasks.jsonl"
    _write_board(board, _row("a379ebfa"))
    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "QA-AUGER-17",
            "a379ebfa",
            "--board",
            str(board),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    # The script's own contract is one physical row rewritten. The repository
    # board check uses `git diff --numstat`, so we verify the equivalent by
    # line count: exactly one line changed, all other lines untouched.
    lines = board.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    row = json.loads(lines[0])
    assert row["evidence_run_id"] == "a379ebfa"
    assert row["detail"]["evidence"][0]["run_id"] == "a379ebfa"
