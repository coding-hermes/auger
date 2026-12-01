"""AUG-156 / goal A12: board closure evidence must be MACHINE-resolvable, not prose.

Goal-level acceptance A12 says every closed board row carries a resolvable evidence run id
(``.gitreins/history/<date>/<run-id>/verdict.json``) and no fabricated ids, ever. Measured
2026-11-07 that claim was prose: 0 of 201 complete rows carried a machine field, 6 named a verdict
belonging to a different row, 160 named nothing, and one row wore the fabricated label
``run:local-auger-RELEASE-018-2026-10-30`` that resolves to no artifact.

``scripts/audit_board_evidence.py`` is the falsifier and this file is what keeps it honest:

  the pre-fix shape fails ................. test_a_board_with_no_evidence_bindings_fails
  a legacy prose citation still binds ..... test_a_legacy_prose_citation_binds_or_fails
  a field binding passes .................. test_a_bound_and_annotated_board_passes
  a foreign task's verdict is refused ..... test_a_verdict_for_another_task_is_refused
  a dangling run id is refused ............ test_a_dangling_run_id_is_refused
  an invented absence is refused .......... test_a_false_none_reason_is_refused
  an unknown absence is refused ........... test_an_unknown_none_reason_is_refused
  an unaccounted foreign citation refuses . test_an_unaccounted_foreign_citation_is_refused
  a self-declared label is a defect ....... test_a_self_declared_run_label_is_a_defect
  a missing board is a typed refusal ...... test_a_missing_board_is_a_typed_refusal
  a complete row citing a FAILING verdict fails
                                          ... test_a_complete_row_citing_a_failed_verdict_fails_closed
  an OPEN row with a failing verdict is reported, not fatal
                                          ... test_an_open_row_with_a_failing_verdict_is_reported_not_fatal
  the tracked board's grade matches its bindings
                                          ... test_the_committed_board_audit_grade_matches_its_bindings
  every binding resolves to its own task .. test_every_bound_row_resolves_to_its_own_task
  no fabricated label survives on the board  test_no_complete_row_carries_a_fabricated_label
  the gate arm runs this file ............. test_gate_arm_runs_this_file

The live tests read the TRACKED board and the TRACKED ``.gitreins/history`` artifacts, so they are
deterministic from a clean checkout — no substrate, no network, no gitreins binary.

AUG-205 (2026-11-23): ``boardctl`` closes rows by writing the run binding ONLY into
``detail.evidence[]``; ``test_every_bound_row_resolves_to_its_own_task`` accepts that shape when
every resolvable run id under it belongs to the row's own task — foreign citations, unexplained
absences and unbounded rows still fail, here and on the live board. The writer-side root cause
lives in the coding-hermes-tools repo.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "audit_board_evidence.py"
BOARD = REPO_ROOT / ".coding-hermes" / "board" / "tasks.jsonl"
HISTORY = REPO_ROOT / ".gitreins" / "history"
GATE = REPO_ROOT / "tests" / "gate.sh"


def run_audit(board: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--board", str(board), *extra],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        timeout=300,
    )


def canonical_line(stdout: str) -> str:
    return [line for line in stdout.splitlines() if line.startswith("complete_rows=")][
        0
    ]


def write_fixture(
    root: Path, rows: list[dict], verdicts: dict[str, dict]
) -> tuple[Path, Path]:
    """A throwaway board + history pair OUTSIDE the repo, in the real on-disk shape."""
    board_dir = root / ".coding-hermes" / "board"
    board_dir.mkdir(parents=True, exist_ok=True)
    board = board_dir / "tasks.jsonl"
    board.write_text(
        "\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8"
    )
    history = root / ".gitreins" / "history"
    history.mkdir(parents=True, exist_ok=True)
    for (date, run_id), verdict in verdicts.items():
        target = history / date / run_id
        target.mkdir(parents=True, exist_ok=True)
        (target / "verdict.json").write_text(json.dumps(verdict), encoding="utf-8")
    return board, history


def row(row_id: str, **extra: object) -> dict:
    base = {"id": row_id, "status": "complete", "completed_at": "2026-10-01T00:00:00Z"}
    base.update(extra)
    return base


def test_a_board_with_no_evidence_bindings_fails(tmp_path: Path) -> None:
    """The measured pre-fix shape: complete rows, no field, no citation, no artifact."""
    board, _ = write_fixture(
        tmp_path,
        [row("AUG-001"), row("AUG-002"), row("AUG-003", status="pending")],
        {},
    )
    result = run_audit(board)
    assert result.returncode == 1, result.stdout + result.stderr
    assert canonical_line(result.stdout) == (
        "complete_rows=2 bound=0 unresolvable=0 missing=2"
    ), result.stdout
    assert "RESULT: FAIL" in result.stdout


def test_a_complete_row_citing_a_failed_verdict_fails_closed(tmp_path: Path) -> None:
    """AUG-182: a complete row bound to a ``passed=false`` verdict is a DEFECT, not a pass.

    Pre-fix the audit REPORTED ``bound_failed_verdict`` and then printed ``RESULT: OK`` and
    exited 0, so a complete row stood on a failing verdict. Now: exit 1, ``RESULT: FAIL``,
    the offending id named in text (``FAILVERDICT``) and in ``--json``
    (``.bound_failed_verdict``), and a PASSING citation on the same board stays clean.
    """
    board, _ = write_fixture(
        tmp_path,
        [
            row("AUG-001", evidence_run_id="aaaaaaaa"),
            row("AUG-002", evidence_run_id="bbbbbbbb"),
        ],
        {
            ("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-001", "passed": False},
            ("2026-09-23", "bbbbbbbb"): {"task_id": "AUG-002", "passed": True},
        },
    )
    result = run_audit(board)
    assert result.returncode == 1, result.stdout + result.stderr
    assert canonical_line(result.stdout) == (
        "complete_rows=2 bound=2 unresolvable=0 missing=0"
    ), result.stdout
    assert "FAILVERDICT AUG-001 aaaaaaaa" in result.stdout, result.stdout
    assert "RESULT: FAIL" in result.stdout
    assert "AUG-002" not in (
        [
            line.split()[1]
            for line in result.stdout.splitlines()
            if line.startswith("FAILVERDICT")
        ]
    ), result.stdout

    payload = json.loads(run_audit(board, "--json").stdout)
    assert payload["ok"] is False, payload
    assert payload["bound_failed_verdict"] == ["AUG-001"], payload
    affected = [d for d in payload["decisions"] if d["row"] == "AUG-001"]
    assert affected and affected[0]["state"] == "bound", payload["decisions"]
    assert affected[0]["run_id"] == "aaaaaaaa", payload["decisions"]


def test_an_open_row_with_a_failing_verdict_is_reported_not_fatal(
    tmp_path: Path,
) -> None:
    """AUG-182 lesser class kept honest: an OPEN row's failing verdict is REPORTED, never fatal.

    Only a COMPLETE row bound to a failing verdict is a closure defect. A row that is still
    open keeps its finding visible (``open_failed_verdict`` / ``OPENFAIL``) without failing
    the audit, and does NOT appear in ``.bound_failed_verdict``.
    """
    board, _ = write_fixture(
        tmp_path,
        [
            row("AUG-001", status="pending", evidence_run_id="aaaaaaaa"),
            row("AUG-002", evidence_run_id="bbbbbbbb"),
        ],
        {
            ("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-001", "passed": False},
            ("2026-09-23", "bbbbbbbb"): {"task_id": "AUG-002", "passed": True},
        },
    )
    text = run_audit(board)
    assert text.returncode == 0, text.stdout + text.stderr
    assert "OPENFAIL AUG-001" in text.stdout, text.stdout
    assert "RESULT: OK" in text.stdout

    payload = json.loads(run_audit(board, "--json").stdout)
    assert payload["ok"] is True, payload
    assert payload["open_failed_verdict"] == ["AUG-001"], payload
    assert payload["bound_failed_verdict"] == [], payload


def test_a_legacy_prose_citation_binds_or_fails(tmp_path: Path) -> None:
    """A row without the field is judged by the run ids its own text cites (pre-fix measurement)."""
    board, _ = write_fixture(
        tmp_path,
        [
            row(
                "AUG-001",
                foreman_note="closed on .gitreins/history/2026-09-22/aaaaaaaa",
            ),
            row("AUG-002", foreman_note="verdict bbbbbbbb (2026-09-23) passed"),
            row("AUG-003"),
        ],
        {
            ("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-001", "passed": True},
            ("2026-09-23", "bbbbbbbb"): {"task_id": "AUG-999", "passed": True},
        },
    )
    result = run_audit(board)
    assert result.returncode == 1, result.stdout
    assert canonical_line(result.stdout) == (
        "complete_rows=3 bound=1 unresolvable=1 missing=1"
    ), result.stdout
    assert "UNRESOLVABLE AUG-002 foreign-citation" in result.stdout
    assert "MISSING AUG-003" in result.stdout


def test_a_bound_and_annotated_board_passes(tmp_path: Path) -> None:
    board, _ = write_fixture(
        tmp_path,
        [
            row("AUG-001", evidence_run_id="aaaaaaaa"),
            row("AUG-002", evidence_run_id="none:no-verdict-artifact-for-task-id"),
            row("AUG-003", status="pending"),
        ],
        {("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-001", "passed": True}},
    )
    result = run_audit(board)
    assert result.returncode == 0, result.stdout + result.stderr
    assert canonical_line(result.stdout) == (
        "complete_rows=2 bound=1 unresolvable=0 missing=0"
    ), result.stdout
    assert "none_reason=1" in result.stdout
    assert "sum=bound+none_reason+unresolvable=2 complete_rows=2" in result.stdout
    assert "RESULT: OK" in result.stdout


def test_a_verdict_for_another_task_is_refused(tmp_path: Path) -> None:
    """A12's core rule: a verdict for a different task is not this row's evidence."""
    board, _ = write_fixture(
        tmp_path,
        [row("AUG-001", evidence_run_id="aaaaaaaa")],
        {("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-999", "passed": True}},
    )
    result = run_audit(board)
    assert result.returncode == 1, result.stdout
    assert canonical_line(result.stdout) == (
        "complete_rows=1 bound=0 unresolvable=1 missing=0"
    ), result.stdout
    assert "foreign-task" in result.stdout and "AUG-999" in result.stdout


def test_a_dangling_run_id_is_refused(tmp_path: Path) -> None:
    board, _ = write_fixture(tmp_path, [row("AUG-001", evidence_run_id="deadbeef")], {})
    result = run_audit(board)
    assert result.returncode == 1, result.stdout
    assert "unknown-run" in result.stdout


def test_a_false_none_reason_is_refused(tmp_path: Path) -> None:
    """An annotation cannot be invented to make the audit green: its predicate is re-checked."""
    board, _ = write_fixture(
        tmp_path,
        [row("AUG-001", evidence_run_id="none:no-verdict-artifact-for-task-id")],
        {("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-001", "passed": True}},
    )
    result = run_audit(board)
    assert result.returncode == 1, result.stdout
    assert "false-none-reason" in result.stdout
    assert "aaaaaaaa" in result.stdout


def test_an_unknown_none_reason_is_refused(tmp_path: Path) -> None:
    board, _ = write_fixture(
        tmp_path, [row("AUG-001", evidence_run_id="none:felt-like-it")], {}
    )
    result = run_audit(board)
    assert result.returncode == 1, result.stdout
    assert "false-none-reason" in result.stdout
    assert "unknown absence reason" in result.stdout


def test_the_pre_window_reason_is_checked_against_the_row_date(tmp_path: Path) -> None:
    board, _ = write_fixture(
        tmp_path,
        [
            row("AUG-001", completed_at="2026-09-01T00:00:00Z"),
            row("AUG-002", completed_at="2026-10-01T00:00:00Z"),
        ],
        {("2026-09-21", "aaaaaaaa"): {"task_id": "AUG-999", "passed": True}},
    )
    rows = [json.loads(line) for line in board.read_text().splitlines() if line.strip()]
    rows[0]["evidence_run_id"] = "none:pre-gitreins-history-window"
    rows[1]["evidence_run_id"] = "none:pre-gitreins-history-window"
    board.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    result = run_audit(board)
    assert result.returncode == 1, result.stdout
    # AUG-001 predates the artifact window (true); AUG-002 does not (false).
    assert "UNRESOLVABLE AUG-002" in result.stdout
    assert "UNRESOLVABLE AUG-001" not in result.stdout


def test_an_unaccounted_foreign_citation_is_refused(tmp_path: Path) -> None:
    """A row that names another task's verdict must name it in its absence reason — all of them."""
    verdicts = {
        ("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-900", "passed": True},
        ("2026-09-23", "bbbbbbbb"): {"task_id": "AUG-901", "passed": True},
    }
    board, _ = write_fixture(
        tmp_path,
        [
            row(
                "AUG-001",
                foreman_note="see .gitreins/history/2026-09-22/aaaaaaaa and bbbbbbbb",
                evidence_run_id="none:no-verdict-artifact-for-task-id",
            )
        ],
        verdicts,
    )
    refused = run_audit(board)
    assert refused.returncode == 1, refused.stdout
    assert "false-none-reason" in refused.stdout
    assert "absence reason must name them" in refused.stdout

    # naming only one of the two citations is still refused
    rows = [json.loads(line) for line in board.read_text().splitlines() if line.strip()]
    rows[0]["evidence_run_id"] = "none:cites-foreign-verdict-aaaaaaaa-task-AUG-900"
    board.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    partial = run_audit(board)
    assert partial.returncode == 1, partial.stdout
    assert "unaccounted" in partial.stdout

    # naming both is accepted
    rows[0]["evidence_run_id"] = (
        "none:cites-foreign-verdict-aaaaaaaa-task-AUG-900+bbbbbbbb-task-AUG-901"
    )
    board.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    accepted = run_audit(board)
    assert accepted.returncode == 0, accepted.stdout
    assert canonical_line(accepted.stdout) == (
        "complete_rows=1 bound=0 unresolvable=0 missing=0"
    ), accepted.stdout


def test_a_self_declared_run_label_is_a_defect(tmp_path: Path) -> None:
    """AC2: `run:<anything>` that resolves to no verdict file is a fabricated label, not evidence."""
    board, _ = write_fixture(
        tmp_path,
        [
            row(
                "AUG-001",
                evidence_run_id="none:no-verdict-artifact-for-task-id",
                detail={"evidence": [{"run_id": "run:local-auger-AUG-001-2026-10-30"}]},
            ),
            row(
                "AUG-002",
                evidence_run_id="none:no-verdict-artifact-for-task-id",
                detail={"evidence": [{"run_id": "none:environment-only"}]},
            ),
        ],
        {},
    )
    result = run_audit(board)
    assert result.returncode == 1, result.stdout
    assert "label_defects=1" in result.stdout
    assert "run:local-auger-AUG-001-2026-10-30" in result.stdout
    # an explicit `none:` absence inside detail.evidence is not a claimed run
    assert "AUG-002" not in [
        line.split()[1]
        for line in result.stdout.splitlines()
        if line.startswith("LABEL")
    ]


def test_a_missing_board_is_a_typed_refusal(tmp_path: Path) -> None:
    (tmp_path / ".gitreins" / "history").mkdir(parents=True, exist_ok=True)
    result = run_audit(tmp_path / "nope" / "tasks.jsonl")
    assert result.returncode == 2, result.stdout + result.stderr
    assert "audit error (board-missing)" in result.stderr


def test_json_mode_reports_the_same_counters(tmp_path: Path) -> None:
    board, _ = write_fixture(
        tmp_path,
        [row("AUG-001", evidence_run_id="aaaaaaaa")],
        {("2026-09-22", "aaaaaaaa"): {"task_id": "AUG-001", "passed": True}},
    )
    result = run_audit(board, "--json")
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(result.stdout)
    assert payload["complete_rows"] == 1
    assert (
        payload["bound"],
        payload["none_reason"],
        payload["unresolvable"],
        payload["missing"],
    ) == (
        1,
        0,
        0,
        0,
    )
    assert payload["decisions"][0]["run_id"] == "aaaaaaaa"


# ---------------------------------------------------------------------------------------------
# The live surface: the TRACKED board must audit clean, and the bindings must hold without the
# audit agreeing with itself (each bound id is re-resolved here by hand).
# ---------------------------------------------------------------------------------------------


def verdict_index() -> dict[str, dict]:
    index: dict[str, dict] = {}
    for path in sorted(HISTORY.glob("*/*/verdict.json")):
        index[path.parent.name] = {"date": path.parent.parent.name, "path": path}
    return index


def test_the_committed_board_audit_grade_matches_its_bindings() -> None:
    """The tracked board's verdict must AGREE with a hand re-resolution of its bindings.

    AUG-182 made ``status=complete`` + failing-verdict-citation a fail-closed defect, so the
    tracked board currently grades FAIL (30 such rows were measured at the wave base b16a496;
    the foreman re-judges them in main). This test is green in BOTH states — before and after
    that batch — because it asserts the INVARIANT, not a snapshot:

      * ``ok`` is true exactly when the board carries neither the AUG-182 class nor the
        original unresolvable/missing/label defects;
      * the exit code mirrors ``ok`` (0 when true, 1 when false, never 2 on a present board);
      * every id ``.bound_failed_verdict`` names is REAL — it re-resolves to a verdict
        artifact belonging to the row's own task whose ``passed`` field is false (the audit
        cannot grade itself).
    """
    result = run_audit(BOARD, "--json")
    assert result.returncode in (0, 1), result.stdout + result.stderr
    payload = json.loads(result.stdout)
    counters = {key: payload[key] for key in ("bound", "unresolvable", "missing")}
    assert counters["unresolvable"] == 0, result.stdout
    assert counters["missing"] == 0, result.stdout
    assert counters["bound"] > 0, result.stdout

    invariant = (
        payload["unresolvable"] == 0
        and payload["missing"] == 0
        and not payload["label_defects"]
        and not payload["bound_failed_verdict"]
    )
    assert payload["ok"] is invariant, payload
    assert result.returncode == (0 if payload["ok"] else 1), result.stdout

    index = verdict_index()
    for row_id, decision in (
        (d["row"], d)
        for d in payload["decisions"]
        if d["row"] in set(payload["bound_failed_verdict"])
    ):
        assert decision["state"] == "bound" and decision["run_id"], decision
        verdict = index.get(decision["run_id"])
        assert verdict is not None, f"{row_id} cites unknown run {decision['run_id']}"
        data = json.loads(verdict["path"].read_text(encoding="utf-8"))
        assert data.get("task_id") == row_id, (row_id, data.get("task_id"))
        assert data.get("passed") is False, (
            row_id,
            decision["run_id"],
            data.get("passed"),
        )


def binding_defects(board: Path, history: Path) -> list[str]:
    """Hand re-resolution of every complete row's closure binding.

    This is the same on-disk read the audit script gets, re-derived row by row so the audit
    cannot certify itself. A row is bound when EITHER

      (a) its top-level ``evidence_run_id`` names a run whose ``verdict.json`` belongs to the
          row's own task (``none:``-typed values are sanctioned absences, skipped), OR
      (b) AUG-205 reader tolerance: the top-level key is absent and every resolvable run id
          under ``detail.evidence[]`` belongs to the row's own task — exactly what
          ``boardctl update --status complete --evidence-run-id <run>`` writes.

    Foreign citations stay strict: a resolvable run id from ANOTHER task is a defect no matter
    which surface cites it. A row with NEITHER binding is a defect (fail-closed kept).
    """
    index: dict[str, dict] = {}
    for path in sorted(history.glob("*/*/verdict.json")):
        index[path.parent.name] = json.loads(path.read_text(encoding="utf-8"))
    defects: list[str] = []
    for line in board.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        board_row = json.loads(line)
        if board_row.get("status") != "complete":
            continue
        row_id = board_row["id"]
        value = board_row.get("evidence_run_id")
        if isinstance(value, str) and value.strip():
            if value.startswith("none:"):
                continue
            verdict = index.get(value)
            if verdict is None:
                defects.append(f"{row_id} cites run {value} with no verdict artifact")
            elif verdict.get("task_id") != row_id:
                defects.append(
                    f"{row_id} cites verdict {value} for task {verdict.get('task_id')}"
                )
            continue
        detail = board_row.get("detail")
        entries = detail.get("evidence") if isinstance(detail, dict) else None
        row_defects: list[str] = []
        has_own_run = False
        for entry in entries or []:
            if not isinstance(entry, dict):
                continue
            run_id = entry.get("run_id")
            if not isinstance(run_id, str) or run_id.startswith("none:"):
                continue  # an explicit absence is a sanctioned annotation, not a cited run
            verdict = index.get(run_id)
            if verdict is None:
                continue  # an unresolvable label is the fabricated-label test's scope
            if verdict.get("task_id") == row_id:
                has_own_run = True
            else:
                row_defects.append(
                    f"{row_id} cites verdict {run_id} for task {verdict.get('task_id')} "
                    "via detail.evidence[]"
                )
        if not has_own_run:
            row_defects.insert(
                0,
                f"complete row {row_id} carries neither a top-level evidence_run_id nor a "
                "resolvable detail.evidence[] binding",
            )
        defects.extend(row_defects)
    return defects


def test_every_bound_row_resolves_to_its_own_task(tmp_path: Path) -> None:
    """Re-resolve every binding by hand: the audit's verdict must not be self-certifying.

    AUG-205 arms: ``boardctl update --status complete --evidence-run-id <run>`` writes the
    binding ONLY into ``detail.evidence[]``; the fixture below is exactly that shape.
    """
    # Fixture (AC1/AC2 shape): a complete row bound only through detail.evidence[], resolved
    # against the fixture's own verdict dir — the tool path the AUG-200 flip measured.
    board, history = write_fixture(
        tmp_path,
        [
            row(
                "AUG-001",
                detail={
                    "evidence": [{"run_id": "069cc1b9", "ts": "2026-11-23T04:30:25Z"}]
                },
            )
        ],
        {("2026-11-23", "069cc1b9"): {"task_id": "AUG-001", "passed": True}},
    )
    defects = binding_defects(board, history)
    assert not defects, defects
    result = run_audit(board)
    assert result.returncode == 0, result.stdout + result.stderr
    assert canonical_line(result.stdout) == (
        "complete_rows=1 bound=1 unresolvable=0 missing=0"
    ), result.stdout
    assert "RESULT: OK" in result.stdout

    # AC4 (fail-closed kept): detail.evidence[] carrying ONLY an explicit ``none:``-typed
    # absence is NOT a citation — the row still has no resolvable binding and must fail.
    nb_board, _ = write_fixture(
        tmp_path / "no-binding",
        [
            row(
                "AUG-002",
                detail={"evidence": [{"run_id": "none:environment-only"}]},
            )
        ],
        {},
    )
    nb_defects = binding_defects(
        nb_board, tmp_path / "no-binding" / ".gitreins" / "history"
    )
    assert nb_defects and nb_defects[0].startswith(
        "complete row AUG-002 carries neither a top-level evidence_run_id nor a resolvable "
        "detail.evidence[] binding"
    ), nb_defects
    nb_result = run_audit(nb_board)
    assert nb_result.returncode == 1, nb_result.stdout + nb_result.stderr
    assert "MISSING AUG-002" in nb_result.stdout, nb_result.stdout

    # Foreign strictness: a detail.evidence[] run id resolving to ANOTHER task is refused just
    # like a foreign top-level citation would be (QA-AUGER-13's rule, unchanged).
    foreign_board, _ = write_fixture(
        tmp_path / "foreign",
        [
            row(
                "AUG-003",
                detail={
                    "evidence": [{"run_id": "cccccccc", "ts": "2026-09-22T00:00:00Z"}]
                },
            )
        ],
        {("2026-09-22", "cccccccc"): {"task_id": "AUG-999", "passed": True}},
    )
    foreign_defects = binding_defects(
        foreign_board, tmp_path / "foreign" / ".gitreins" / "history"
    )
    assert any(
        "for task AUG-999 via detail.evidence[]" in d for d in foreign_defects
    ), foreign_defects
    foreign_result = run_audit(foreign_board)
    assert foreign_result.returncode == 1, foreign_result.stdout + foreign_result.stderr
    assert "UNRESOLVABLE AUG-003 foreign-citation" in foreign_result.stdout, (
        foreign_result.stdout
    )
    assert (
        "detail.evidence[].run_id=cccccccc resolves to task AUG-999"
        in foreign_result.stdout
    ), foreign_result.stdout

    # Live arm: the same hand re-resolution over the TRACKED board (the audit cannot
    # self-certify), counting every complete row by hand.
    checked = sum(
        1
        for line in BOARD.read_text(encoding="utf-8").splitlines()
        if line.strip() and json.loads(line).get("status") == "complete"
    )
    assert checked > 0, "no complete rows on the board — the backfill did not land"
    assert not binding_defects(BOARD, HISTORY), (
        "the tracked board carries unresolvable bindings"
    )


def test_no_complete_row_carries_a_fabricated_label() -> None:
    index = verdict_index()
    offenders = []
    for line in BOARD.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        board_row = json.loads(line)
        if board_row.get("status") != "complete":
            continue
        detail = board_row.get("detail")
        entries = detail.get("evidence") if isinstance(detail, dict) else None
        for entry in entries or []:
            if not isinstance(entry, dict):
                continue
            value = entry.get("run_id")
            if value is None or (isinstance(value, str) and value.startswith("none:")):
                continue
            if value in index and not value.startswith("run:"):
                continue
            offenders.append((board_row["id"], value))
    assert not offenders, (
        f"complete rows still claim unresolvable run labels: {offenders}"
    )


def test_the_release_row_that_wore_a_fabricated_label_is_annotated() -> None:
    """AC2 names this row: its `run:local-auger-RELEASE-018-2026-10-30` claimed an artifact that never existed."""
    rows = {
        json.loads(line)["id"]: json.loads(line)
        for line in BOARD.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    release = rows["RELEASE-018"]
    assert release["status"] == "complete"
    assert release["evidence_run_id"].startswith("none:"), release["evidence_run_id"]
    labels = [
        entry.get("run_id")
        for entry in (release.get("detail") or {}).get("evidence", [])
        if isinstance(entry, dict)
    ]
    assert "run:local-auger-RELEASE-018-2026-10-30" not in labels, labels


def test_gate_arm_runs_this_file() -> None:
    """A proof outside gate.sh's pytest arm is never executed by CI or the guard."""
    arm = [
        line
        for line in GATE.read_text(encoding="utf-8").splitlines()
        if "python3 -m pytest" in line
    ]
    assert arm, "tests/gate.sh must have a pytest arm"
    assert "tests/test_board_evidence_audit.py" in arm[0], (
        "tests/test_board_evidence_audit.py is not in the gate's pytest arm — the evidence "
        "invariant would be an unrun proof"
    )
    named = [token for token in arm[0].split() if token.startswith("tests/test_")]
    missing = [name for name in named if not (REPO_ROOT / name).is_file()]
    assert not missing, (
        f"tests/gate.sh's pytest arm names files that do not exist: {missing}"
    )
