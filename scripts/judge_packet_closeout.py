#!/usr/bin/env python3
"""AUG-202: the judge leg of the spec-to-build loop — ONE scripted closeout flow
for a spec-bearing row, from the approved packet to a real GitReins judge run id
recorded on the row.

The loop until now:

  AUG-200 build leg ... the worker brief is built from the row's spec context
  AUG-201 approval leg  the approved task packet is bound to the canonical row
                        (packet id + digest + trace + ledger path on the row)

  THIS SCRIPT ........  the judge leg: emit `auger spec judge-packet` from the
                        approved row, PARITY-CHECK the digest against the bytes
                        the row carries (AC2), run the REAL GitReins judge
                        against the packet — `engine.auger_packet.TaskPacketAdapter`,
                        exactly the consumer the packet was built for (AC3) —
                        and record the run id and verdict on the row (AC1)
                        through `boardctl update`, never a hand-serialized edit.

The parity proof is the point of the whole row. The row's `reasoning` carries the
approved task packet byte for byte; the digest an approval is bound to is the
sha256 of those canonical bytes. This script recomputes that digest from the ROW
(the brief evidence) and compares it with what the JUDGE PACKET names
(`digests.packet`) and with what the APPROVAL LEDGER decided — three readings of
one digest. If any of the three disagree, the flow refuses BEFORE a judge runs:
a judge that grades bytes the worker never approved is worse than no closeout.

The judge leg shells out to the GitReins virtualenv's own interpreter (the
engine has its own dependency set; Auger's venv need not carry it) via the
`--run-judge` mode this file also serves. The driver imports the REAL engine
(`engine.judge.Judge`, `engine.task_manager.Task`, `engine.persist.persist_evaluation`)
and attaches the packet to the task the way `tests/test_auger_task_packet.py`
wires it — `task.board_task` + `task.auger_packet` — so the judge grades the
packet's tracked test obligations at tier 1 (fail closed through
PacketValidationError, never tier 2) and tier 2 reads the packet's scope and
criteria through the prepared task context.

Board closeout is the FOREMAN's act. This script records evidence (the note) on
demand with `--record`, and always PRINTS the exact `boardctl` commands the
closeout needs — it never flips a row status.

Usage:

  python3 scripts/judge_packet_closeout.py \\
    --spec-root specs --plan AUG-201-PLAN --row AUG-201-APPROVAL \\
    --board .coding-hermes/board --ledger specs/.auger \\
    [--repo-root .] [--auger auger.py] [--boardctl boardctl] \\
    [--gitreins-root DIR] [--judge-python PATH] \\
    [--packet-file PATH]      # re-use an emitted packet instead of re-emitting
    [--skip-judge]            # emit + parity only (probes; no LLM, no engine)
    [--skip-tier2]            # run the judge with tier 2 skipped (obligations only)
    [--record]                # append the closeout note onto the row via boardctl
    [--out PATH]              # also write the record JSON here (atomic)

Exit codes:

  0  the flow completed; closeout evidence ready (judge verdict was PASS)
  3  the flow completed; the judge verdict was FAIL (recorded honestly)
  1  the judge leg could not run (engine unavailable, interpreter missing) —
     a closeout that cannot run its judge says so, never exits 0 with no judge
  2  a typed refusal BEFORE any judge ran: emit-refused, packet-file-corrupt,
     parity-refused, board-row-missing, approval-ledger-missing, record-refused
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

NOTE_KEYWORD = "auger-judge-closeout"
LEDGER_NAME = "plan-approvals.jsonl"
DEFAULT_GITREINS_ROOT = "/home/kara/gitreins"

REFUSAL_EXIT = 2
UNEXPECTED_EXIT = 1
FAIL_VERDICT_EXIT = 3


class CloseoutRefused(Exception):
    """A typed refusal before (or beside) the judge run, with the step that refused."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


# ---------------------------------------------------------------- shared plumbing
def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = Path(tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False).name)
    handle.write_text(text, encoding="utf-8")
    os.replace(handle, path)


def _canonical_sha256(document: object) -> str:
    """The digest an auger approval binds: sha256 of the canonical JSON bytes."""
    canonical = json.dumps(
        document, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _run(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(argv, capture_output=True, text=True, check=False)


def _boardctl_read(
    args: argparse.Namespace, argv: list[str], step: str, *, require_json: bool = True
) -> dict:
    boardctl = args.boardctl or "boardctl"
    done = _run([boardctl, "-C", str(args.board), *argv])
    if done.returncode != 0:
        raise CloseoutRefused(
            f"boardctl-{step}-failed",
            f"{step} exited {done.returncode}: {(done.stderr or done.stdout).strip()[:400]}",
        )
    if not require_json:
        # `boardctl update` narrates on stdout; its success is the exit code.
        return {}
    try:
        return dict(json.loads(done.stdout))
    except json.JSONDecodeError as exc:
        raise CloseoutRefused(
            f"boardctl-{step}-unreadable", f"no row JSON on stdout: {exc}"
        ) from None


def row_note(args: argparse.Namespace, row: str) -> str:
    row_document = _boardctl_read(args, ["show", row], "show")
    return (
        str(row_document.get("foreman_note") or "")
        + " "
        + str(row_document.get("note") or "")
    )


# ---------------------------------------------------------------- step 1: emit
def emit_packet(args: argparse.Namespace) -> tuple[Path, str]:
    """`auger spec judge-packet` — the emitter is the verb, never a re-derivation."""
    auger = args.auger or str(Path(__file__).resolve().parents[1] / "auger.py")
    argv = [
        sys.executable,
        str(auger),
        "spec",
        "judge-packet",
        str(args.spec_root),
        "--plan",
        args.plan,
        "--row",
        args.row,
        "--board",
        str(args.board),
        "--ledger",
        str(args.ledger),
        "--repo-root",
        str(args.repo_root or Path.cwd()),
    ]
    if args.worker_summary:
        argv.extend(["--worker-summary", args.worker_summary])
    done = _run(argv)
    if done.returncode != 0:
        raise CloseoutRefused(
            "emit-refused",
            f"auger spec judge-packet exited {done.returncode}: "
            f"{(done.stderr or done.stdout).strip()[:600]}",
        )
    head = json.loads(done.stdout)
    return Path(head["path"]), str(head["digest"])


def load_packet_file(path: Path) -> dict:
    """Load the emitted judge-packet document; refuse corrupt bytes before any judge."""
    try:
        return dict(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as exc:
        raise CloseoutRefused(
            "packet-file-corrupt",
            f"{path}: {exc} — a judge cannot consume packet bytes nobody can read",
        ) from None


# ---------------------------------------------------------------- step 2: parity (AC2)
def brief_digest_from_row(args: argparse.Namespace, row: dict) -> str:
    """The digest the WORKER side is bound to: sha256 of the approved packet the row carries.

    The canonical row carries the approved task-packet bytes as the leading JSON value of its
    `reasoning` (the AUG-201 writer's shape), so recomputing their canonical sha256 reproduces
    the digest the approval (and the worker brief built from it) is bound to.
    """
    reasoning = str(row.get("reasoning") or "")
    if not reasoning.lstrip().startswith("{"):
        raise CloseoutRefused(
            "row-carries-no-packet",
            f"{args.row}: the canonical row reasoning does not carry a JSON packet document — "
            "run the AUG-201 writer (scripts/bind_row_approval.py) first",
        )
    try:
        document, _rest = json.JSONDecoder().raw_decode(reasoning.lstrip())
    except json.JSONDecodeError as exc:
        raise CloseoutRefused(
            "row-carries-no-packet",
            f"{args.row}: the packet document does not parse: {exc}",
        ) from None
    return _canonical_sha256(document)


def ledger_decision_digest(args: argparse.Namespace, plan: str) -> tuple[str, str]:
    """The digest the APPROVAL ledger decided: the LATEST record for the plan."""
    ledger = Path(args.ledger or Path(args.spec_root) / ".auger") / LEDGER_NAME
    if not ledger.is_file():
        raise CloseoutRefused(
            "approval-ledger-missing",
            f"{ledger} does not exist — approve the plan first",
        )
    decision = None
    for line in ledger.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("plan") == plan:
            decision = record
    if decision is None:
        raise CloseoutRefused(
            "approval-ledger-missing", f"{ledger} carries no record for plan {plan}"
        )
    return str(decision.get("digest") or ""), str(decision.get("decision") or "")


def parity_check(args: argparse.Namespace, packet_doc: dict) -> dict:
    """AC2 parity: one digest, read three ways — row bytes, packet metadata, ledger decision."""
    row = _boardctl_read(args, ["show", args.row], "show")

    # The wrapper document carries the inner packet (`digests` lives THERE); on the file the
    # only top-level digest is the PLANNING digest (`digest`), for older single-key readers.
    packet = (
        packet_doc.get("packet") if isinstance(packet_doc.get("packet"), dict) else {}
    )
    packet_digests = packet.get("digests") or {}
    brief = brief_digest_from_row(args, row)
    recorded = str(packet_digests.get("packet") or "")
    ledger_digest, ledger_decision = ledger_decision_digest(args, args.plan)
    plan_digest = str(packet_digests.get("plan") or packet_doc.get("digest") or "")

    parity = {
        "brief_digest": brief,
        "packet_digest": recorded,
        "ledger_digest": ledger_digest,
        "ledger_decision": ledger_decision,
        "plan_digest": plan_digest,
        "brief_equals_packet": brief == recorded,
        "board_id_parity": str(packet.get("board_id") or "")
        == str(row.get("id") or ""),
        "criteria_verbatim": (packet.get("acceptance_criteria") or "")
        == (row.get("acceptance_criteria") or ""),
        "ledger_equals_plan": ledger_digest == plan_digest,
        "equal": (
            brief == recorded
            and str(packet.get("board_id") or "") == str(row.get("id") or "")
            and (packet.get("acceptance_criteria") or "")
            == (row.get("acceptance_criteria") or "")
            and ledger_digest == plan_digest
        ),
    }
    if not parity["equal"]:
        raise CloseoutRefused(
            "parity-refused",
            "the row bytes, the judge packet and the approval ledger do not name the same "
            f"digest: brief={brief} packet={recorded} ledger(plan)={ledger_digest} "
            f"plan-digest={plan_digest} — re-run the AUG-201 writer, never re-stamp a digest",
        )
    parity["witness_row_reasoning_sha256"] = hashlib.sha256(
        str(row.get("reasoning") or "").encode("utf-8")
    ).hexdigest()
    return parity


# ---------------------------------------------------------------- step 3: the judge leg
#: One acceptance-criteria line that carries its own id (``SPEC-APPROVAL-AC1: ...``,
#: ``AC3: ...``). A blob shaped this way is one criterion PER LINE to the engine.
_AC_ENTRY = re.compile(r"^[A-Z][A-Z0-9_.-]*AC\d+\b")


def criteria_items(text: str | None) -> list[str]:
    """Split an acceptance-criteria blob into the per-criterion items the engine grades.

    The engine's coverage stage (`engine/gate.py::check_coverage`) requires ONE verdict
    item per criteria element and matches them by normalised text, so handing it a single
    newline-joined blob can never be covered: a judge that grades all five ACs still leaves
    the one blob criterion `ungraded` and the verdict FAILs for a reason that has nothing to
    do with the work. A blob whose every line carries its own AC id is therefore one
    criterion per line, order preserved, bytes untouched; any other shape (prose paragraphs,
    one line, an empty blob) stays exactly what it was. No dedupe, no truncation, no reflow.
    """
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    if len(lines) > 1 and all(_AC_ENTRY.match(line) for line in lines):
        return lines
    return [text] if text else []


def run_judge(request: dict) -> dict:
    """The judge leg as one importable function — driven in-process by the tests, in a
    subprocess (the GitReins venv's interpreter) by the flow.

    `request` keys: packet_path, row, repo_root, gitreins_root, worker_summary, skip_tier2.
    The response carries the run id, the run dir, the verdict path, `passed` and the
    auger-packet evidence the judge attached.
    """
    repo_root = str(Path(request["repo_root"]).resolve())
    root = str(Path(request.get("gitreins_root") or DEFAULT_GITREINS_ROOT).resolve())
    if root not in sys.path:
        sys.path.insert(0, root)
    try:
        from engine import judge as engine_judge  # type: ignore
        from engine import persist as engine_persist  # type: ignore
        from engine import task_manager as engine_tasks  # type: ignore
        from engine.llm import LLMClient  # type: ignore
    except (ImportError, OSError) as exc:
        return {
            "error": (
                f"gitreins engine unavailable from {sys.executable}: {exc} — run the judge leg "
                f"with {root}/.venv/bin/python (or pass --judge-python)"
            ),
            "run_id": None,
            "run_dir": None,
            "verdict_path": None,
            "passed": None,
        }

    document = dict(
        json.loads(Path(request["packet_path"]).read_text(encoding="utf-8"))
    )
    packet = document["packet"]
    if not packet.get("board_task"):
        packet["board_task"] = {
            "id": str(packet["board_id"]),
            "title": str(request.get("title") or packet["board_id"]),
            "acceptance_criteria": document.get("acceptance_criteria")
            or packet.get("acceptance_criteria"),
            "worker_summary": request.get("worker_summary"),
        }

    board_task = packet["board_task"]
    # ONE engine criterion per AC: the coverage stage matches verdict items to criteria
    # elements one-for-one, so a single newline-joined blob can never be fully graded.
    criteria = criteria_items(
        document.get("acceptance_criteria") or board_task["acceptance_criteria"]
    )
    # `Judge._prepare_auger_task` REPLACES the task's criteria with the ones the packet
    # adapter derives for itself (`engine/auger_packet.py`: `criteria = acceptance if
    # isinstance(acceptance, list) else [acceptance]`, over `board_task["acceptance_criteria"]`),
    # and the pipeline grades THAT list — not the Task's. So the board task handed to the
    # engine carries the same split (a list is a shape the adapter documents), and the graded
    # criteria and the recorded task criteria can never disagree again. In-memory only: the
    # packet FILE on disk is untouched, the criteria text is untouched, and the parity check
    # keeps comparing the document-level `acceptance_criteria` bytes exactly as before.
    if len(criteria) > 1:
        board_task = {**board_task, "acceptance_criteria": list(criteria)}
        packet["board_task"] = board_task  # the context copy the engine persists

    task = engine_tasks.Task(
        id=str(packet["board_id"]),
        title=str(request.get("title") or packet["board_id"]),
        criteria=criteria,
    )
    task.board_task = board_task  # type: ignore[attr-defined]
    task.auger_packet = packet  # type: ignore[attr-defined]
    if request.get("worker_summary"):
        task.worker_summary = request["worker_summary"]  # type: ignore[attr-defined]

    llm = LLMClient()
    # GuardManager loads the judged repo's own guard config from disk; None (the shape the
    # consumer's own tests drive) keeps this driver free of per-surface config plumbing.
    # A packet closeout's graded change set IS its tracked obligations (the adapter runs
    # them itself), so the guard defaults to the same scoped behaviour `judge --ephemeral`
    # documents instead of re-running the repo's whole gate on top of the packet tests;
    # pass grade_full_tree=true in the request to restore the whole-tree guard.
    judge = engine_judge.Judge(
        llm,
        repo_root,
        guard_config=None,
        scope="staged",
        grade_full_tree=bool(request.get("grade_full_tree", False)),
    )

    captured: dict[str, str] = {}

    def _collect(entry_dir: str) -> dict:
        captured["entry_dir"] = entry_dir
        return {
            "auger_judge_closeout": {
                "row": request.get("row"),
                "packet_path": request["packet_path"],
                "digest": request.get("digest"),
                "plan_digest": request.get("plan_digest"),
                "flow": "scripts/judge_packet_closeout.py (AUG-202)",
            }
        }

    result = judge.evaluate_task(task, skip_tier2=bool(request.get("skip_tier2")))
    commit = engine_persist.persist_evaluation(
        repo_root,
        task,
        result,
        extra={"auger_closeout": {"row": request.get("row")}},
        collect_evidence=_collect,
    )
    verdict_path = None
    record: dict[str, object] = {}
    if captured.get("entry_dir"):
        verdict_path = str(Path(captured["entry_dir"]) / "verdict.json")
        try:
            record = dict(json.loads(Path(verdict_path).read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            record = {}

    return {
        "task_id": str(result.task_id),
        "passed": bool(result.passed),
        "raw_passed": result.passed,
        "summary_tail": (result.summary or "")[-2000:],
        "tier2_skipped": bool(request.get("skip_tier2")),
        "run_id": Path(captured["entry_dir"]).name
        if captured.get("entry_dir")
        else None,
        "run_dir": captured.get("entry_dir"),
        "verdict_path": verdict_path,
        "history_commit": commit,
        "auger_evidence": (result.pipeline_result or {}).get("auger_packet"),
        "verdict_passed": record.get("passed") if record else None,
        "error": None,
    }


def _dispatch_judge(request: dict, args: argparse.Namespace) -> dict:
    """Run the judge leg in the GitReins venv's interpreter (its own dependency set)."""
    root = Path(args.gitreins_root or DEFAULT_GITREINS_ROOT).resolve()
    judge_python = args.judge_python or str(root / ".venv" / "bin" / "python")
    if not Path(judge_python).is_file():
        return {
            "error": f"no judge interpreter at {judge_python} — install the gitreins venv "
            "or pass --judge-python; the closeout refuses to fake a judge run",
            "run_id": None,
            "run_dir": None,
            "verdict_path": None,
            "passed": None,
        }
    request_fd = tempfile.NamedTemporaryFile(
        "w", suffix=".json", prefix="aug202-judge-", delete=False
    )
    json.dump(request, request_fd)
    request_fd.close()
    argv = [
        str(judge_python),
        str(Path(__file__).resolve()),
        "--run-judge",
        request_fd.name,
    ]
    done = _run(argv)
    if done.returncode != 0 or not (done.stdout or "").strip():
        return {
            "error": (
                f"the judge leg exited {done.returncode}: "
                f"{(done.stderr or done.stdout).strip()[:800]}"
            ),
            "run_id": None,
            "run_dir": None,
            "verdict_path": None,
            "passed": None,
        }
    # The engine narrates on the same stdout the response closes; the LAST JSON value on
    # that stream is this driver's record. Parse from the deepest line-start brace.
    lines = done.stdout.splitlines()
    for start in range(len(lines) - 1, -1, -1):
        if lines[start].lstrip() != "{":
            continue
        try:
            payload, _end = json.JSONDecoder().raw_decode("\n".join(lines[start:]))
            if isinstance(payload, dict) and "task_id" in payload:
                return dict(payload)
        except json.JSONDecodeError:
            continue
    return {
        "error": f"the judge leg printed no parseable response: {done.stdout[-800:]}",
        "run_id": None,
        "run_dir": None,
        "verdict_path": None,
        "passed": None,
    }


# ---------------------------------------------------------------- step 4: record
def build_note(summary: dict, judge: dict) -> str:
    verdict = "PASS" if judge.get("passed") else "FAIL"
    return (
        f"{NOTE_KEYWORD}: row={summary['row']} "
        f"run={judge.get('run_id') or 'none:judge-unavailable'} "
        f"verdict={verdict} "
        f"verdict_json={judge.get('verdict_path') or 'none:judge-unavailable'} "
        f"packet={summary['packet_path']} digest={summary['packet_digest']} "
        f"plan-digest={summary['plan_digest'] or 'none:none'}"
    )


def judge_from_record(args: argparse.Namespace) -> dict:
    """Reuse an EXISTING flow record's judge block (record idempotently, never re-judge)."""
    try:
        previous = json.loads(Path(args.from_record).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CloseoutRefused(
            "from-record-unreadable", f"{args.from_record}: {exc}"
        ) from None
    judge_record = dict(previous.get("judge") or {})
    if (
        not judge_record.get("run_id")
        or judge_record.get("run_id") == "none:judge-unavailable"
    ):
        raise CloseoutRefused(
            "from-record-incomplete",
            f"{args.from_record} carries no judge run id — nothing recorded, nothing re-judged",
        )
    judge_record["reused_from"] = str(args.from_record)
    return judge_record


def record_on_row(args: argparse.Namespace, note: str, row: str) -> dict:
    keyword = f"{NOTE_KEYWORD}: row={row}"
    if keyword in row_note(args, row):
        return {"recorded": False, "already_present": True, "note": note}
    _boardctl_read(args, ["update", row, "--note", note], "update", require_json=False)
    updated = row_note(args, row)
    if keyword not in updated:
        raise CloseoutRefused(
            "record-refused",
            f"the closeout note did not read back from {row} — the record path is unproven",
        )
    return {"recorded": True, "already_present": False, "note": note}


# ---------------------------------------------------------------- the flow
def closeout(args: argparse.Namespace) -> dict:
    record: dict = {"flow": "scripts/judge_packet_closeout.py", "row": args.row}
    if args.packet_file:
        packet_path = Path(args.packet_file).resolve()
        document = load_packet_file(packet_path)
        record["emitted"] = False
    else:
        packet_path, _emitted_digest = emit_packet(args)
        document = load_packet_file(packet_path)
        record["emitted"] = True
    packet = document.get("packet") or {}
    digests = packet.get("digests") or {}
    record["packet_path"] = str(packet_path)
    record["packet_digest"] = str(digests.get("packet") or document.get("digest") or "")
    record["plan_digest"] = str(digests.get("plan") or document.get("digest") or "")
    record["parity"] = parity_check(args, document)

    if args.skip_judge and not args.from_record:
        record["judge"] = {"skipped": True, "reason": "--skip-judge"}
        record["verdict"] = "skipped"
        return record

    if args.from_record:
        judge_record = judge_from_record(args)
    else:
        request = {
            "packet_path": str(packet_path),
            "row": args.row,
            "title": args.title,
            "repo_root": str(args.judge_repo_root or args.repo_root or Path.cwd()),
            "gitreins_root": args.gitreins_root,
            "worker_summary": args.worker_summary,
            "digest": record["packet_digest"],
            "plan_digest": record["plan_digest"],
            "skip_tier2": bool(args.skip_tier2),
        }
        judge_record = _dispatch_judge(request, args)
    record["judge"] = judge_record
    record["verdict"] = "PASS" if judge_record.get("passed") else "FAIL"

    note = build_note(record, judge_record)
    record["note"] = note
    if args.record:
        record["recorded"] = record_on_row(args, note, args.row)
    return record


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="The AUG-202 judge leg: packet -> parity -> real GitReins judge -> row record"
    )
    parser.add_argument("--spec-root", help="the spec root directory")
    parser.add_argument("--plan", help="the approved plan id")
    parser.add_argument(
        "--row", help="the canonical board row id (the approved packet row)"
    )
    parser.add_argument("--board", help="the canonical board dir")
    parser.add_argument("--ledger", help="the plan approval ledger directory")
    parser.add_argument(
        "--repo-root", help="the repository root the packet's test paths resolve in"
    )
    parser.add_argument(
        "--judge-repo-root",
        help=(
            "a DIFFERENT repository the judge grades in (defaults to --repo-root); used when "
            "the packet harness is wired in a scratch worktree of the same repo"
        ),
    )
    parser.add_argument("--auger", help="path to auger.py (default: this repo's)")
    parser.add_argument(
        "--boardctl", help="the boardctl binary (default: boardctl on PATH)"
    )
    parser.add_argument(
        "--gitreins-root",
        default=DEFAULT_GITREINS_ROOT,
        help=(
            "the GitReins checkout the engine is imported from "
            f"(default: {DEFAULT_GITREINS_ROOT})"
        ),
    )
    parser.add_argument(
        "--judge-python",
        help=(
            "the interpreter the judge leg runs under "
            "(default: <gitreins-root>/.venv/bin/python)"
        ),
    )
    parser.add_argument(
        "--worker-summary", help="the worker's summary, carried as untrusted context"
    )
    parser.add_argument("--title", help="the judged task title (default: the row id)")
    parser.add_argument(
        "--packet-file", help="an ALREADY emitted judge-packet document to use"
    )
    parser.add_argument("--skip-judge", action="store_true", help="emit + parity only")
    parser.add_argument(
        "--skip-tier2",
        action="store_true",
        help="run the judge with tier 2 skipped (tier-1/packet obligations only)",
    )
    parser.add_argument(
        "--record", action="store_true", help="append the closeout note to the row"
    )
    parser.add_argument(
        "--from-record",
        help=(
            "a previous flow record JSON whose judge block is reused (record WITHOUT "
            "re-judging; parity still holds)"
        ),
    )
    parser.add_argument("--out", help="write the record JSON here (atomic)")
    parser.add_argument(
        "--run-judge",
        metavar="REQUEST_JSON",
        help=argparse.SUPPRESS,  # subprocess judge mode
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.run_judge:
        request = dict(json.loads(Path(args.run_judge).read_text(encoding="utf-8")))
        print(json.dumps(run_judge(request), indent=2, ensure_ascii=False))
        return 0

    if not (
        args.packet_file or (args.spec_root and args.plan and args.row and args.board)
    ):
        print(
            json.dumps(
                {
                    "status": "refused",
                    "code": "usage",
                    "message": "name spec-root/plan/row/board, or pass --packet-file",
                }
            ),
            file=sys.stderr,
        )
        return REFUSAL_EXIT

    try:
        record = closeout(args)
    except CloseoutRefused as exc:
        refused = {
            "status": "refused",
            "code": exc.code,
            "message": str(exc),
            "row": args.row,
            "closeout": None,
        }
        print(json.dumps(refused, indent=2, ensure_ascii=False), file=sys.stderr)
        if args.out:
            _atomic_write(
                Path(args.out),
                json.dumps(refused, indent=2, sort_keys=True, ensure_ascii=False)
                + "\n",
            )
        return REFUSAL_EXIT

    judge_record = record.get("judge") or {}
    record["closeout"] = {
        "evidence_run_id": judge_record.get("run_id"),
        "verdict": record.get("verdict"),
        "verdict_path": judge_record.get("verdict_path"),
        "packet_path": record.get("packet_path"),
        "packet_digest": record.get("packet_digest"),
        "plan_digest": record.get("plan_digest"),
        "row": args.row,
    }
    if args.out:
        _atomic_write(
            Path(args.out),
            json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        )
    print(json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False))
    if args.skip_judge and not args.from_record:
        return 0
    if judge_record.get("run_id") is None:
        return UNEXPECTED_EXIT
    return 0 if record["verdict"] == "PASS" else FAIL_VERDICT_EXIT


if __name__ == "__main__":
    raise SystemExit(main())
