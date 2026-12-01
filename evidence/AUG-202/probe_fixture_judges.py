#!/usr/bin/env python3
"""AUG-202 live probe (AC3 misaligned + AC4 negative + the record path on a board copy).

Run from the worktree root AFTER the code commit:

  export DUCKBRAIN_URL=http://127.0.0.1:3000
  python3 evidence/AUG-202/probe_fixture_judges.py [--skip-judge-fixtures]

What it does, in order, and where the evidence lands:

  1. Builds a throwaway fixture (corpus + board + the REAL AUG-201 writer + a git repo
     whose obligation is one real pytest test) under $TMPDIR (prefix aug202-), runs
     the flow emit+parity, then runs the REAL GitReins judge WITHOUT any stub:
       - the MISALIGNED tree (the obligation's marker stops being a str) must FAIL
         at the packet stage naming the obligation; tier 2 is not invoked;
       - the CORRUPT packet (a spec block flipped to `stale` after emit) must
         degrade to a tier-1-only FAIL with the unresolved ids named.
     Neither fixture leg needs an LLM: both die at tier 1 by design.
  2. Copies each fixture run's verdict dir into evidence/AUG-202/runs/<name>/ so
     the foreman can read the committed verdict.json directly.
  3. Records the judge run on a BYTE-COPY of the real board (never the real board):
     `--packet-file <real packet> --record` against /tmp/aug202-board-copy, then
     reads the note back — proving the AC1 record path on the real row shape.

Exit 0 only if every arm held.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FLOW = REPO / "scripts" / "judge_packet_closeout.py"
WRITER = REPO / "scripts" / "bind_row_approval.py"
AUGER = REPO / "auger.py"
EVIDENCE = REPO / "evidence" / "AUG-202"
SCRATCH = Path(os.environ.get("AUG202_SCRATCH") or Path(tempfile.gettempdir()))
PREFIX = "aug202-probe-"

PLAN = "AUG-201-PLAN"
ROW = "AUG-201-APPROVAL"
OB_ID = "SG-JUDGE-VER-1"
BOARD_COPY = Path("/tmp/aug202-board-copy")


def sh(argv, cwd=None, env=None):
    done = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, env=env)
    if done.returncode != 0:
        raise SystemExit(
            f"probe: {' '.join(argv)} exited {done.returncode}\n{done.stdout}\n{done.stderr}"
        )
    return done.stdout


def git(repo, *args):
    sh(["git", *args], cwd=repo)


# ---------------------------------------------------------------- fixture (mirrors the tests)
def build_fixture(base: Path) -> tuple[Path, Path, Path]:
    root = base / "corpus"
    root.mkdir()
    (root / "loop.xml").write_text(
        '<spec xmlns="urn:auger:spec:1" id="SG-JUDGE" version="1.0.0" schema-version="1.0">\n'
        '  <requirement id="SG-JUDGE-SCOPE-1" kind="requirement" status="active" version="1.0.0"\n'
        '               applies-to="auger.spec.loop" verification="test" verifies="SG-JUDGE-VER-1">\n'
        "    The loop fixture keeps the marker string a plain str and nothing else.\n"
        "  </requirement>\n"
        '  <verification id="SG-JUDGE-VER-1" kind="verification" status="active" version="1.0.0"\n'
        '                applies-to="auger.spec.loop" method="test" type="test" runner="pytest"\n'
        '                path="tests/test_loop_fixture.py" selector="test_loop_obligation" />\n'
        '  <acceptance id="SG-JUDGE-AC-1" kind="acceptance" status="active" version="1.0.0"\n'
        '              applies-to="auger.spec.loop" verification="test" verifies="SG-JUDGE-SCOPE-1">\n'
        "    The loop fixture keeps the marker string a plain str and its obligation test green.\n"
        "  </acceptance>\n"
        '  <requirement id="SG-JUDGE-DECOY-1" kind="requirement" status="active" version="1.0.0"\n'
        '               verification="inspection">\n'
        "    A later wave owns the unrelated storage path this row must not touch.\n"
        "  </requirement>\n"
        '  <task id="SG-JUDGE-TASK" kind="task" status="active" version="1.0.0"\n'
        '        applies-to="auger.spec.loop" verification="test"\n'
        '        plan="SG-JUDGE-PLAN" plan-version="1.0.0"\n'
        '        in-scope="SG-JUDGE-SCOPE-1" acceptance="SG-JUDGE-AC-1" out-of-scope="SG-JUDGE-DECOY-1">\n'
        "    Keep the loop fixture marker; do not touch the excluded storage path.\n"
        '    <exclusion ref="SG-JUDGE-DECOY-1" reason="owned by the dispatch wave"/>\n'
        "  </task>\n"
        "</spec>\n",
        encoding="utf-8",
    )
    board = base / "board"
    sh(["boardctl", "init", "-C", str(board), "--project", "auger", "--namespace", "auger"])
    sh(
        [
            "boardctl", "-C", str(board), "create",
            "--id", "SG-JUDGE-ROW",
            "--title", "The spec-to-build judge leg",
            "--acceptance-criteria", "AC1: the packet carries the approved scope and its ledger decision.",
            "--reasoning", "the canonical loop row a bound packet is recorded onto",
        ]
    )
    repo = base / "repo"
    (repo / ".gitreins").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "conftest.py").write_text(
        '"""The fixture repo root on sys.path."""\n', encoding="utf-8"
    )
    (repo / "loop_fixture.py").write_text(
        'MARKER = "aligned"\n', encoding="utf-8"
    )
    (repo / "tests" / "test_loop_fixture.py").write_text(
        "def test_loop_obligation():\n    import loop_fixture\n\n    assert isinstance(loop_fixture.MARKER, str)\n",
        encoding="utf-8",
    )
    (repo / ".gitreins" / "config.yaml").write_text(
        f"guards:\n  test_command: {sys.executable} -m pytest -q\n  test_timeout: 300\n"
        "history:\n  storage: git\n",
        encoding="utf-8",
    )
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "auger-spec-loop@example.invalid")
    git(repo, "config", "user.name", "Auger spec loop")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "fixture: the aligned loop")
    ledger = base / "ledger"
    binding = json.loads(
        sh(
            [
                sys.executable, str(WRITER),
                "--spec-root", str(root),
                "--task", "SG-JUDGE-TASK",
                "--plan", "SG-JUDGE-PLAN",
                "--board", str(board),
                "--ledger", str(ledger),
                "--canonical-row", "SG-JUDGE-ROW",
                "--approver", "spec-loop-owner",
            ]
        )
    )
    return board, repo, ledger, binding


def flow(base: Path, repo: Path, extra: list[str]) -> subprocess.CompletedProcess:
    argv = [
        sys.executable, str(FLOW),
        "--spec-root", str(base / "corpus"),
        "--plan", "SG-JUDGE-PLAN",
        "--row", "SG-JUDGE-TASK",
        "--board", str(base / "board"),
        "--ledger", str(base / "ledger"),
        "--repo-root", str(repo),
        "--gitreins-root", "/home/kara/gitreins",
        *extra,
    ]
    return subprocess.run(argv, capture_output=True, text=True)


def copy_run(repo: Path, run_dir_name: str, name: str) -> Path:
    date = max(p.name for p in (repo / ".gitreins" / "history").iterdir() if p.is_dir())
    source = repo / ".gitreins" / "history" / date / run_dir_name
    dest = EVIDENCE / "runs" / name
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for item in source.iterdir():
        shutil.copy2(item, dest / item.name)
    for child in (dest).iterdir():
        if child.is_file():
            pass
    # carry any subdirectories the evidence manifest created
    for item in source.iterdir():
        if item.is_dir():
            shutil.copytree(item, dest / item.name, dirs_exist_ok=True)
    return dest


def main() -> int:  # noqa: PLR0915 - a probe, one linear narrative
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    transcript: list[str] = []

    def say(text: str) -> None:
        transcript.append(text)
        print(text)

    base = Path(tempfile.mkdtemp(prefix=PREFIX, dir=SCRATCH))
    board, repo, ledger, binding = build_fixture(base)
    say(f"fixture: {base}")
    say(f"writer binding: packet_digest={binding['digest']} plan_digest={binding['plan_digest']}")

    # ---- arm 1: the MISALIGNED diff. Real judge, no stub, no skip.
    (repo / "loop_fixture.py").write_text('MARKER = 42\n', encoding="utf-8")
    git(repo, "add", "loop_fixture.py")
    git(repo, "commit", "-qm", "probe: a deliberately misaligned worker diff")
    done = flow(base, repo, [])
    record = json.loads(done.stdout) if done.stdout.strip() else {}
    say("")
    say(f"== arm 1 (misaligned) exit={done.returncode} ==")
    judge = record.get("judge") or {}
    verdict_path = Path(judge["verdict_path"])
    verdict = json.loads(verdict_path.read_text(encoding="utf-8"))
    passed = verdict.get("passed")
    named = OB_ID in json.dumps(verdict.get("stages", {}).get("auger_packet", {}))
    evidence = record.get("judge", {}).get("auger_evidence") or {}
    say(f"verdict passed={passed} (expect False)")
    say(f"obligation {OB_ID} named on the verdict: {named}")
    say(f"auger evidence: test_results={json.dumps(evidence.get('test_results'), ensure_ascii=False)}")
    say(f"run_id={judge.get('run_id')} verdict_path={verdict_path}")
    dest = copy_run(repo, judge["run_id"], "misaligned-fixture")
    sh(["git", "add", "--", str(dest.relative_to(REPO))], cwd=REPO)
    misaligned_ok = done.returncode == 3 and passed is False and named

    # ---- arm 2: the CORRUPT packet (spec block stale AFTER emit).
    document = json.loads(
        (ledger / "judge-packets" / "SG-JUDGE-PLAN-SG-JUDGE-TASK.json").read_text(encoding="utf-8")
    )
    (repo / "loop_fixture.py").write_text('MARKER = "aligned"\n', encoding="utf-8")
    git(repo, "add", "loop_fixture.py")
    git(repo, "commit", "-qm", "probe: the control diff (aligned)")
    document["packet"]["spec_blocks"][0]["status"] = "stale"
    corrupt = base / "corrupted.json"
    corrupt.write_text(json.dumps(document), encoding="utf-8")
    done = flow(base, repo, ["--packet-file", str(corrupt)])
    record = json.loads(done.stdout) if done.stdout.strip() else {}
    say("")
    say(f"== arm 2 (corrupt packet, tier-2 allowed) exit={done.returncode} ==")
    judge = record.get("judge") or {}
    verdict_path = Path(judge["verdict_path"])
    verdict = json.loads(verdict_path.read_text(encoding="utf-8"))
    passed = verdict.get("passed")
    stages = verdict.get("stages", {})
    degraded = "auger_packet" in stages and "tier2" not in stages
    unresolved = stages.get("auger_packet", {}).get("summary", "")
    say(f"verdict passed={passed} (expect False)")
    say(f"tier1-only degradation (auger_packet stage present, no tier2): {degraded}")
    say(f"stage summary: {unresolved}")
    say(f"run_id={judge.get('run_id')} verdict_path={verdict_path}")
    dest = copy_run(repo, judge["run_id"], "negative-corrupt")
    sh(["git", "add", "--", str(dest.relative_to(REPO))], cwd=REPO)
    corrupt_ok = done.returncode == 3 and passed is False and degraded

    # ---- arm 3: the record path on a BYTE-COPY of the real board (uses the REAL AC5 run).
    if BOARD_COPY.exists():
        shutil.rmtree(BOARD_COPY)
    BOARD_COPY.mkdir(parents=True)
    for item in (REPO / ".coding-hermes" / "board").iterdir():
        if item.is_file():
            shutil.copy2(item, BOARD_COPY / item.name)
    real_packet = REPO / "specs" / ".auger" / "judge-packets" / f"{PLAN}-{ROW}.json"
    real_record = EVIDENCE / "01-aug-201-approval-closeout.json"
    if not real_record.is_file():
        raise SystemExit(
            f"probe: {real_record} missing — run the AC5 real closeout BEFORE this probe"
        )
    argv = [
        sys.executable, str(FLOW),
        "--spec-root", "specs",
        "--plan", PLAN,
        "--row", ROW,
        "--board", str(BOARD_COPY),
        "--ledger", "specs/.auger",
        "--repo-root", str(REPO),
        "--packet-file", str(real_packet),
        "--skip-judge",
        "--from-record", str(real_record),
        "--record",
    ]
    done = subprocess.run(argv, capture_output=True, text=True)
    say("")
    say(f"== arm 3 (record on the REAL-board copy, --skip-judge) exit={done.returncode} ==")
    say(done.stdout.strip() or done.stderr.strip())
    note_read = subprocess.run(
        ["boardctl", "-C", str(BOARD_COPY), "show", ROW], capture_output=True, text=True
    ).stdout
    read_back = json.loads(note_read) if note_read.strip() else {}
    recorded = "auger-judge-closeout: row=AUG-201-APPROVAL" in str(read_back.get("foreman_note") or "")
    say(f"note read back on the copy: {recorded}")
    say(f"copy note: {(read_back.get('foreman_note') or '')[:400]}")
    record_ok = recorded

    say("")
    say(f"ARMS: misaligned={misaligned_ok} negative={corrupt_ok} record={record_ok}")

    (EVIDENCE / "02-probe-fixture-judges.txt").write_text(
        "\n".join(transcript) + "\n", encoding="utf-8"
    )
    sh(["git", "add", "evidence/AUG-202/02-probe-fixture-judges.txt"], cwd=REPO)
    if not (misaligned_ok and corrupt_ok and record_ok):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
