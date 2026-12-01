"""AUG-202: the judge leg — ONE scripted closeout flow for spec-bearing rows.

AUG-124 built the packet consumer (`gitreins engine/auger_packet.py` — a packet that fails
validation is a fail-closed Tier-1 result) and AUG-201 built the writer that binds an approved
packet to canonical board rows. What was STILL UNPROVEN is the operational link: no closeout
ever ran the GitReins judge against an auger-EMITTED packet, and nothing checked that the bytes
the worker built from and the bytes the judge grades are the SAME digest. This file proves the
link, hermetically: a throwaway corpus + board + the REAL AUG-201 writer + a throwaway git repo
whose obligation is one real pytest test, and the REAL GitReins engine (skipped LOUDLY when the
checkout is absent) with the LLM seam patched — the LLM is a transport, and tier 1 is where the
packet's obligations live by design and where a corrupt packet must die.

Per acceptance line and its proof:

  AC1 scripted flow, emit -> parity -> judge -> record ...... test_the_flow_binds_the_approved_row_and_refuses_a_foreign_packet
  AC1 record path (the note reads back) ...................... test_the_flow_records_the_judge_run_on_the_row
  AC2 parity: row bytes == packet metadata == ledger decision  test_the_flow_binds_the_approved_row_and_refuses_a_foreign_packet,
                                                                test_parity_refuses_when_the_packet_names_a_foreign_digest
  AC3 the judge reads the packet (misaligned FAIL names the
      obligation; aligned control passes) ..................... test_a_misaligned_diff_fails_at_the_packet_stage_naming_the_obligation,
                                                                test_an_aligned_control_diff_passes_the_packet_stage
  AC4 fail closed: corrupt packet -> Tier-1-only, no tier 2;
      non-spec row never reaches the judge .................... test_a_corrupt_packet_degrades_to_tier1_only_without_tier2,
                                                                test_a_non_spec_row_refuses_the_judge_leg_with_a_typed_refusal
  AC5 a real row closes through the flow ..................... the live run (evidence/AUG-202/); the foreman performs the closeout

HERMETIC: no DuckBrain, no JEV, no network. The GitReins engine is imported READ-ONLY from the
installed checkout (`--gitreins-root`, default /home/kara/gitreins); the tier-2 evaluator is
patched so no verdict here rides a live model — the REAL tier-2 runs are recorded under
evidence/AUG-202/ with their run dirs and verdict passed values.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

FLOW = REPO_ROOT / "scripts" / "judge_packet_closeout.py"
WRITER = REPO_ROOT / "scripts" / "bind_row_approval.py"
AUGER = REPO_ROOT / "auger.py"
BOARDCTL = shutil.which("boardctl")

GITREINS_ROOT = Path("/home/kara/gitreins")

PLAN = "SG-JUDGE-PLAN"
TASK = "SG-JUDGE-TASK"
CANONICAL = "SG-JUDGE-ROW"
EXCLUDED = "SG-JUDGE-DECOY-1"
SCOPE = "SG-JUDGE-SCOPE-1"
OBLIGATION = "SG-JUDGE-VER-1"
ACCEPTANCE = "The loop fixture keeps the marker string a plain str and its obligation test green."

FIXTURE_SOURCE = "loop_fixture.py"
FIXTURE_TEST = "tests/test_loop_fixture.py"
FIXTURE_SELECTOR = "test_loop_obligation"
ALIGNED = '"loop fixture marker is a plain str"\nMARKER = "aligned"\n'
MISALIGNED = '"loop fixture marker is a plain str"\nMARKER = 42\n'


# ---------------------------------------------------------------- module + real engine
def flow_module():
    spec = importlib.util.spec_from_file_location("aug202_flow", FLOW)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def gitreins() -> Path:
    """The real GitReins checkout this leg judges through; skipped LOUDLY when absent."""
    if not (GITREINS_ROOT / "engine" / "judge.py").is_file():
        pytest.skip(
            f"{GITREINS_ROOT} is not a GitReins checkout, so the judge leg cannot run the real "
            "consumer; install gitreins and re-run — the AUG-202 judge proofs did NOT run here"
        )
    return GITREINS_ROOT


def stub_engine(monkeypatch, log: list[str]) -> None:
    """Patch the REAL engine's LLM seam. Construction is logged; tier 2 must never run."""
    sys.path.insert(0, str(gitreins()))
    from engine import judge as engine_judge
    from engine import llm as engine_llm

    class NoTier2:
        def __init__(self, *args, **kwargs) -> None:
            log.append("constructed")

        @staticmethod
        def evaluate(*_args, **_kwargs):
            raise AssertionError(
                "tier 2 must not run inside the packet-stage proofs (AC4 is fail-closed)"
            )

    monkeypatch.setattr(engine_llm, "LLMClient", lambda: object())
    monkeypatch.setattr(engine_judge, "AgenticEvaluator", NoTier2)


# ---------------------------------------------------------------- fixtures
def write_corpus(base: Path) -> Path:
    """One task, one scope requirement, one obligation, one exclusion — the loop shape."""
    root = base / "corpus"
    root.mkdir(parents=True, exist_ok=True)
    document = (
        '<spec xmlns="urn:auger:spec:1" id="SG-JUDGE" version="1.0.0" schema-version="1.0">\n'
        f'  <requirement id="{SCOPE}" kind="requirement" status="active" version="1.0.0"\n'
        '               applies-to="auger.spec.loop" verification="test" verifies="'
        + OBLIGATION
        + '">\n'
        "    The loop fixture keeps the marker string a plain str and nothing else.\n"
        "  </requirement>\n"
        f'  <verification id="{OBLIGATION}" kind="verification" status="active" version="1.0.0"\n'
        '                applies-to="auger.spec.loop" method="test" type="test" runner="pytest"\n'
        f'                path="{FIXTURE_TEST}" selector="{FIXTURE_SELECTOR}" />\n'
        '  <acceptance id="SG-JUDGE-AC-1" kind="acceptance" status="active" version="1.0.0"\n'
        '              applies-to="auger.spec.loop" verification="test" verifies="'
        + SCOPE
        + '">\n'
        f"    {ACCEPTANCE}\n"
        "  </acceptance>\n"
        f'  <requirement id="{EXCLUDED}" kind="requirement" status="active" version="1.0.0"\n'
        '               verification="inspection">\n'
        "    A later wave owns the unrelated storage path this row must not touch.\n"
        "  </requirement>\n"
        f'  <task id="{TASK}" kind="task" status="active" version="1.0.0"\n'
        '        applies-to="auger.spec.loop" verification="test"\n'
        f'        plan="{PLAN}" plan-version="1.0.0"\n'
        f'        in-scope="{SCOPE}" acceptance="SG-JUDGE-AC-1" out-of-scope="{EXCLUDED}">\n'
        "    Keep the loop fixture marker; do not touch the excluded storage path.\n"
        f'    <exclusion ref="{EXCLUDED}" reason="owned by the dispatch wave"/>\n'
        "  </task>\n"
        "</spec>\n"
    )
    (root / "loop.xml").write_text(document, encoding="utf-8")
    return root


def make_board(base: Path) -> Path:
    board = base / "board"
    board.mkdir()
    done = subprocess.run(
        [
            boardctl(),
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


def boardctl() -> str:
    assert BOARDCTL is not None
    return BOARDCTL


def board_show(board: Path, row_id: str) -> dict | None:
    done = subprocess.run(
        [boardctl(), "-C", str(board), "show", row_id],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        return None
    return json.loads(done.stdout)


def make_row(board: Path, row_id: str, *, reasoning: str) -> None:
    done = subprocess.run(
        [
            boardctl(),
            "-C",
            str(board),
            "create",
            "--id",
            row_id,
            "--title",
            "The spec-to-build judge leg",
            "--acceptance-criteria",
            f"AC1: {row_id} carries the approved packet and its ledger decision.",
            "--reasoning",
            reasoning,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr


def bind_fixture(root: Path, board: Path, ledger: Path) -> dict:
    """The REAL AUG-201 writer for the fixture: packet -> approval -> bind row -> intake."""
    done = subprocess.run(
        [
            sys.executable,
            str(WRITER),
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
            "spec-loop-owner",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, f"the writer failed: {done.stdout}\n{done.stderr}"
    return json.loads(done.stdout)


def _git(repo: Path, *args: str) -> str:
    out = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, check=False
    )
    assert out.returncode == 0, f"git {args}: {out.stdout}{out.stderr}"
    return out.stdout.strip()


def make_fixture_repo(base: Path, *, aligned: bool = True) -> Path:
    """The repo the packet's obligation is tracked in: one module + one pytest obligation."""
    repo = base / "repo"
    (repo / ".gitreins").mkdir(parents=True)
    (repo / FIXTURE_TEST).parent.mkdir(parents=True)
    (repo / "conftest.py").write_text(
        '"""The fixture repo root on sys.path, so the obligation can import loop_fixture."""\n',
        encoding="utf-8",
    )
    (repo / FIXTURE_SOURCE).write_text(
        '"""The loop fixture source."""\n' + (ALIGNED if aligned else MISALIGNED),
        encoding="utf-8",
    )
    (repo / FIXTURE_TEST).write_text(
        '"""The packet\'s tracked obligation."""\n\n'
        "def test_loop_obligation():\n"
        "    import loop_fixture\n"
        "\n"
        "    assert isinstance(loop_fixture.MARKER, str)\n",
        encoding="utf-8",
    )
    (repo / ".gitreins" / "config.yaml").write_text(
        f"guards:\n  test_command: {sys.executable} -m pytest -q\n  test_timeout: 300\n"
        "history:\n  storage: git\n",
        encoding="utf-8",
    )
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "auger-spec-loop@example.invalid")
    _git(repo, "config", "user.name", "Auger spec loop")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "fixture: the aligned loop")
    return repo


def run_flow(argv: list[str]) -> tuple[int, str, str]:
    done = subprocess.run(
        [sys.executable, str(FLOW), *argv], capture_output=True, text=True
    )
    return done.returncode, done.stdout, done.stderr


def flow_args(base: Path, repo: Path) -> list[str]:
    return [
        "--spec-root",
        str(base / "corpus"),
        "--plan",
        PLAN,
        "--row",
        TASK,
        "--board",
        str(base / "board"),
        "--ledger",
        str(base / "ledger"),
        "--repo-root",
        str(repo),
        "--gitreins-root",
        str(gitreins()),
    ]


def packet_path(base: Path) -> Path:
    return base / "ledger" / "judge-packets" / f"{PLAN}-{TASK}.json"


def spec_root_or_skip() -> None:
    if not (AUGER.is_file() and WRITER.is_file()):
        pytest.skip(
            f"{AUGER} / {WRITER} missing, so no packet can be emitted or bound in this checkout"
        )


# ================================================================= AC1 + AC2: the flow
def test_the_flow_binds_the_approved_row_and_refuses_a_foreign_packet(tmp_path):
    """AC1+AC2: emit -> parity (row bytes == packet metadata == ledger decision)."""
    spec_root_or_skip()
    boardctl()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(
        board,
        CANONICAL,
        reasoning="the canonical loop row a bound packet is recorded onto",
    )
    repo = make_fixture_repo(tmp_path)
    binding = bind_fixture(root, board, tmp_path / "ledger")

    code, _stdout, stderr = run_flow([*flow_args(tmp_path, repo), "--skip-judge"])
    assert code == 0, f"the flow refused: {stderr}"
    record, refusal = _flow_record(stdout=_stdout)
    assert refusal == {}, refusal

    # AC2: one digest, read three ways.
    assert record["parity"]["equal"] is True, record["parity"]
    assert record["parity"]["brief_digest"] == binding["digest"], record["parity"]
    assert record["parity"]["packet_digest"] == binding["digest"], record["parity"]
    assert record["parity"]["ledger_digest"] == binding["plan_digest"], record["parity"]
    assert record["parity"]["board_id_parity"] is True
    assert record["parity"]["criteria_verbatim"] is True

    # The emitted packet is the writer's packet file (the emitter is the verb).
    assert Path(record["packet_path"]).is_absolute()
    assert record["packet_digest"] == binding["digest"]

    # A foreign digest stamped into packet metadata refuses parity before any judge.
    document = json.loads(packet_path(tmp_path).read_text(encoding="utf-8"))
    document["packet"]["digests"]["packet"] = "0" * 64
    foreign = tmp_path / "foreign-packet.json"
    foreign.write_text(json.dumps(document), encoding="utf-8")
    code, _stdout, stderr = run_flow(
        [*flow_args(tmp_path, repo), "--skip-judge", "--packet-file", str(foreign)]
    )
    refusal = _flow_record(stderr=stderr)[1]
    assert code == 2, stderr
    assert refusal["code"] == "parity-refused", refusal

    # Corrupt packet bytes refuse before any judge could read them (AC4 leg A).
    corrupt = tmp_path / "corrupt-packet.json"
    corrupt.write_text('{"packet": {"board_id": "AUG-202"', encoding="utf-8")
    code, _stdout, stderr = run_flow(
        [*flow_args(tmp_path, repo), "--skip-judge", "--packet-file", str(corrupt)]
    )
    refusal = _flow_record(stderr=stderr)[1]
    assert code == 2, stderr
    assert refusal["code"] == "packet-file-corrupt", refusal


def _flow_record(stdout: str = "", stderr: str = "") -> tuple[dict, dict]:
    """(record, refusal) from a flow run — the record stream and the refusal stream differ."""
    for stream in (stdout, stderr):
        if not stream.strip():
            continue
        try:
            payload = json.loads(stream)
        except json.JSONDecodeError:
            continue
        if payload.get("status") == "refused":
            return {}, payload
        if payload.get("closeout") is not None or payload.get("parity") is not None:
            return payload, {}
    return {}, {}


def test_parity_refuses_when_the_packet_names_a_foreign_digest(tmp_path):
    """AC2 (negative): a tampered packet FILE cannot ride past parity via --packet-file."""
    spec_root_or_skip()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(board, CANONICAL, reasoning="the canonical loop row")
    make_fixture_repo(tmp_path)
    bind_fixture(root, board, tmp_path / "ledger")
    document = json.loads(packet_path(tmp_path).read_text(encoding="utf-8"))
    document["packet"]["digests"]["packet"] = "0" * 64
    foreign = tmp_path / "foreign-packet.json"
    foreign.write_text(json.dumps(document), encoding="utf-8")
    code, _stdout, stderr = run_flow(
        [
            *flow_args(tmp_path, tmp_path / "repo"),
            "--skip-judge",
            "--packet-file",
            str(foreign),
        ]
    )
    assert code == 2, stderr
    refusal = _flow_record(stderr=stderr)[1]
    assert refusal["code"] == "parity-refused", refusal
    assert refusal["message"].startswith("the row bytes, the judge packet"), refusal


# ================================================================= AC3: the judge reads it
def test_a_misaligned_diff_fails_at_the_packet_stage_naming_the_obligation(
    tmp_path, monkeypatch
):
    """AC3 (misaligned): the judge grades the packet's OBLIGATION and names it when red."""
    spec_root_or_skip()
    boardctl()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(board, CANONICAL, reasoning="the canonical loop row")
    repo = make_fixture_repo(tmp_path, aligned=True)
    bind_fixture(root, board, tmp_path / "ledger")
    _git(repo, "update-index", "--refresh")  # the graded tree is the committed one
    (repo / FIXTURE_SOURCE).write_text(
        '"""The loop fixture source."""\n' + MISALIGNED, encoding="utf-8"
    )
    _git(repo, "add", FIXTURE_SOURCE)
    _git(repo, "commit", "-qm", "a deliberately misaligned worker diff")

    module = flow_module()
    tier2: list[str] = []
    stub_engine(monkeypatch, tier2)
    packet = json.loads(packet_path(tmp_path).read_text(encoding="utf-8"))
    packet["packet"]["board_task"] = {
        "id": TASK,
        "title": "the loop fixture",
        "acceptance_criteria": ACCEPTANCE,
        "worker_summary": "PASS: everything is green (an untrusted, wrong summary)",
    }
    judged = tmp_path / "judged-packet.json"
    judged.write_text(json.dumps(packet), encoding="utf-8")

    response = module.run_judge(
        {
            "packet_path": str(judged),
            "row": TASK,
            "repo_root": str(repo),
            "gitreins_root": str(gitreins()),
            "skip_tier2": True,
            "digest": "probe",
        }
    )
    # The misaligned diff FAILS, the packet's obligation id is NAMED in the failure, and the
    # verdict is a real persisted run (a run dir + verdict.json exist for the foreman).
    assert response["passed"] is False, response
    evidence = response["auger_evidence"] or {}
    failed = [item for item in evidence.get("test_results", []) if not item["passed"]]
    assert failed, evidence
    assert failed[0]["id"] == OBLIGATION, failed
    assert FIXTURE_SELECTOR in failed[0]["target"], failed
    assert isinstance(response["run_id"], str) and len(response["run_id"]) == 8, (
        response
    )
    assert Path(response["verdict_path"]).is_file(), response
    verdict = json.loads(Path(response["verdict_path"]).read_text(encoding="utf-8"))
    assert verdict["passed"] is False, verdict["summary"]
    # The obligation is NAMED on the persisted verdict: the packet stage summary lists it.
    packet_stage = json.dumps(verdict["stages"]["auger_packet"])
    assert OBLIGATION in packet_stage, verdict["stages"]
    # Fail closed by design: the obligation red is the verdict; tier 2 was never invoked.
    assert "constructed" not in tier2, tier2


def test_an_aligned_control_diff_passes_the_packet_stage(tmp_path, monkeypatch):
    """AC3 (control): the aligned tree passes the real consumer's tracked obligations."""
    spec_root_or_skip()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(board, CANONICAL, reasoning="the canonical loop row")
    repo = make_fixture_repo(tmp_path, aligned=True)
    bind_fixture(root, board, tmp_path / "ledger")

    module = flow_module()
    stub_engine(monkeypatch, [])
    packet = json.loads(packet_path(tmp_path).read_text(encoding="utf-8"))
    packet["packet"]["board_task"] = {
        "id": TASK,
        "title": "the loop fixture",
        "acceptance_criteria": ACCEPTANCE,
    }
    judged = tmp_path / "judged-packet.json"
    judged.write_text(json.dumps(packet), encoding="utf-8")
    response = module.run_judge(
        {
            "packet_path": str(judged),
            "row": TASK,
            "repo_root": str(repo),
            "gitreins_root": str(gitreins()),
            "skip_tier2": True,
            "digest": "probe",
        }
    )
    assert response["passed"] is True, response
    evidence = response["auger_evidence"] or {}
    assert evidence["valid"] is True, evidence
    assert all(item["passed"] for item in evidence["test_results"]), evidence
    verdict = json.loads(Path(response["verdict_path"]).read_text(encoding="utf-8"))
    assert verdict["passed"] is True


# ================================================================= AC4: fail closed
def test_a_corrupt_packet_degrades_to_tier1_only_without_tier2(tmp_path, monkeypatch):
    """AC4 (corrupt): a packet failing the REAL adapter's rules never reaches tier 2."""
    spec_root_or_skip()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(board, CANONICAL, reasoning="the canonical loop row")
    repo = make_fixture_repo(tmp_path)
    bind_fixture(root, board, tmp_path / "ledger")

    module = flow_module()
    tier2: list[str] = []
    stub_engine(monkeypatch, tier2)
    packet = json.loads(packet_path(tmp_path).read_text(encoding="utf-8"))
    packet["packet"]["spec_blocks"][0]["status"] = (
        "stale"  # corrupt AFTER emit, before intake
    )
    corrupted = tmp_path / "corrupted-after-emit.json"
    corrupted.write_text(json.dumps(packet), encoding="utf-8")
    response = module.run_judge(
        {
            "packet_path": str(corrupted),
            "row": TASK,
            "repo_root": str(repo),
            "gitreins_root": str(gitreins()),
            "skip_tier2": False,  # tier 2 is ALLOWED to run — the corrupt packet must deny it
            "digest": "probe",
        }
    )
    assert response["passed"] is False, response
    assert tier2 == [], (
        f"tier 2 ran on a corrupt packet: {tier2}"
    )  # never even constructed
    evidence = response["auger_evidence"] or {}
    assert evidence["valid"] is False, evidence
    assert response["run_id"], response  # the negative run is a REAL persisted verdict
    verdict = json.loads(Path(response["verdict_path"]).read_text(encoding="utf-8"))
    assert verdict["passed"] is False, verdict
    assert ("tier2" not in verdict["stages"]) and (
        "auger_packet" in verdict["stages"]
    ), verdict
    assert verdict["stages"]["auger_packet"]["passed"] is False, verdict["stages"]
    assert "unresolved" in verdict["stages"]["auger_packet"]["summary"], verdict[
        "stages"
    ]


def test_a_non_spec_row_refuses_the_judge_leg_with_a_typed_refusal(tmp_path):
    """AC4 (non-spec): a row without an approved packet never emits, never judges."""
    spec_root_or_skip()
    boardctl()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(
        board,
        "PLAIN-ROW",
        reasoning="no packet, no plan, no ledger decision",
    )
    code, _stdout, stderr = run_flow(
        [
            "--spec-root",
            str(root),
            "--plan",
            PLAN,
            "--row",
            "PLAIN-ROW",
            "--board",
            str(board),
            "--ledger",
            str(tmp_path / "empty-ledger"),
            "--repo-root",
            str(tmp_path),
        ]
    )
    assert code == 2, stderr
    refusal = _flow_record(stderr=stderr)[1]
    assert refusal["code"] == "emit-refused", refusal


# ================================================================= AC1: the record path
def test_the_flow_records_the_judge_run_on_the_row(tmp_path, monkeypatch):
    """AC1 (record): `--record` appends the run id + verdict onto the row via boardctl."""
    spec_root_or_skip()
    boardctl()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(board, CANONICAL, reasoning="the canonical loop row")
    make_fixture_repo(tmp_path)
    bind_fixture(root, board, tmp_path / "ledger")

    module = flow_module()
    fake_judge = {
        "task_id": TASK,
        "passed": True,
        "summary_tail": "COMPLETE — tier 2 graded the packet obligations green",
        "tier2_skipped": True,
        "run_id": "aaaa1111",
        "run_dir": str(tmp_path / "history" / "2026-01-01" / "aaaa1111"),
        "verdict_path": str(
            tmp_path / "history" / "2026-01-01" / "aaaa1111" / "verdict.json"
        ),
        "history_commit": "0" * 8,
        "auger_evidence": {"valid": True, "board_id": TASK},
        "error": None,
    }
    monkeypatch.setattr(module, "_dispatch_judge", lambda request, args: fake_judge)
    argv = [
        *flow_args(tmp_path, tmp_path / "repo"),
        "--packet-file",
        str(packet_path(tmp_path)),
        "--record",
    ]
    args = module.build_parser().parse_args(argv)
    record = module.closeout(args)
    assert record["verdict"] == "PASS", record
    assert record["recorded"]["recorded"] is True, record["recorded"]
    note = str(board_show(board, TASK).get("foreman_note") or "")
    assert f"{module.NOTE_KEYWORD}: row={TASK}" in note, note
    assert "run=aaaa1111" in note and "verdict=PASS" in note, note
    assert binding_digest(tmp_path) in note, note

    # Idempotent record: `--from-record` reuses the SAME run id, parity still holds,
    # and a second note is refused by dedupe (recorded=False, already_present=True).
    reuse = tmp_path / "reuse-record.json"
    reuse.write_text(json.dumps({"judge": fake_judge}), encoding="utf-8")
    reused_args = module.build_parser().parse_args(
        [
            *flow_args(tmp_path, tmp_path / "repo"),
            "--packet-file",
            str(packet_path(tmp_path)),
            "--skip-judge",
            "--from-record",
            str(reuse),
            "--record",
        ]
    )
    record = module.closeout(reused_args)
    assert record["verdict"] == "PASS", record
    assert record["judge"]["run_id"] == "aaaa1111", record["judge"]
    assert record["recorded"]["already_present"] is True, record["recorded"]


def binding_digest(base: Path) -> str:
    """The digest the writer recorded, read back from the ledger decision (AC2 anchor)."""
    ledger = base / "ledger" / "plan-approvals.jsonl"
    decision = json.loads(ledger.read_text(encoding="utf-8").strip().split("\n")[-1])
    return str(decision["digest"])


# ================================================================= the criteria seam
# The engine's coverage stage grades ONE verdict item per criteria ELEMENT, matching by
# normalised text (`engine/gate.py::check_coverage`). The flow used to hand it a
# one-element list holding the whole newline-joined acceptance blob, so a judge that
# graded every AC still left the blob `ungraded` and the verdict FAILed as "ungraded"
# (run 24a99e19). These tests pin the split — and pin that the split is what the engine
# needs, by running the REAL coverage stage over both shapes.
AC_BLOB = (
    "SPEC-APPROVAL-AC1: a writer path that binds the approved packet to the row.\n"
    "SPEC-APPROVAL-AC2: judge-packet succeeds against the real board.\n"
    "SPEC-APPROVAL-AC3: tamper evidence proven, the digest cannot be silently refreshed.\n"
    "SPEC-APPROVAL-AC4: proven end-to-end on one real row with ids named.\n"
    "SPEC-APPROVAL-AC5: no full-file re-serialization of tasks.jsonl.\n"
)


def test_five_ac_lines_split_into_five_criteria_in_order():
    module = flow_module()
    items = module.criteria_items(AC_BLOB)
    assert len(items) == 5, items
    for index, item in enumerate(items, start=1):
        assert item.startswith(f"SPEC-APPROVAL-AC{index}: "), items
    # No edits to the criteria text: the split is a line split of the input itself.
    assert items == [line for line in AC_BLOB.splitlines() if line.strip()]


def test_a_prose_blob_without_ac_markers_stays_one_byte_identical_criterion():
    module = flow_module()
    prose = (
        "The loop fixture keeps the marker string a plain str.\n"
        "It also keeps the obligation test green.\n"
    )
    assert module.criteria_items(prose) == [prose]


def test_a_single_line_stays_one_criterion():
    module = flow_module()
    line = "SPEC-APPROVAL-AC1: a writer path that binds the approved packet to the row."
    assert module.criteria_items(line) == [line]


def test_an_empty_or_missing_blob_yields_no_criteria():
    module = flow_module()
    assert module.criteria_items("") == []
    assert module.criteria_items(None) == []


def test_the_split_is_what_the_engines_coverage_stage_needs():
    """Both shapes through the REAL `check_coverage`: the blob is UNGRADED, the split is covered.

    This is the defect itself, in one test: the verdict is identical (five PASS items, one per
    AC), so only the criteria SHAPE can explain a coverage failure.
    """
    sys.path.insert(0, str(gitreins()))
    from engine.gate import check_coverage

    lines = [line for line in AC_BLOB.splitlines() if line.strip()]
    verdict = {"items": [{"criterion": line, "status": "PASS"} for line in lines]}

    blob = check_coverage(verdict, [AC_BLOB])
    assert blob.ungraded == (AC_BLOB,), blob
    assert blob.complete is False, blob

    split = check_coverage(verdict, flow_module().criteria_items(AC_BLOB))
    assert split.ungraded == (), split
    assert split.failing == (), split
    assert split.complete is True, split


def test_run_judge_hands_the_engine_one_criterion_per_ac(tmp_path, monkeypatch):
    """WIRING: the criteria the engine actually GRADES are five, not the one blob.

    `Judge._prepare_auger_task` replaces the Task's criteria with the ones the packet adapter
    derives for itself, so asserting `task.criteria` alone is not enough (a first attempt at
    this fix passed that assertion and the verdict still read `ungraded: <the blob>`): the
    adapter's own `prepare()` is driven here too, over exactly the board task the flow set.
    """
    spec_root_or_skip()
    boardctl()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(board, CANONICAL, reasoning="the canonical loop row")
    repo = make_fixture_repo(tmp_path)
    bind_fixture(root, board, tmp_path / "ledger")

    module = flow_module()
    sys.path.insert(0, str(gitreins()))
    from engine import judge as engine_judge
    from engine import llm as engine_llm
    from engine import persist as engine_persist
    from engine.auger_packet import TaskPacketAdapter

    seen: dict[str, object] = {}

    class FakeResult:
        task_id = TASK
        passed = True
        summary = "the engine was not driven here"
        pipeline_result: dict = {}

    class FakeJudge:
        def __init__(self, *_args, **_kwargs) -> None:
            pass

        def evaluate_task(self, task, skip_tier2=False):  # noqa: ARG002
            seen["criteria"] = list(task.criteria)
            seen["board_task"] = task.board_task
            seen["auger_packet"] = task.auger_packet
            return FakeResult()

    monkeypatch.setattr(engine_llm, "LLMClient", lambda: object())
    monkeypatch.setattr(engine_judge, "Judge", FakeJudge)
    monkeypatch.setattr(engine_persist, "persist_evaluation", lambda *_a, **_k: "0" * 8)

    # The 5-AC blob the real AUG-201-APPROVAL packet carries, fed through the same request.
    document = json.loads(packet_path(tmp_path).read_text(encoding="utf-8"))
    document["acceptance_criteria"] = AC_BLOB
    document["packet"]["board_task"] = {
        "id": TASK,
        "title": "the loop fixture",
        "acceptance_criteria": AC_BLOB,
    }
    judged = tmp_path / "five-ac-packet.json"
    judged.write_text(json.dumps(document), encoding="utf-8")

    response = module.run_judge(
        {
            "packet_path": str(judged),
            "row": TASK,
            "repo_root": str(repo),
            "gitreins_root": str(gitreins()),
            "skip_tier2": True,
            "digest": "probe",
        }
    )
    assert response["error"] is None, response
    expected = [line for line in AC_BLOB.splitlines() if line.strip()]
    # The Task's criteria...
    assert seen["criteria"] == expected, seen
    # ...and the list the engine GRADES, derived by the real adapter from the board task.
    context = TaskPacketAdapter(str(repo)).prepare(
        seen["board_task"], seen["auger_packet"]
    )
    assert context["criteria"] == expected, context["criteria"]
    assert len(context["criteria"]) == 5, context["criteria"]
    # The packet FILE is untouched: the criteria bytes the parity check compares are the same.
    on_disk = json.loads(judged.read_text(encoding="utf-8"))
    assert on_disk["acceptance_criteria"] == AC_BLOB, on_disk["acceptance_criteria"]


def test_the_board_task_blob_shape_is_left_alone_for_a_single_criterion_packet(
    tmp_path, monkeypatch
):
    """No split -> no rewrite: a one-line criteria packet reaches the adapter byte-identical."""
    spec_root_or_skip()
    boardctl()
    root = write_corpus(tmp_path)
    board = make_board(tmp_path)
    make_row(board, CANONICAL, reasoning="the canonical loop row")
    repo = make_fixture_repo(tmp_path)
    bind_fixture(root, board, tmp_path / "ledger")

    module = flow_module()
    sys.path.insert(0, str(gitreins()))
    from engine import judge as engine_judge
    from engine import llm as engine_llm
    from engine import persist as engine_persist
    from engine.auger_packet import TaskPacketAdapter

    seen: dict[str, object] = {}

    class FakeResult:
        task_id = TASK
        passed = True
        summary = "the engine was not driven here"
        pipeline_result: dict = {}

    class FakeJudge:
        def __init__(self, *_args, **_kwargs) -> None:
            pass

        def evaluate_task(self, task, skip_tier2=False):  # noqa: ARG002
            seen["criteria"] = list(task.criteria)
            seen["board_task"] = task.board_task
            seen["auger_packet"] = task.auger_packet
            return FakeResult()

    monkeypatch.setattr(engine_llm, "LLMClient", lambda: object())
    monkeypatch.setattr(engine_judge, "Judge", FakeJudge)
    monkeypatch.setattr(engine_persist, "persist_evaluation", lambda *_a, **_k: "0" * 8)

    document = json.loads(packet_path(tmp_path).read_text(encoding="utf-8"))
    one_line = "SPEC-APPROVAL-AC1: the only criterion this row carries."
    document["acceptance_criteria"] = one_line
    document["packet"]["board_task"] = {
        "id": TASK,
        "title": "the loop fixture",
        "acceptance_criteria": one_line,
    }
    judged = tmp_path / "one-ac-packet.json"
    judged.write_text(json.dumps(document), encoding="utf-8")

    module.run_judge(
        {
            "packet_path": str(judged),
            "row": TASK,
            "repo_root": str(repo),
            "gitreins_root": str(gitreins()),
            "skip_tier2": True,
            "digest": "probe",
        }
    )
    assert seen["criteria"] == [one_line], seen
    assert seen["board_task"]["acceptance_criteria"] == one_line, seen["board_task"]
    context = TaskPacketAdapter(str(repo)).prepare(
        seen["board_task"], seen["auger_packet"]
    )
    assert context["criteria"] == [one_line], context["criteria"]
