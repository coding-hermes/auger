"""AUG-204: full coding-hermes-director corpus coverage, dedupe and battery.

The row upgrades the AUG-176 distilled subset (22 documents) to the FULL canonical
tree: every one of the 648 canonical .md paths is accounted by
corpora/coding-hermes-director/coverage-manifest.json in exactly one class:

  first-class            spec-bearing source (build-spec, contracts, review, sections,
                         DESIGN.md) — rendered as its own XML document
  handbook-unique        handbook file whose normalized content matches no canonical
                         render — unique normative content, rendered ONCE
  duplicate-of-canonical handbook file whose normalized content equals a canonical
                         first-class source — provenance pointers, NO render of its own
  duplicate-of-handbook  handbook file whose normalized content equals ANOTHER
                         handbook file's render — pointer to that render, NO own render
  audit-provenance       audit transcript — provenance/attachment record, no render

Test legs (mirroring tests/test_spec_ingest.py's convention):
  * PORTABLE — reads only committed artifacts; runs on any host, CI included.
  * HOST — enumerates the canonical source tree (AUGER_CHD_SOURCE_ROOT override, or the
    row's /home/kara/specs/coding-hermes-director); a missing source root is a NAMED
    skip, never a vacuous pass.

AC3's battery wrapper (scripts/auger-chd-battery.sh) is tested as a CONTRACT:
exists/executable, fails closed on a missing/empty corpus fixture and without the
live substrate, passes --check (hermetic battery-readiness) on the real corpus, and
its PASS verdict boundary is unit-pinned — the full-corpus hit rate must not regress
below the AUG-176 distilled baseline (7/12, evidence/AUG-176/06-recall-battery.md)
with every query measured and zero register failures. The live register+run itself
stays the manual verification (evidence/AUG-204/), because a full-corpus register is
a ~30-minute live-substrate operation that must not run inside the gate.

AUG-204 measured why the first full-corpus reading was unstable: the corpus renders one
normative section into several documents (7314 blocks hold 2668 distinct texts; the
worst section repeats 192 times), so a top-5 counted per KEY ranked copies of a section
as separate competitors and buried a target under its own text. The battery therefore
measures a dedupe-first rank (`dedupe: content`): one entry per distinct text, and a hit
is decided by the TARGET'S CONTENT, which is what "the corpus can answer this" means.
The verdict refuses a report without that accounting, so the measurement cannot silently
revert to counting duplicates.
"""

from __future__ import annotations

import importlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

PROJECT = "coding-hermes-director"
EXPECTED_TOTAL = 648
EXPECTED_AUDIT = 47
#: AC2's ceiling: fewer than one render per handbook file must exist.
HANDBOOK_DOC_LIMIT = 490
#: The committed AUG-176 distilled battery measured 7/12 for this project.
BASELINE_HITS = 7
BASELINE_QUERIES = 12
CLASSES = {
    "first-class",
    "handbook-unique",
    "duplicate-of-canonical",
    "duplicate-of-handbook",
    "audit-provenance",
}
#: Entries of these classes carry an XML render pointer of their own.
RENDER_CLASSES = {"first-class", "handbook-unique"}
#: Entries of these classes are duplicates: pointer, never their own render.
DUPLICATE_CLASSES = {"duplicate-of-canonical", "duplicate-of-handbook"}

ingest = importlib.import_module("ingest_markdown_specs")
recall_battery = importlib.import_module("recall_battery")

BATTERY_SCRIPT = REPO_ROOT / "scripts" / "auger-chd-battery.sh"


def _preflight():
    return importlib.import_module("auger_chd_battery")


def _corpora_root() -> Path:
    return Path(os.environ.get("AUGER_CORPORA_ROOT", str(REPO_ROOT / "corpora")))


def _chd_corpus() -> Path:
    return _corpora_root() / PROJECT


def _coverage_manifest() -> dict:
    path = _chd_corpus() / "coverage-manifest.json"
    if not path.exists():
        pytest.fail(
            f"{path} missing — the AUG-204 full-tree conversion has not been "
            "generated (scripts/ingest_markdown_specs.py coding-hermes-director)"
        )
    return json.loads(path.read_text(encoding="utf-8"))


def _source_root() -> Path:
    return Path(
        os.environ.get(
            "AUGER_CHD_SOURCE_ROOT", "/home/kara/specs/coding-hermes-director"
        )
    )


def _source_root_skip_reason(
    source_root: Path, status: str, error: OSError | None = None
) -> str:
    detail = f" ({type(error).__name__}: {error})" if error is not None else ""
    availability = "not readable" if status == "UNREADABLE" else "not available"
    return (
        f"SOURCE ROOT {status}: canonical source root for {PROJECT} at "
        f"{source_root} is {availability} on this host{detail}; the portable "
        "digest leg (test_shipped_block_digests_match_manifest) covered corpus "
        "integrity here"
    )


def _unavailable_source_root_reason(source_root: Path) -> str:
    """Distinguish a denied root probe from a genuinely absent source tree."""
    try:
        mode = source_root.stat().st_mode
    except (FileNotFoundError, NotADirectoryError):
        return _source_root_skip_reason(source_root, "MISSING")
    except OSError as exc:
        return _source_root_skip_reason(source_root, "UNREADABLE", exc)
    if not stat.S_ISDIR(mode):
        return _source_root_skip_reason(source_root, "MISSING")
    return ""


def _script_env(extra: dict[str, str] | None = None, strip_substrate=False) -> dict:
    """Env for driving the battery script: pin python3 to THIS suite interpreter."""
    env = dict(os.environ)
    if strip_substrate:
        env.pop("DUCKBRAIN_URL", None)
        env.pop("DUCKBRAIN_API_KEY", None)
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    env.pop("AUGER_CORPORA_ROOT", None)  # default: this repo's corpora
    if extra:
        env.update(extra)
    return env


def _run_battery(args: list[str], env: dict, timeout: int = 120):
    return subprocess.run(
        ["bash", str(BATTERY_SCRIPT), *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


# ---------------------------------------------------------------- coverage (AC1)


def test_gate_pytest_arm_names_this_file():
    gate = (REPO_ROOT / "tests" / "gate.sh").read_text(encoding="utf-8")
    assert "tests/test_chd_full_corpus.py" in gate, (
        "the gate's pytest arm does not name tests/test_chd_full_corpus.py — "
        "an unnamed file is unenforced (AUG-204 AC4)"
    )


def test_coverage_manifest_accounts_for_every_canonical_path():
    """PORTABLE: entries == 648, totals reconcile, class vocabulary closed."""
    manifest = _coverage_manifest()
    entries = manifest["entries"]
    assert len(entries) == EXPECTED_TOTAL, (
        f"coverage manifest holds {len(entries)} entries, expected {EXPECTED_TOTAL}"
    )
    paths = [e["path"] for e in entries]
    assert len(set(paths)) == len(paths), "duplicate paths in the coverage manifest"
    for entry in entries:
        assert entry["class"] in CLASSES, entry
    totals = manifest["totals"]
    assert totals["total"] == EXPECTED_TOTAL
    per_class = {c: 0 for c in CLASSES}
    for entry in entries:
        per_class[entry["class"]] += 1
    for name, count in per_class.items():
        assert totals[name] == count, f"totals[{name}]={totals[name]} counted {count}"
    assert sum(per_class.values()) == EXPECTED_TOTAL


def test_every_render_pointer_resolves_and_duplicates_point_only():
    """PORTABLE (AC1): zero dangling pointers; non-duplicates render, duplicates point."""
    manifest = _coverage_manifest()
    corpus = _chd_corpus()
    by_path = {e["path"]: e for e in manifest["entries"]}
    for entry in manifest["entries"]:
        cls = entry["class"]
        if cls in RENDER_CLASSES:
            render = entry["render"]
            assert (corpus / render).is_file(), (
                f"{entry['path']}: dangling render {render}"
            )
        elif cls in DUPLICATE_CLASSES:
            assert "render" not in entry, (
                f"{entry['path']}: a duplicate must never carry its own render"
            )
            canonical_render = entry["canonical_render"]
            assert (corpus / canonical_render).is_file(), (
                f"{entry['path']}: dangling canonical_render {canonical_render}"
            )
            canonical = by_path.get(entry["canonical_source"])
            assert canonical is not None, (
                f"{entry['path']}: canonical_source {entry['canonical_source']} is not "
                "accounted by the manifest itself"
            )
            assert canonical.get("render") == canonical_render, (
                f"{entry['path']}: canonical_render does not match the canonical entry"
            )
            assert entry["sha256"] == canonical["sha256"], (
                f"{entry['path']}: duplicate content hash differs from its canonical "
                "source — the dedupe pointer is not content-true"
            )
        else:  # audit-provenance
            assert "render" not in entry, entry["path"]
            record = entry["record"]
            assert record.get("sha256") and record.get("bytes"), entry["path"]
    audit = [e for e in manifest["entries"] if e["class"] == "audit-provenance"]
    assert len(audit) == EXPECTED_AUDIT, (
        f"{len(audit)} audit-provenance records, expected {EXPECTED_AUDIT}"
    )


def test_non_audit_non_duplicate_paths_all_render():
    """PORTABLE (AC1): every non-duplicate canonical md carries an XML render pointer."""
    manifest = _coverage_manifest()
    for entry in manifest["entries"]:
        if entry["class"] in {"first-class", "handbook-unique"}:
            assert entry.get("render"), f"{entry['path']} has no render pointer"


# ---------------------------------------------------------------- dedupe (AC2)


def test_handbook_renders_held_below_490():
    """PORTABLE (AC2): handbook-derived XML documents < 490, counted two ways."""
    manifest = _coverage_manifest()
    totals = manifest["totals"]
    assert totals["handbook-unique"] < HANDBOOK_DOC_LIMIT, (
        f"{totals['handbook-unique']} handbook-derived renders violates AC2's "
        f"< {HANDBOOK_DOC_LIMIT} ceiling — the dedupe regressed"
    )
    handbook_dir = _chd_corpus() / "handbook"
    on_disk = len(list(handbook_dir.rglob("*.xml"))) if handbook_dir.is_dir() else 0
    assert on_disk == totals["handbook-unique"], (
        f"{on_disk} handbook renders on disk vs {totals['handbook-unique']} in the "
        "coverage manifest"
    )
    from_manifest = sum(
        1
        for e in manifest["entries"]
        if e["class"] == "handbook-unique" and e["path"].startswith("handbook/")
    )
    assert from_manifest == totals["handbook-unique"]


def test_dedupe_counts_reconcile_per_handbook_path():
    """PORTABLE (AC2): every handbook path is unique-render, canonical-dupe or sibling-dupe."""
    manifest = _coverage_manifest()
    handbook = [e for e in manifest["entries"] if e["path"].startswith("handbook/")]
    assert len(handbook) == 490, (
        f"{len(handbook)} handbook paths accounted, expected 490"
    )
    for entry in handbook:
        if entry["class"] == "duplicate-of-canonical":
            assert entry["canonical_source"].startswith("handbook/") is False
        if entry["class"] == "duplicate-of-handbook":
            assert entry["canonical_source"].startswith("handbook/"), entry["path"]


# ---------------------------------------------------------------- corpus (AC5)


def test_full_corpus_validates_and_checks():
    """PORTABLE (AC5): the whole committed corpus passes both verbs."""
    from test_spec_ingest import _run_auger

    corpus = _chd_corpus()
    if not (corpus / "manifest.json").exists():
        pytest.fail(
            f"{corpus}/manifest.json missing — full corpus not generated (AUG-204)"
        )
    for verb in ("validate", "check"):
        run = _run_auger("spec", verb, str(corpus))
        assert run.returncode == 0, (
            f"spec {verb} corpora/{PROJECT} rc={run.returncode}:\n{run.stderr}"
        )


# ---------------------------------------------------------------- determinism


def test_reingest_is_byte_identical():
    """HOST: re-running the converter over the same sources reproduces the corpus."""
    source_root = _source_root()
    reason = _unavailable_source_root_reason(source_root)
    if reason:
        pytest.skip(reason)
    config = ingest.PROJECTS[PROJECT].get("full_tree")
    if config is None:
        pytest.fail(
            "ingest_markdown_specs.PROJECTS['coding-hermes-director'] has no "
            "'full_tree' configuration — AUG-204's converter extension is missing"
        )
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "corpus"
        ingest.convert_project(PROJECT, out)
        committed = _chd_corpus()

        # Compare the converter's OUTPUTS only: rendered documents plus the two
        # manifests. Companion documentation (COVERAGE.md) is authored, not
        # generated, so it must not enter the byte-identity contract.
        def corpus_outputs(root: Path) -> list[str]:
            return sorted(
                p.relative_to(root).as_posix()
                for p in root.rglob("*")
                if p.is_file()
                and (
                    p.suffix == ".xml"
                    or p.name in ("manifest.json", "coverage-manifest.json")
                )
            )

        committed_files = corpus_outputs(committed)
        regenerated = corpus_outputs(out)
        assert committed_files == regenerated, (
            "re-ingest produced a different file set than the committed corpus"
        )
        for rel in committed_files:
            assert (committed / rel).read_bytes() == (out / rel).read_bytes(), (
                f"{rel} is not byte-identical across re-ingest"
            )


def test_canonical_md_enumeration_matches_manifest():
    """HOST (AC1): zero unaccounted paths, proven by enumerating the source tree."""
    source_root = _source_root()
    reason = _unavailable_source_root_reason(source_root)
    if reason:
        pytest.skip(reason)
    manifest = _coverage_manifest()
    accounted = {e["path"] for e in manifest["entries"]}
    canonical = {
        p.relative_to(source_root).as_posix()
        for p in source_root.rglob("*.md")
        if p.is_file()
    }
    assert len(canonical) == EXPECTED_TOTAL, (
        f"source tree holds {len(canonical)} canonical .md paths, expected "
        f"{EXPECTED_TOTAL} — the row's measured set changed"
    )
    assert canonical == accounted, (
        f"unaccounted paths: {sorted(canonical - accounted)[:5]}...; "
        f"phantom paths: {sorted(accounted - canonical)[:5]}..."
    )


@pytest.mark.parametrize(
    "host_test",
    (test_reingest_is_byte_identical, test_canonical_md_enumeration_matches_manifest),
)
def test_unreadable_source_root_is_a_typed_skip(host_test, monkeypatch):
    """QA-AUGER-19: a denied root probe skips; it never errors or claims absence."""
    source_root = _source_root()
    original_stat = Path.stat

    def denied_stat(path, *args, **kwargs):
        if path == source_root:
            raise PermissionError(13, "Permission denied", str(path))
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", denied_stat)
    with pytest.raises(pytest.skip.Exception) as raised:
        host_test()

    reason = str(raised.value)
    assert "SOURCE ROOT UNREADABLE" in reason, reason
    assert PROJECT in reason, reason
    assert str(source_root) in reason, reason
    assert "portable digest" in reason, reason
    assert "SOURCE ROOT MISSING" not in reason, reason


def test_missing_chd_source_root_has_a_distinct_skip(tmp_path, monkeypatch):
    source_root = tmp_path / "missing-chd"
    monkeypatch.setenv("AUGER_CHD_SOURCE_ROOT", str(source_root))
    with pytest.raises(pytest.skip.Exception) as raised:
        test_reingest_is_byte_identical()
    reason = str(raised.value)
    assert "SOURCE ROOT MISSING" in reason, reason
    assert PROJECT in reason and str(source_root) in reason, reason
    assert "portable digest" in reason and "UNREADABLE" not in reason, reason


# ---------------------------------------------------------------- battery (AC3)


def test_battery_script_exists_and_parses():
    assert BATTERY_SCRIPT.is_file(), f"{BATTERY_SCRIPT} missing (AUG-204 AC3)"
    assert os.access(BATTERY_SCRIPT, os.X_OK), f"{BATTERY_SCRIPT} is not executable"
    parse = subprocess.run(
        ["bash", "-n", str(BATTERY_SCRIPT)], capture_output=True, text=True
    )
    assert parse.returncode == 0, parse.stderr


def test_battery_wraps_the_aug176_battery():
    text = BATTERY_SCRIPT.read_text(encoding="utf-8")
    assert "recall_battery.py" in text, (
        "wrapper does not drive scripts/recall_battery.py"
    )
    assert PROJECT in text, "wrapper does not name the coding-hermes-director project"


def test_battery_refuses_missing_corpus_fixture(tmp_path):
    """Missing/empty corpus fixture: both modes fail closed with a named reason."""
    empty = tmp_path / "corpora"
    empty.mkdir()
    env = _script_env({"AUGER_CORPORA_ROOT": str(empty)}, strip_substrate=True)
    for args in (["--check"], []):
        run = _run_battery(args, env)
        assert run.returncode != 0, f"{args or ['run']}: empty corpus must fail"
        assert "manifest" in (run.stdout + run.stderr).lower(), (
            f"{args or ['run']}: refusal must name the missing corpus manifest"
        )


def test_battery_check_passes_on_real_corpus():
    env = _script_env(strip_substrate=True)
    run = _run_battery(["--check"], env, timeout=300)
    assert run.returncode == 0, (
        f"--check refused the real corpus:\n{run.stdout}\n{run.stderr}"
    )
    assert "block" in run.stdout, "--check must print the corpus document/block counts"


def test_battery_run_fails_closed_without_substrate():
    env = _script_env(strip_substrate=True)
    run = _run_battery([], env, timeout=120)
    assert run.returncode != 0, "run mode without DUCKBRAIN_URL must fail closed"
    combined = run.stdout + run.stderr
    assert "DUCKBRAIN_URL" in combined, combined


def test_battery_verdict_boundary(tmp_path):
    """PASS boundary unit-pinned: 7/12 passes, 6/12 fails; unmeasured queries fail."""

    def report(hits: int, queries: int = BASELINE_QUERIES) -> str:
        rows = [
            {
                "query": f"q{i}",
                "target": f"T{i}",
                "hit": i < hits,
                "rank": 1 if i < hits else None,
                "distinct_in_window": 5,
                "top5": [],
            }
            for i in range(queries)
        ]
        return json.dumps(
            [
                {
                    "project": PROJECT,
                    "queries": queries,
                    "hits": hits,
                    "hit_rate": hits / queries if queries else 0.0,
                    # AUG-204: the verdict refuses a report that is not dedupe-first, and
                    # scores the full-coverage keyword leg (primary) while recording the
                    # hybrid leg.
                    "legs": ["keyword", "hybrid"],
                    "primary_leg": "keyword",
                    "leg_hits": {"keyword": hits, "hybrid": hits},
                    "dedupe": "content",
                    "rows": rows,
                }
            ]
        )

    clean_log = tmp_path / "run.log"
    clean_log.write_text("all good\n", encoding="utf-8")
    reg_ok = tmp_path / "reg.json"
    reg_ok.write_text(
        json.dumps(
            {"project": PROJECT, "blocks": 1, "rows_written": 1, "failed_rows": []}
        ),
        encoding="utf-8",
    )

    def verdict(hits: int, queries: int = BASELINE_QUERIES, log: Path = clean_log):
        rpt = tmp_path / "report.json"
        rpt.write_text(report(hits, queries), encoding="utf-8")
        return subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "auger_chd_battery.py"),
                "--verdict",
                str(rpt),
                "--register-report",
                str(reg_ok),
                "--run-log",
                str(log),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )

    assert verdict(BASELINE_QUERIES).returncode == 0, "12/12 must PASS"
    assert verdict(BASELINE_HITS).returncode == 0, (
        "7/12 (the AUG-176 baseline) must PASS"
    )
    assert verdict(BASELINE_HITS - 1).returncode != 0, "6/12 must FAIL the baseline"
    assert verdict(BASELINE_HITS, queries=BASELINE_QUERIES - 1).returncode != 0, (
        "a run that measured fewer queries must FAIL"
    )

    flaky_log = tmp_path / "flaky.log"
    flaky_log.write_text(
        "query FAILED after retries: 'x': transport: timed out\n", encoding="utf-8"
    )
    assert verdict(BASELINE_QUERIES, log=flaky_log).returncode != 0, (
        "an unmeasured (transport-failed) query must FAIL even at 12/12 reported"
    )

    reg_bad = tmp_path / "reg-bad.json"
    reg_bad.write_text(
        json.dumps(
            {"project": PROJECT, "blocks": 2, "rows_written": 1, "failed_rows": ["K"]}
        ),
        encoding="utf-8",
    )
    rpt = tmp_path / "report.json"
    rpt.write_text(report(BASELINE_QUERIES), encoding="utf-8")
    run = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "auger_chd_battery.py"),
            "--verdict",
            str(rpt),
            "--register-report",
            str(reg_bad),
            "--run-log",
            str(clean_log),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert run.returncode != 0, "register failed_rows must FAIL the verdict"


# ------------------------------------------------- dedupe-first rank (AUG-204)


SECTION_TEXT = (
    "### 6.4 The SEND state machine (complete)\n"
    "**Plain-prose operation.** The sender enters SENT on dispatch and only leaves it\n"
    "on an ACK or a terminal failure."
)
TWIN_A = "CHD-HANDBOOK-CHD32-BU-F300EE-6-4-THE-SEND-STATE-MACHINE-COM-S034"
TWIN_B = "CHD-BUILD-SPEC-INTEGR-C91D19-6-4-THE-SEND-STATE-MACHINE-COM-S034"
TARGET = "CHD-VOL-C-TOOLS-MESSAGING-AD-6-4-THE-SEND-STATE-MACHINE-COM-S034"


def _row(key: str, text: str) -> dict:
    return {
        "key": f"/auger/AUG176-{PROJECT}/{key}",
        "content": text,
        "embedding_text": text,
    }


def test_dedupe_first_rank_counts_a_section_once_and_matches_its_content():
    """The corpus renders one section into several documents; copies are not competitors."""
    hits = [
        _row(TWIN_A, SECTION_TEXT),
        _row(TWIN_B, SECTION_TEXT.replace("\n", "  ")),  # same text, re-wrapped
        _row(TARGET, SECTION_TEXT),  # the target's own copy
        _row("CHD-OTHER-1-1-SOMETHING-ELSE-S001", "a genuinely different section"),
    ]
    # key-counting (AUG-176 accounting) would call the target rank 3 ...
    assert recall_battery._rank(hits, TARGET) == 3
    # ... while the dedupe-first accounting sees ONE copy of the section at rank 1
    assert recall_battery._distinct_contents(hits) == [
        TWIN_A,
        "CHD-OTHER-1-1-SOMETHING-ELSE-S001",
    ]
    wanted = {" ".join(SECTION_TEXT.split())}
    assert recall_battery._rank_deduped(hits, TARGET, wanted) == 1
    # a hit is attributed to the TARGET's content even when a twin's key represents it
    assert recall_battery._rank_deduped(hits, TARGET, wanted) <= 5


def test_dedupe_first_rank_is_not_fooled_by_a_textless_row():
    """Rows without content keep their key identity — they must not collapse into one."""
    hits = [
        {"key": f"/auger/AUG176-{PROJECT}/A-S001"},
        {"key": f"/auger/AUG176-{PROJECT}/B-S002"},
        {"key": f"/auger/AUG176-{PROJECT}/C-S003"},
    ]
    assert recall_battery._distinct_contents(hits) == ["A-S001", "B-S002", "C-S003"]
    assert recall_battery._rank_deduped(hits, "C-S003") == 3


def test_dedupe_first_rank_still_attributes_part_rows():
    """An oversized block's PART row is the same block (AUG-176 AC3 round-trip)."""
    hits = [
        _row("CHD-HUGE-S001-P01", "part one"),
        _row("CHD-HUGE-S001-P02", "part two"),
    ]
    assert recall_battery._rank_deduped(hits, "CHD-HUGE-S001") == 1


def test_row_texts_splits_only_oversized_blocks():
    small = "### 1.1 Agent\nA hierarchy participant."
    assert recall_battery.row_texts(small) == [small]
    assert recall_battery.row_texts("   \n  ") == []
    big = "\n".join(f"line {i} " + "x" * 80 for i in range(400))
    parts = recall_battery.row_texts(big)
    assert len(parts) > 1, "an oversized block must split into bounded PART rows"
    assert all(len(p) <= recall_battery.ROW_CHAR_BUDGET for p in parts)
    assert "".join(parts).replace(" ", "").startswith("line0")


def test_battery_check_reports_the_dedupe_first_ratio():
    env = _script_env(strip_substrate=True)
    run = _run_battery(["--check"], env, timeout=300)
    assert run.returncode == 0, f"{run.stdout}\n{run.stderr}"
    assert "distinct block texts:" in run.stdout, (
        "--check must report how many blocks are distinct content, because that ratio "
        "is what the dedupe-first rank competes on"
    )


def test_verdict_refuses_a_key_counted_report(tmp_path):
    """A report without `dedupe: content` measured copies as competitors — it cannot pass."""
    rows = [
        {
            "query": f"q{i}",
            "target": f"T{i}",
            "hit": True,
            "rank": 1,
            "distinct_in_window": 5,
            "top5": [],
        }
        for i in range(BASELINE_QUERIES)
    ]
    report = tmp_path / "key-counted.json"
    report.write_text(
        json.dumps(
            [
                {
                    "project": PROJECT,
                    "queries": BASELINE_QUERIES,
                    "hits": BASELINE_QUERIES,
                    "hit_rate": 1.0,
                    "rows": rows,
                }
            ]
        ),
        encoding="utf-8",
    )
    log = tmp_path / "clean.log"
    log.write_text("all good\n", encoding="utf-8")
    run = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "auger_chd_battery.py"),
            "--verdict",
            str(report),
            "--run-log",
            str(log),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert run.returncode != 0, (
        "a per-key (non-dedupe-first) report must FAIL the verdict"
    )
    assert "dedupe" in (run.stdout + run.stderr).lower()


def test_verdict_refuses_a_hybrid_scored_report(tmp_path):
    """The hybrid surface cannot see a 7490-key corpus — scoring it cannot pass."""
    rows = [
        {
            "query": f"q{i}",
            "target": f"T{i}",
            "hit": True,
            "rank": 1,
            "distinct_in_window": 5,
            "top5": [],
        }
        for i in range(BASELINE_QUERIES)
    ]
    report = tmp_path / "hybrid-scored.json"
    report.write_text(
        json.dumps(
            [
                {
                    "project": PROJECT,
                    "queries": BASELINE_QUERIES,
                    "hits": BASELINE_QUERIES,
                    "hit_rate": 1.0,
                    "legs": ["hybrid"],
                    "primary_leg": "hybrid",
                    "leg_hits": {"hybrid": BASELINE_QUERIES},
                    "dedupe": "content",
                    "rows": rows,
                }
            ]
        ),
        encoding="utf-8",
    )
    log = tmp_path / "clean.log"
    log.write_text("all good\n", encoding="utf-8")
    run = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "auger_chd_battery.py"),
            "--verdict",
            str(report),
            "--run-log",
            str(log),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert run.returncode != 0, "a hybrid-scored report must FAIL the verdict"
    assert "keyword" in (run.stdout + run.stderr).lower()


def test_battery_wrapper_asks_for_both_legs():
    """The wrapper must score the full-coverage leg and still record the hybrid one."""
    text = BATTERY_SCRIPT.read_text(encoding="utf-8")
    assert "--legs keyword,hybrid" in text, (
        "the wrapper must run the battery with `--legs keyword,hybrid`: the keyword leg "
        "covers every registered row, the hybrid leg is recorded for comparison"
    )
