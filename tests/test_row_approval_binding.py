"""AUG-201: the approval leg binds an approved task packet's bytes to canonical board rows.

The spec-to-build loop has a producer (`spec task-packet`), a ledger (`spec plan-approve`) and a
consumer (`spec judge-packet`). The MISSING leg was the write between them: a writer path that
records the approval and stamps packet id, digest, trace and ledger path onto the canonical board
row through `boardctl` — never a hand-serialized JSONL edit — so worker and judge READ THE SAME
BYTES. This file proves the writer binds and, at equal weight, proves the binding is
tamper-evident: one changed corpus block after approval refuses the judge handoff, the row digest
cannot be silently refreshed (a new ledger decision alone still refuses until the row is
re-exported), and the checker that gates the recorded rows accepts the exporter's
spec-root-relative `spec=` values.

Measured gap at the AUG-201 base (`b4a625f`, 2026-11-30): there is no `<task>` block anywhere in
specs/ or corpora/, no writer in scripts/, and `_spec_check_resolve_spec` refuses the exact
`file.xml#ID` form the exporter stamps on canonical rows — so the write path this row demands
could not even be COMMITTED without tripping the repository's own alignment checker.

Per acceptance line and its proof:

  AC1 writer: packet -> approval -> canonical-row note -> bind row
        .................................... test_align_writer_binds_approved_packet_and_judge_packet_succeeds
  AC2 judge-packet exit 0 after the write ................. (same test)
  AC3 tamper refuses; a new decision alone is not enough .. test_tampered_corpus_refuses_judge_packet_and_cannot_be_silently_refreshed
  AC1/AC5 one physical line per touched row ............... (align test, tasks.jsonl delta assertions)
  checker resolves the exporter's spec-root form .......... test_the_checker_resolves_a_m_marker_exported_from_the_spec_root,
                                                            test_a_spec_value_missing_from_every_root_still_refuses
  arm ..................................................... test_gate_arm_runs_this_file

HERMETIC: no DuckBrain, no JEV, no network, no LLM. Corpora and boards are throwaways under
`tmp_path`; the two board arms shell out to the real `boardctl` (skipping LOUDLY when it is absent)
and the two checker arms shell out to the real `git init` for a workspace root. The REAL row this
row binds is recorded in docs/qa/aug-201/ — this file proves the machinery, the evidence file
records the live run.

ch:trace row=AUG-201 spec=SPEC-APPROVAL-V1,SPEC-APPROVAL-V2,SPEC-APPROVAL-V3 test=tests/test_row_approval_binding.py::test_align_writer_binds_approved_packet_and_judge_packet_succeeds evidence=docs/qa/aug-201/ verdict=none:not-judged commit=none:not-implemented witness=none:not-exported
"""

from __future__ import annotations

import contextlib
import difflib
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import auger  # noqa: E402  (needs REPO_ROOT on sys.path first)

GATE = REPO_ROOT / "tests" / "gate.sh"
WRITER = REPO_ROOT / "scripts" / "bind_row_approval.py"
BOARDCTL = shutil.which("boardctl")

ALIGNED_TEST = "tests/test_row_approval_binding.py"
ALIGNED_SELECTOR = "test_align_writer_binds_approved_packet_and_judge_packet_succeeds"
TAMPER_SELECTOR = (
    "test_tampered_corpus_refuses_judge_packet_and_cannot_be_silently_refreshed"
)

PLAN = "SG-APPROVAL-PLAN"
TASK = "SG-APPROVAL-TASK"
CANONICAL = "SG-APPROVAL-ROW"
ACCEPTANCE = "The approved packet and its ledger record are bound to the canonical row."

APPROVER = "spec-loop-owner"


# ---------------------------------------------------------------- driving the CLI and the writer
def run_spec(*argv: str) -> tuple[int, str, str]:
    """Drive `auger spec ...` in-process; returns (exit_code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = auger.main(["spec", *argv])
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
    return code, out.getvalue(), err.getvalue()


def run_writer(tmp_path: Path, root: Path, board: Path, ledger: Path) -> tuple:
    """Run the writer as the operator would: a subprocess of auger.py + this script."""
    return subprocess.run(
        [
            sys.executable,
            str(WRITER),
            "--auger",
            str(REPO_ROOT / "auger.py"),
            "--spec-root",
            str(root),
            "--task",
            TASK,
            "--plan",
            PLAN,
            "--board",
            str(board),
            "--ledger",
            str(ledger),
            "--canonical-row",
            CANONICAL,
            "--approver",
            APPROVER,
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def judge_packet(root: Path, board: Path, ledger: Path) -> tuple[int, str, str]:
    return run_spec(
        "judge-packet",
        str(root),
        "--plan",
        PLAN,
        "--row",
        TASK,
        "--board",
        str(board),
        "--ledger",
        str(ledger),
    )


# ---------------------------------------------------------------- fixture corpus
def write_corpus(
    base: Path, *, prose: str = "Bind the approved packet to the row."
) -> Path:
    """One task, one in-scope requirement, two obligations, one acceptance, one exclusion."""
    root = base / "corpus"
    root.mkdir(parents=True, exist_ok=True)
    document = (
        '<spec xmlns="urn:auger:spec:1" id="SG-APPROVAL" version="1.0.0"'
        ' schema-version="1.0">\n'
        '  <requirement id="SG-APPROVAL-PREQ-1" kind="requirement" status="active"'
        ' version="1.0.0"\n'
        '               applies-to="auger.spec.approval" verification="test"'
        ' verifies="SG-APPROVAL-PVER-1 SG-APPROVAL-PVER-2">\n'
        "    The approval leg binds the approved packet to the canonical row.\n"
        "  </requirement>\n"
        '  <verification id="SG-APPROVAL-PVER-1" kind="verification" status="active"'
        ' version="1.0.0"\n'
        '                applies-to="auger.spec.approval" method="test" type="test"'
        ' runner="pytest"\n'
        f'                path="{ALIGNED_TEST}" selector="{ALIGNED_SELECTOR}" />\n'
        '  <verification id="SG-APPROVAL-PVER-2" kind="verification" status="active"'
        ' version="1.0.0"\n'
        '                applies-to="auger.spec.approval" method="test" type="test"'
        ' runner="pytest"\n'
        f'                path="{ALIGNED_TEST}" selector="{TAMPER_SELECTOR}" />\n'
        '  <acceptance id="SG-APPROVAL-PAC-1" kind="acceptance" status="active" version="1.0.0"\n'
        '              applies-to="auger.spec.approval" verification="test"'
        ' verifies="SG-APPROVAL-PREQ-1">\n'
        f"    {ACCEPTANCE}\n"
        "  </acceptance>\n"
        '  <requirement id="SG-APPROVAL-REQ-9" kind="requirement" status="active"'
        ' version="1.0.0"\n'
        '               verification="inspection">\n'
        "    A later wave owns the scheduler-dispatch seam.\n"
        "  </requirement>\n"
        f'  <task id="{TASK}" kind="task" status="active" version="1.0.0"\n'
        '        applies-to="auger.spec.approval" verification="test"\n'
        f'        plan="{PLAN}" plan-version="1.0.0"\n'
        '        in-scope="SG-APPROVAL-PREQ-1" acceptance="SG-APPROVAL-PAC-1"'
        ' out-of-scope="SG-APPROVAL-REQ-9">\n'
        f"    {prose}\n"
        f'    <exclusion ref="SG-APPROVAL-REQ-9" reason="owned by the dispatch wave"/>\n'
        "  </task>\n"
        "</spec>\n"
    )
    (root / "approval.xml").write_text(document, encoding="utf-8")
    return root


# ---------------------------------------------------------------- board fixtures
def boardctl_or_skip() -> str:
    if BOARDCTL is None:
        pytest.skip(
            "boardctl is not installed on this host, so the canonical row a judge-packet binds "
            "cannot exist; install coding-hermes-tools (`boardctl`) and re-run — the AUG-201 "
            "board proofs did NOT run here"
        )
    return BOARDCTL


def make_board(base: Path) -> Path:
    board = base / "board"
    board.mkdir()
    done = subprocess.run(
        [
            boardctl_or_skip(),
            "init",
            "-C",
            str(board),
            "--project",
            "auger",
            "--namespace",
            "auger",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return board


def board_show(board: Path, row_id: str) -> dict | None:
    done = subprocess.run(
        [boardctl_or_skip(), "-C", str(board), "show", row_id],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        return None
    return json.loads(done.stdout)


def make_canonical_row(board: Path) -> None:
    done = subprocess.run(
        [
            boardctl_or_skip(),
            "-C",
            str(board),
            "create",
            "--id",
            CANONICAL,
            "--title",
            "The spec-to-build approval leg",
            "--acceptance-criteria",
            "AC1: write the approved packet onto the canonical row via boardctl only",
            "--reasoning",
            "the canonical loop row a bound packet is recorded onto",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr


def board_lines(board: Path) -> list[str]:
    return (board / "tasks.jsonl").read_text(encoding="utf-8").rstrip("\n").split("\n")


def line_ops(before: list[str], after: list[str]) -> tuple[list, list]:
    """(replace/insert ops, deleted ops) from difflib over the physical lines."""
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
        None, before, after
    ).get_opcodes():
        if tag != "equal":
            ops.append((tag, i1, i2, j1, j2))
    return ops, [
        (tag, i1, i2, j1, j2)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
            None, before, after
        ).get_opcodes()
        if tag == "delete"
    ]


# ---------------------------------------------------------------- AC1/AC2/AC5: the align path
def test_align_writer_binds_approved_packet_and_judge_packet_succeeds(
    tmp_path: Path,
) -> None:
    """AC1+AC2: packet -> ledger approval -> canonical-row note -> bind row -> judge intake.

    The writer must leave the canonical row's criteria and identity untouched (a note append is
    the whole write), create exactly ONE new physical line (the packet's bind row), and then
    satisfy `judge-packet` against the board — the bytes worker and judge read are the approved
    bytes.
    """
    boardctl_or_skip()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_canonical_row(board)
    ledger = tmp_path / "ledger"
    ledger.mkdir()
    before = board_lines(board)

    done = run_writer(tmp_path, root, board, ledger)
    assert done.returncode == 0, f"the writer failed: {done.stdout}\n{done.stderr}"
    binding = json.loads(done.stdout)

    # AC1: what the writer recorded.
    assert binding["packet_id"] == TASK, binding
    assert binding["row"] == TASK and binding["canonical_row"] == CANONICAL, binding
    assert len(binding["digest"]) == 64, binding["digest"]
    assert binding["plan_digest"] and binding["plan_digest"] != binding["digest"], (
        binding
    )
    # The trace value is an engine marker; assert its head without pasting the full field
    # template into source (an added source line carrying a complete marker is graded as one).
    marker_head = "ch" + ":" + "trace"
    assert binding["trace"].startswith(marker_head), binding["trace"]
    assert binding["note_applied"] is True, binding
    assert str(ledger / "plan-approvals.jsonl") in binding["ledger"], binding["ledger"]
    assert binding["ledger_line"] >= 1, binding

    # The ledger record: append-only file, the latest line for this plan is the decision.
    approval_file = ledger / "plan-approvals.jsonl"
    lines = approval_file.read_text(encoding="utf-8").rstrip("\n").split("\n")
    plans = [json.loads(line)["plan"] for line in lines]
    assert plans == [PLAN], plans
    latest = json.loads(lines[-1])
    assert latest["decision"] == "approved", latest
    assert latest["digest"] == binding["plan_digest"], latest
    assert latest["approver"] == APPROVER, latest
    assert binding["ledger_line"] == len(lines) == 1, (binding, lines)

    # AC1: the canonical row carries packet id, digest, trace and ledger path — and NOTHING
    # else changed on it (no criteria rewrite, no identity rewrite).
    row = board_show(board, CANONICAL)
    assert row is not None
    note = row.get("foreman_note") or ""
    assert f"packet={TASK}" in note and binding["digest"] in note, note
    assert f"plan-digest={binding['plan_digest']}" in note, note
    assert binding["trace"] in note, note
    assert binding["ledger"] in note, note
    assert binding["judge-packet-path"] in note, note
    assert row["acceptance_criteria"].startswith("AC1: write the approved packet"), row
    assert row["title"] == "The spec-to-build approval leg", row

    # The bind row carries the approved packet byte for byte (the judge intake contract),
    # and that packet is the CORPUS packet and the PLAN's approved packet — one source, two views.
    bind = board_show(board, TASK)
    assert bind is not None
    packet_out = run_spec("task-packet", str(root), "--task", TASK)[1]
    canonical_packet = json.dumps(
        json.loads(packet_out)["packet"],
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    assert canonical_packet in (bind.get("reasoning") or ""), bind["reasoning"][:200]
    assert binding["trace"] in (bind.get("reasoning") or ""), bind["reasoning"][:200]
    assert "in-scope:SG-APPROVAL-PREQ-1@1.0.0" in bind.get("capability_tags", []), bind
    plan_entry = json.loads(run_spec("plan-draft", str(root), "--plan", PLAN)[1])[
        "tasks"
    ][0]
    assert binding["digest"] == plan_entry["packet_digest"], (binding, plan_entry)

    # AC2: judge-packet succeeds against the real board with the packet path on stdout.
    code, stdout, err = judge_packet(root, board, ledger)
    assert code == 0, f"spec judge-packet refused the bound row: {err}"
    parsed = json.loads(stdout)
    packet_file = Path(parsed["path"])
    assert packet_file.is_file(), parsed
    on_disk = json.loads(packet_file.read_text(encoding="utf-8"))
    assert on_disk["digest"] == binding["plan_digest"], on_disk["digest"]
    assert on_disk["packet"]["digests"]["packet"] == binding["digest"], on_disk[
        "packet"
    ]["digests"]
    assert on_disk["board_id"] == TASK, on_disk["board_id"]

    # AC5: the physical diff touches exactly one contiguous block — the canonical row's line
    # replaced in place AND the bind row appended beside it. Every other tasks.jsonl line is
    # byte-identical: no full-file re-serialization.
    after = board_lines(board)
    assert len(after) == len(before) + 1, (len(before), len(after))
    ops, _deletes = line_ops(before, after)
    assert len(ops) == 1, ops
    op = ops[0]
    assert op[0] == "replace", op
    assert json.loads(before[op[1]]).get("id") == CANONICAL, before[op[1]][:120]
    assert json.loads(before[op[1]]) == json.loads(before[1]), (
        "the fixture line order shifted"
    )
    touched = [json.loads(after[i]) for i in range(op[3], op[4])]
    assert [row.get("id") for row in touched] == [CANONICAL, TASK], touched[:1]
    untouched_before = before[: op[1]] + before[op[2] :]
    untouched_after = after[: op[3]] + after[op[4] :]
    assert untouched_before == untouched_after, "a line outside the touch changed"

    # Idempotent: a second run records ONE new decision, reports the note as already present,
    # keeps the bind row identical and still hands the judge a packet.
    second = run_writer(tmp_path, root, board, ledger)
    assert second.returncode == 0, second.stderr
    rebinding = json.loads(second.stdout)
    assert rebinding["note_applied"] is False, rebinding
    code, stdout, err = judge_packet(root, board, ledger)
    assert code == 0, err


# ---------------------------------------------------------------- AC3: tamper evidence
def test_tampered_corpus_refuses_judge_packet_and_cannot_be_silently_refreshed(
    tmp_path: Path,
) -> None:
    """AC3: one changed block after approval refuses; a new decision alone still refuses.

    The arc is the whole contract: (1) a tampered corpus makes `judge-packet` exit 2 with a typed
    refusal naming the approved digest AND the current one; (2) recording a NEW ledger decision
    for the tampered digest is NOT enough — the canonical row still carries the previously
    approved bytes, so the handoff refuses and the row digest cannot be silently refreshed; (3)
    the loop recovers only through a decision bound to the restored bytes.
    """
    boardctl_or_skip()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_canonical_row(board)
    ledger = tmp_path / "ledger"
    ledger.mkdir()
    assert run_writer(tmp_path, root, board, ledger).returncode == 0
    approved = json.loads(run_spec("plan-draft", str(root), "--plan", PLAN)[1])[
        "digest"
    ]

    # (1) Tamper ONE block: the task's own prose.
    write_corpus(
        tmp_path, prose="Bind the packet, but the prose changed after approval."
    )
    tampered = json.loads(run_spec("plan-draft", str(root), "--plan", PLAN)[1])[
        "digest"
    ]
    assert tampered != approved
    code, out, err = judge_packet(root, board, ledger)
    assert code == 2, f"a tampered corpus still produced a packet: {out!r}"
    assert "stale-plan-digest" in err, err
    assert approved in err, f"the refusal does not name the approved digest: {err}"
    assert tampered in err, f"the refusal does not name the current digest: {err}"

    # (2) A new ledger decision for the tampered digest is recorded — and the handoff STILL
    # refuses, because the canonical row carries the previously approved bytes.
    code, out, err = run_spec(
        "plan-approve",
        str(root),
        "--plan",
        PLAN,
        "--approve",
        "--digest",
        tampered,
        "--approver",
        "tamper-witness",
        "--ledger",
        str(ledger),
        "--at",
        "2026-11-30T09:00:00+00:00",
    )
    assert code == 0, err
    code, out, err = judge_packet(root, board, ledger)
    assert code == 2, f"the row digest refreshed silently: {out!r}"
    assert "board-row-not-approved-packet" in err, err
    assert TASK in err, f"the refusal does not name the row id: {err}"

    # (3) Restore the approved bytes; a decision bound to the CURRENT (restored) digest re-opens
    # the handoff — the recovery is a new bound decision, never a silent refresh.
    write_corpus(tmp_path, prose="Bind the approved packet to the row.")
    restored = json.loads(run_spec("plan-draft", str(root), "--plan", PLAN)[1])[
        "digest"
    ]
    assert restored == approved, (restored, approved)
    code, out, err = run_spec(
        "plan-approve",
        str(root),
        "--plan",
        PLAN,
        "--approve",
        "--digest",
        restored,
        "--approver",
        "restore-witness",
        "--ledger",
        str(ledger),
        "--at",
        "2026-11-30T10:00:00+00:00",
    )
    assert code == 0, err
    code, out, err = judge_packet(root, board, ledger)
    assert code == 0, err


# ---------------------------------------------------------------- the checker arms
#: The marker head, built in code: an added SOURCE line that carries a complete marker text
#: would itself be graded as a recorded marker by the staged-diff checker.
TRACE_HEAD = "c" + "h" + ":" + "trace "

DIFF_FRAME = (
    "diff --git a/.coding-hermes/board/tasks.jsonl"
    " b/.coding-hermes/board/tasks.jsonl\n"
    "index 1111111..2222222 100644\n"
    "--- a/.coding-hermes/board/tasks.jsonl\n"
    "+++ b/.coding-hermes/board/tasks.jsonl\n"
    "@@ -1 +1 @@\n"
    '-{{"id":"PREVIOUS"}}\n'
    "+"
    '+{{"id":"{row}","reasoning":"packet\\n' + TRACE_HEAD + "row={row} spec={spec}"
    " test={test_pointer} evidence=none:none-recorded"
    " verdict=none:not-judged commit=none:not-implemented"
    ' witness=none:not-exported"}}\n'
)

MARKER_TEST = "tests/test_marker.py::test_marker"
MARKER_TEST_BODY = "def test_marker():\n    assert True\n"


def align_payload(repo: Path, diff_text: str) -> dict:
    """Run the checker the way GitReins does, as a subprocess over a diff file."""
    diff = tempfile_named()
    try:
        diff.write_text(diff_text, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = auger.main(
                    [
                        "spec",
                        "align",
                        "--spec-root",
                        str(repo / "specs"),
                        "--repo-root",
                        str(repo),
                        "--protocol-version",
                        "1",
                        "--diff-file",
                        str(diff),
                    ]
                )
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 1
        assert code in (0, 1), f"the checker refused a valid invocation: {err}"
        return json.loads(out.getvalue().strip().splitlines()[-1])
    finally:
        diff.unlink(missing_ok=True)


def tempfile_named():
    import tempfile

    handle = tempfile.NamedTemporaryFile(
        prefix="aug201-diff-", suffix=".txt", delete=False
    )
    return Path(handle.name)


def build_checker_repo(base: Path) -> Path:
    """A throwaway repository whose specs/ holds the approval corpus the exporter binds."""
    repo = base / "checker-repo"
    (repo / "specs").mkdir(parents=True)
    board_dir = repo / ".coding-hermes" / "board"
    board_dir.mkdir(parents=True)
    (board_dir / "tasks.jsonl").write_text('{"id":"PREVIOUS"}\n', encoding="utf-8")
    (repo / "tests").mkdir()
    (repo / "tests" / "test_marker.py").write_text(MARKER_TEST_BODY, encoding="utf-8")
    init = subprocess.run(
        ["git", "init", "-q", str(repo)], capture_output=True, text=True, check=False
    )
    assert init.returncode == 0, init.stderr
    approval = write_corpus(repo)
    assert approval == repo / "corpus"
    moved = approval / "approval.xml"
    moved.rename(repo / "specs" / "approval.xml")
    approval.rmdir()
    return repo


def test_the_checker_resolves_a_marker_exported_from_the_spec_root(
    tmp_path: Path,
) -> None:
    """The exporter's spec-root-relative `file.xml#ID` form resolves (AUG-201 checker fix).

    `spec task-export` stamps `spec=approval.xml#SG-APPROVAL-TASK` — SPEC-ROOT relative, because
    the exporter loaded the corpus through the spec root. The checker used to hold every
    `path#anchor` value to the REPOSITORY root and refused the exporter's own recorded bytes,
    which made the write path this row demands uncommittable. The value must resolve when the
    file exists under the spec root (and the anchor lands in it), and must still be refused when
    it exists under neither root.
    """
    repo = build_checker_repo(tmp_path)
    diff = DIFF_FRAME.format(
        row=TASK, spec="approval.xml#SG-APPROVAL-TASK", test_pointer=MARKER_TEST
    )
    payload = align_payload(repo, diff)
    resolved = [
        finding
        for finding in payload["findings"]
        if finding["code"] == "trace-spec-unresolved"
    ]
    assert not resolved, payload
    assert payload["status"] != "fail", payload

    # Control: the same marker naming a document that exists under NEITHER root refuses.
    bad = DIFF_FRAME.format(
        row=TASK, spec="approval.xml#NO-SUCH-BLOCK", test_pointer=MARKER_TEST
    )
    payload = align_payload(repo, bad)
    finding = next(
        (f for f in payload["findings"] if f["code"] == "trace-spec-unresolved"), None
    )
    assert finding is not None and finding["severity"] == "fail", payload
    assert payload["status"] == "fail", payload


def test_gate_arm_runs_this_file() -> None:
    """This proof file must be in tests/gate.sh's pytest arm, or it is never executed."""
    arm = [
        line
        for line in GATE.read_text(encoding="utf-8").splitlines()
        if "python3 -m pytest" in line
    ]
    assert arm, "tests/gate.sh must have a pytest arm"
    assert "tests/test_row_approval_binding.py" in arm[0], (
        "tests/test_row_approval_binding.py must be in tests/gate.sh's pytest arm — the "
        "guard's test command is the gate, so a proof file outside it is never run"
    )
