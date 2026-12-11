"""AUG-176 ingestion: markdown -> XML corpus conversion, coverage and recall battery.

Tests marked HERMETIC run on fixtures in tmp dirs; tests over the SHIPPED corpora in
corpora/ re-drive the committed XML through auger's own validators and re-verify the
integrity contract two ways (AUG-179):

  * PORTABLE (runs everywhere, CI included): every shipped block's whitespace-normalized
    text must still hash to the `text_sha256` digest the converter computed FROM THE
    SOURCE SPAN at conversion time and committed in the manifest. No external filesystem
    is needed; a mutated or truncated block refuses with its block id named.
  * HOST (only where the sources exist): the true verbatim containment assertion against
    the source files. It runs when the manifest's declared root (or an env override, or
    this repo's own tree for in-repo sources) resolves on this host; otherwise it SKIPS
    with a NAMED reason — a missing source root is never a green test that asserted
    nothing silently. When the manifest carries `source_revision` (AUG-198), containment
    failure against a live tree newer than the bound git HEAD is a further typed skip
    naming both revisions (upstream drifted; regenerate the corpus to re-bind) — a
    failure at the bound revision itself stays a hard failure.

Env knobs the tests honour:
  AUGER_CORPORA_ROOT        corpora root override (default: <repo>/corpora)
  AUGER_SPEC_SOURCE_ROOTS   comma-separated `project=<root>` overrides; naming a project
                            pins its root for the host leg (a nonexistent pinned root
                            simulates a CI host where the sources are absent).
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET  # noqa: F401  (AUG-177 shipped-corpus tests)
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT))

ingest = importlib.import_module("ingest_markdown_specs")
recall_battery = importlib.import_module("recall_battery")

NS = "{urn:auger:spec:1}"
PROJECTS = ("code-factory", "auger-docs", "coding-hermes-director")

FIXTURE_FILES = {
    "INTRO.md": (
        "# Fixture\n\n"
        "Preamble prose that must survive as its own block.\n\n"
        "## Setup\n\nInstall the tool.\n\n```\ncode <fence> & entity\n```\n\n"
        "### Sub-setup details\n\nDetails under an H3.\n\n"
        "#### H4 stays inside its parent\n\nH4 prose belongs to the enclosing H3 block.\n\n"
        "## Teardown\n\nTear it down.\n"
    ),
    "SECOND.md": "## Only heading\n\nBody only.\n",
}


def _parse_with_comments(path: Path):
    """lxml keeps comments; the standard library drops them (provenance lives in comments)."""
    from lxml import etree

    return etree.parse(str(path))


def _is_comment(node) -> bool:
    from lxml import etree

    return node is not None and isinstance(node, etree._Comment)


def _write_fixture(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for name, text in FIXTURE_FILES.items():
        (root / name).write_text(text, encoding="utf-8")
    return root


def _convert_fixture(tmp_path: Path) -> tuple[Path, dict]:
    source_root = _write_fixture(tmp_path / "src")
    ingest.PROJECTS["fixture"] = {
        "prefix": "FIX",
        "spec_id": "FIXTURE-CORPUS",
        "scope": "ingest.fixture",
        "source_root": str(source_root),
        "globs": ["*.md"],
        "source_label": "test fixture",
    }
    out_root = tmp_path / "corpus"
    manifest = ingest.convert_project("fixture", out_root)
    return out_root, manifest


def _run_auger(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(REPO_ROOT / "auger.py"), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )


def _corpora_root() -> Path:
    return Path(os.environ.get("AUGER_CORPORA_ROOT", str(REPO_ROOT / "corpora")))


def _load_manifest(corpora: Path, project: str) -> dict:
    return json.loads((corpora / project / "manifest.json").read_text(encoding="utf-8"))


def _source_roots_override() -> dict[str, str]:
    override = os.environ.get("AUGER_SPEC_SOURCE_ROOTS", "")
    return dict(part.split("=", 1) for part in override.split(",") if "=" in part)


def _source_root_skip_reason(
    project: str,
    path: Path,
    status: str,
    error: OSError | None = None,
    digest_test: str = "test_shipped_block_digests_match_manifest",
) -> str:
    """A named unavailable-root reason; containment failures never come through here."""
    detail = f" ({type(error).__name__}: {error})" if error is not None else ""
    availability = "not readable" if status == "UNREADABLE" else "not available"
    return (
        f"SOURCE ROOT {status}: source root for corpora/{project} at {path} is "
        f"{availability} on this host{detail}; the portable digest leg "
        f"({digest_test}) covered corpus integrity here"
    )


def _path_exists(path: Path) -> bool:
    """Like Path.exists, but do not misclassify an OS-level denial as absence."""
    try:
        path.stat()
    except (FileNotFoundError, NotADirectoryError):
        return False
    return True


def _resolve_source_file(project: str, manifest: dict, document: dict) -> Path | None:
    """Resolve a document's source file on THIS host, or None when unavailable.

    Resolution order: the AUGER_SPEC_SOURCE_ROOTS pin for this project (when set, it is
    authoritative — a missing pinned root means "sources absent", the CI simulation);
    the source as recorded absolutely at conversion time; the manifest's declared
    source_root; and finally this repo's own tree, for sources that are committed in
    it (the auger-docs corpus converts docs/ of THIS repository).
    """
    rel_from_root = Path(document["source_abs"]).relative_to(manifest["source_root"])
    override = _source_roots_override()
    probe = Path(manifest["source_root"])
    try:
        if project in override:
            pinned = Path(override[project])
            probe = pinned
            if not _path_exists(pinned):
                pytest.skip(_source_root_skip_reason(project, pinned, "MISSING"))
            return pinned / rel_from_root
        as_recorded = Path(document["source_abs"])
        probe = as_recorded
        if _path_exists(as_recorded):
            return as_recorded
        declared_root = Path(manifest["source_root"])
        probe = declared_root
        if _path_exists(declared_root):
            return declared_root / rel_from_root
        in_repo = REPO_ROOT / document["source"]
        probe = in_repo
        if _path_exists(in_repo):
            return in_repo
    except OSError as exc:
        pytest.skip(_source_root_skip_reason(project, probe, "UNREADABLE", exc))
    return None


def _live_source_revision(source: Path | None) -> str | None:
    """Git HEAD of the worktree owning `source` (AUG-198), or None.

    Determined best-effort from the resolved source's own directory: a non-git
    tree, a bare pin onto a scratch copy, or an absent git all return None, which
    leaves the verbatim leg exactly as strict as before AUG-198.
    """
    if source is None:
        return None
    try:
        proc = subprocess.run(
            ["git", "-C", str(source.parent), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def test_gate_pytest_arm_names_this_file():
    """The gate's pytest arm names files explicitly; an unnamed file is unenforced."""
    gate = (REPO_ROOT / "tests" / "gate.sh").read_text(encoding="utf-8")
    assert "tests/test_spec_ingest.py" in gate


def test_gate_validates_every_converted_corpus():
    gate = (REPO_ROOT / "tests" / "gate.sh").read_text(encoding="utf-8")
    loop = "for corpus_project in code-factory auger-docs coding-hermes-director"
    assert loop in gate, "gate corpus arm does not enumerate the converted corpora"
    assert "spec validate" in gate and "spec check" in gate


def test_converter_is_deterministic(tmp_path):
    out_one, manifest_one = _convert_fixture(tmp_path / "one")
    out_two, manifest_two = _convert_fixture(tmp_path / "two")
    files_one = sorted(p.name for p in out_one.glob("*") if p.suffix == ".xml")
    files_two = sorted(p.name for p in out_two.glob("*") if p.suffix == ".xml")
    assert files_one == files_two
    for name in files_one:
        assert (out_one / name).read_bytes() == (out_two / name).read_bytes(), name

    # The manifests agree on everything but the tmp location of the sources.
    def portable(manifest):
        stripped = json.loads(json.dumps(manifest))
        stripped.pop("source_root")
        for document in stripped["documents"]:
            document.pop("source_abs")
        return stripped

    assert portable(manifest_one) == portable(manifest_two)


def test_emitted_document_passes_validate_and_check(tmp_path):
    out_root, _manifest = _convert_fixture(tmp_path)
    for verb in ("validate", "check"):
        run = _run_auger("spec", verb, str(out_root))
        assert run.returncode == 0, (
            f"spec {verb} refused the fixture corpus:\n{run.stderr}"
        )
    validate_run = _run_auger("spec", "validate", str(out_root))
    assert "ok" in validate_run.stdout


def test_every_h2_h3_maps_to_one_block_or_a_reasoned_skip(tmp_path):
    _out_root, manifest = _convert_fixture(tmp_path)
    ingest.validate_manifest(manifest)  # must not raise
    # The fixture's counts: INTRO.md = preamble + 2 H2 + 1 H3 = 4; SECOND.md has no preamble
    # text and one H2 = 1 (a heading-less preamble block would not be verbatim source prose).
    counts = {d["source"]: d["section_count"] for d in manifest["documents"]}
    assert counts == {"fixture/INTRO.md": 4, "fixture/SECOND.md": 1}
    # A skip without a reason is refused (the mechanism AC1 demands).
    broken = json.loads(json.dumps(manifest))
    broken["documents"][0]["skipped"].append({"title": "ghost", "reason": ""})
    with pytest.raises(SystemExit, match="no reason"):
        ingest.validate_manifest(broken)


def test_block_text_is_verbatim_substring_of_source(tmp_path):
    source_root = tmp_path / "src"
    _write_fixture(source_root)
    out_root, manifest = _convert_fixture(tmp_path)
    for document in manifest["documents"]:
        source = Path(document["source_abs"]).read_text(encoding="utf-8")
        normalized = " ".join(source.split())
        tree = _parse_with_comments(out_root / document["document"])
        for block in tree.getroot().findall(f"{NS}section"):
            body = " ".join((block.text or "").split())
            assert body, f"empty block {block.get('id')}"
            assert body in normalized, (
                f"block {block.get('id')} is not verbatim source text"
            )
            previous = block.getprevious()
            assert _is_comment(previous) and "source: " in (previous.text or ""), (
                f"provenance comment missing before {block.get('id')}"
            )


def test_no_raw_trace_marker_in_emitted_documents(tmp_path):
    """A converted source quoting its own `ch:trace` marker must not emit the marker raw:
    the align scanner resolves raw markers against THIS repo and would refuse the corpus."""
    out_root, manifest = _convert_fixture(tmp_path)
    for document in manifest["documents"]:
        raw = (out_root / document["document"]).read_text(encoding="utf-8")
        assert "ch:trace" not in raw, document["document"]
    # ...and the escape must parse back to identical text (verbatim contract intact).
    ingest.PROJECTS["fixture"]["source_root"] = str(tmp_path / "src")
    (tmp_path / "src" / "TRACED.md").write_text(
        "## Tracing\n\ncite it as ch:trace row=X spec=docs/SPEC-001-graph.md\n",
        encoding="utf-8",
    )
    out_root2, manifest2 = _convert_fixture(tmp_path)
    raw = (out_root2 / "TRACED.xml").read_text(encoding="utf-8")
    assert "ch&#58;trace" in raw and "ch:trace" not in raw
    tree = _parse_with_comments(out_root2 / "TRACED.xml")
    body = tree.getroot().findall(f"{NS}section")[0].text
    assert "ch:trace row=X spec=docs/SPEC-001-graph.md" in body


def test_shipped_corpus_documents_validate_and_check():
    for project in PROJECTS:
        root = REPO_ROOT / "corpora" / project
        if not (root / "manifest.json").exists():
            pytest.skip(
                f"corpora/{project} not generated yet (named skip, never a vacuous pass)"
            )
        for verb in ("validate", "check"):
            run = _run_auger("spec", verb, str(root))
            assert run.returncode == 0, (
                f"spec {verb} corpora/{project} rc={run.returncode}:\n{run.stderr}"
            )


@pytest.mark.skipif(
    not all((REPO_ROOT / "corpora" / p / "manifest.json").exists() for p in PROJECTS),
    reason="shipped corpora not generated yet",
)
def test_shipped_block_digests_match_manifest():
    """PORTABLE integrity leg (AUG-179): runs on any host, CI included.

    Every shipped block's whitespace-normalized text must still hash to the
    `text_sha256` the converter computed from the block's SOURCE SPAN at conversion
    time and committed in the manifest. No external filesystem is consulted, so a
    mutated, truncated or reordered block refuses here with its block id named —
    even on a host where none of the external source trees exist.
    """
    corpora = _corpora_root()
    for project in PROJECTS:
        manifest = _load_manifest(corpora, project)
        ingest.validate_manifest(manifest)  # refuses a manifest without valid digests
        for document in manifest["documents"]:
            tree = _parse_with_comments(corpora / project / document["document"])
            blocks = tree.getroot().findall(f"{NS}section")
            assert len(blocks) == document["block_count"], document["source"]
            digests = {b["id"]: b["text_sha256"] for b in document["blocks"]}
            for block in blocks:
                block_id = block.get("id")
                assert block_id in digests, (
                    f"{project}: block {block_id} is absent from the manifest"
                )
                body = " ".join((block.text or "").split())
                actual = hashlib.sha256(body.encode("utf-8")).hexdigest()
                assert actual == digests[block_id], (
                    f"{project}: block {block_id} no longer matches its committed "
                    "source digest (text_sha256) — the shipped XML drifted from the "
                    "manifest written by scripts/ingest_markdown_specs.py"
                )


@pytest.mark.skipif(
    not all((REPO_ROOT / "corpora" / p / "manifest.json").exists() for p in PROJECTS),
    reason="shipped corpora not generated yet",
)
@pytest.mark.parametrize("project", PROJECTS)
def test_shipped_blocks_are_verbatim_and_manifests_reconcile(project):
    """HOST containment leg: the true verbatim assertion against the real sources.

    Parametrized per project so EACH unavailable root yields its own NAMED skip —
    a named skip IS the evidence; the digest leg covered integrity on that host.
    AUG-198: when the manifest records `source_revision`, the corpus is bound to
    that upstream git HEAD. Containment still runs verbatim every time; a
    containment FAILURE against a live tree that has moved PAST the bound revision
    is classified as upstream source drift (typed skip naming both revisions —
    regenerate the corpus to re-bind), while a failure AT the bound revision stays
    a hard assertion. A manifest without `source_revision` (pre-AUG-198 corpora)
    keeps the original hard-fail behavior untouched.
    """
    corpora = _corpora_root()
    manifest = _load_manifest(corpora, project)
    ingest.validate_manifest(manifest)
    resolved = _resolve_source_file(project, manifest, manifest["documents"][0])
    if resolved is None:
        pytest.skip(
            _source_root_skip_reason(project, Path(manifest["source_root"]), "MISSING")
        )
    recorded_revision = manifest.get("source_revision")
    live_revision = _live_source_revision(resolved)
    for document in manifest["documents"]:
        source = _resolve_source_file(project, manifest, document)
        try:
            source_exists = source is not None and _path_exists(source)
        except OSError as exc:
            pytest.skip(
                _source_root_skip_reason(
                    project, source or Path(manifest["source_root"]), "UNREADABLE", exc
                )
            )
        assert source is not None and source_exists, f"source vanished: {source}"
        try:
            normalized = " ".join(
                source.read_text(encoding="utf-8", errors="replace").split()
            )
        except PermissionError as exc:
            pytest.skip(_source_root_skip_reason(project, source, "UNREADABLE", exc))
        tree = _parse_with_comments(corpora / project / document["document"])
        blocks = tree.getroot().findall(f"{NS}section")
        assert len(blocks) == document["block_count"], document["source"]
        for block in blocks:
            body = " ".join((block.text or "").split())
            if body not in normalized:
                if (
                    recorded_revision
                    and live_revision
                    and live_revision != recorded_revision
                ):
                    pytest.skip(
                        f"{project}: upstream source drift past the manifest's "
                        f"recorded revision (corpus bound to {recorded_revision}, "
                        f"live tree at {live_revision}); first containment break at "
                        f"{document['source']}/{block.get('id')} — regenerate "
                        f"corpora/{project} with scripts/ingest_markdown_specs.py "
                        "to re-bind; the portable digest leg "
                        "(test_shipped_block_digests_match_manifest) covered the "
                        "shipped corpus's integrity here"
                    )
                assert body in normalized, (
                    f"{project}/{block.get('id')} is not a verbatim span of its source"
                )


@pytest.mark.parametrize("project", PROJECTS)
def test_unreadable_manifest_source_root_is_a_typed_skip(
    project, tmp_path, monkeypatch
):
    """QA-AUGER-19: denied root probes skip distinctly without a real mode-000 dir."""
    source_root = tmp_path / f"{project}-denied"
    monkeypatch.setenv("AUGER_SPEC_SOURCE_ROOTS", f"{project}={source_root}")
    original_stat = Path.stat

    def denied_stat(path, *args, **kwargs):
        if path == source_root:
            raise PermissionError(13, "Permission denied", str(path))
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", denied_stat)
    with pytest.raises(pytest.skip.Exception) as raised:
        test_shipped_blocks_are_verbatim_and_manifests_reconcile(project)

    reason = str(raised.value)
    assert "SOURCE ROOT UNREADABLE" in reason, reason
    assert project in reason, reason
    assert str(source_root) in reason, reason
    assert "portable digest" in reason, reason
    assert "SOURCE ROOT MISSING" not in reason, reason


def test_missing_manifest_source_root_has_a_distinct_skip(tmp_path, monkeypatch):
    """A missing root stays distinguishable from an unreadable root and from drift."""
    project = PROJECTS[0]
    source_root = tmp_path / "absent-root"
    monkeypatch.setenv("AUGER_SPEC_SOURCE_ROOTS", f"{project}={source_root}")

    with pytest.raises(pytest.skip.Exception) as raised:
        test_shipped_blocks_are_verbatim_and_manifests_reconcile(project)

    reason = str(raised.value)
    assert "SOURCE ROOT MISSING" in reason, reason
    assert project in reason and str(source_root) in reason, reason
    assert "SOURCE ROOT UNREADABLE" not in reason, reason


def test_verbatim_mismatch_at_readable_root_remains_a_failure(tmp_path, monkeypatch):
    corpus, manifest = _convert_fixture(tmp_path)
    project = PROJECTS[0]
    source_root = Path(manifest["source_root"])
    monkeypatch.setenv("AUGER_SPEC_SOURCE_ROOTS", f"{project}={source_root}")
    monkeypatch.setattr(sys.modules[__name__], "_corpora_root", lambda: tmp_path)
    monkeypatch.setattr(sys.modules[__name__], "_load_manifest", lambda *_: manifest)
    monkeypatch.setattr(sys.modules[__name__], "_live_source_revision", lambda _: None)
    corpus.rename(tmp_path / project)
    for document in manifest["documents"]:
        Path(document["source_abs"]).write_text("changed source", encoding="utf-8")

    with pytest.raises(AssertionError, match="not a verbatim span"):
        test_shipped_blocks_are_verbatim_and_manifests_reconcile(project)


def test_manifest_blocks_carry_source_span_digests(tmp_path):
    """HERMETIC (AUG-179): the converter digests each block's SOURCE span, and the
    digest matches the same normalization applied to the EMITTED block text."""
    out_root, manifest = _convert_fixture(tmp_path)
    for document in manifest["documents"]:
        tree = _parse_with_comments(out_root / document["document"])
        for block_record, block in zip(
            document["blocks"], tree.getroot().findall(f"{NS}section"), strict=True
        ):
            assert block_record["source"].startswith(document["source"] + "#")
            body = " ".join((block.text or "").split())
            expected = hashlib.sha256(body.encode("utf-8")).hexdigest()
            assert block_record["text_sha256"] == expected, block_record["id"]


def test_validate_manifest_refuses_a_block_without_source_digest():
    manifest = {
        "documents": [
            {
                "source": "fixture/INTRO.md",
                "section_count": 1,
                "block_count": 1,
                "blocks": [{"id": "FIX-X-S000", "text_sha256": ""}],
                "skipped": [],
            }
        ],
        "totals": {"files": 1, "sections": 1, "blocks": 1, "skipped": 0},
    }
    with pytest.raises(SystemExit, match="text_sha256"):
        ingest.validate_manifest(manifest)


def test_recall_hit_requires_target_key_in_hits():
    target = "FIX-INTRO-SETUP-S001"
    assert recall_battery._hit([], target) is False
    assert (
        recall_battery._hit(
            [{"key": "/auger/AUG176-fixture/FIX-INTRO-TEARDOWN-S003"}], target
        )
        is False
    )
    assert (
        recall_battery._hit([{"key": f"/auger/AUG176-fixture/{target}"}, {}], target)
        is True
    )
    assert recall_battery._hit([{"key": "no keys at all"}], target) is False


def test_recall_hit_counts_distinct_blocks_not_rows():
    """AUG-178 follow-up: the store returns every key twice, so top-5 ROWS was top-2..4 BLOCKS."""
    target = "FIX-INTRO-SETUP-S001"
    dup = [
        {"key": "/auger/AUG176-fixture/A"},
        {"key": "/auger/AUG176-fixture/A"},
        {"key": "/auger/AUG176-fixture/B"},
        {"key": "/auger/AUG176-fixture/B"},
        {"key": f"/auger/AUG176-fixture/{target}"},
        {"key": f"/auger/AUG176-fixture/{target}"},
    ]
    assert recall_battery._distinct_keys(dup) == ["A", "B", target]
    assert recall_battery._rank(dup, target) == 3
    # A PART row is the same block: it ranks with its block, it does not add a slot.
    parts = [
        {"key": "/auger/AUG176-fixture/A"},
        {"key": f"/auger/AUG176-fixture/{target}-P01"},
        {"key": f"/auger/AUG176-fixture/{target}-P02"},
    ]
    assert recall_battery._rank(parts, target) == 2
    assert recall_battery._hit(parts, target) is True


def test_recall_battery_hit_is_top_five_blocks_and_wide_window(tmp_path, monkeypatch):
    """A target at distinct position 6 is a MISS; at 5 a HIT — and the window is CANDIDATE_ROWS."""
    _out_root, _manifest = _convert_fixture(tmp_path)
    monkeypatch.setattr(recall_battery, "CORPORA_ROOT", _out_root.parent)
    monkeypatch.setattr(
        recall_battery,
        "load_blocks",
        lambda project: [
            {"id": "FIX-INTRO-SETUP-S001", "text": "x", "status": "active"}
        ],
    )
    queries = [{"query": "q", "target": "FIX-INTRO-SETUP-S001"}]
    seen: dict = {}

    def fake_recall(ns, q, limit, **kwargs):
        seen["limit"] = limit
        keys = [f"/auger/AUG176-fixture/FILLER-{i:02d}" for i in range(1, 6)]
        if seen.pop("tailed", False):
            return [{"key": k} for k in keys] + [
                {"key": "/auger/AUG176-fixture/FIX-INTRO-SETUP-S001"}
            ]
        seen["tailed"] = True
        return [{"key": k} for k in keys[:4]] + [
            {"key": "/auger/AUG176-fixture/FIX-INTRO-SETUP-S001"}
        ]

    monkeypatch.setattr(recall_battery.auger, "recall", fake_recall)
    report = recall_battery.run_battery("fixture", queries)
    assert seen["limit"] == recall_battery.CANDIDATE_ROWS
    assert report["rows"][0]["rank"] == 5 and report["hits"] == 1
    report = recall_battery.run_battery("fixture", queries)
    assert report["rows"][0]["rank"] == 6 and report["hits"] == 0


def test_recall_battery_reports_misses_instead_of_passing(tmp_path, monkeypatch):
    out_root, _manifest = _convert_fixture(tmp_path)
    monkeypatch.setattr(recall_battery, "CORPORA_ROOT", out_root.parent)
    monkeypatch.setattr(
        recall_battery,
        "load_blocks",
        lambda project: [
            {
                "id": "FIX-INTRO-SETUP-S001",
                "text": "Install the tool.",
                "status": "active",
            }
        ],
    )
    queries = [{"query": "how do I set it up", "target": "FIX-INTRO-SETUP-S001"}]
    # A search that returns nothing must READ as a miss, never as a pass.
    monkeypatch.setattr(recall_battery.auger, "recall", lambda *a, **k: [])
    report = recall_battery.run_battery("fixture", queries)
    assert report["hits"] == 0 and report["rows"][0]["hit"] is False
    # And a search that returns the target must read as a hit.
    monkeypatch.setattr(
        recall_battery.auger,
        "recall",
        lambda *a, **k: [{"key": "/auger/AUG176-fixture/FIX-INTRO-SETUP-S001"}],
    )
    report = recall_battery.run_battery("fixture", queries)
    assert report["hits"] == 1 and report["rows"][0]["hit"] is True


def test_recall_battery_refuses_unresolvable_target(tmp_path, monkeypatch):
    out_root, _manifest = _convert_fixture(tmp_path)
    monkeypatch.setattr(recall_battery, "CORPORA_ROOT", out_root.parent)
    monkeypatch.setattr(
        recall_battery,
        "load_blocks",
        lambda project: [
            {"id": "FIX-INTRO-SETUP-S001", "text": "x", "status": "active"}
        ],
    )
    with pytest.raises(SystemExit, match="not a block of the corpus"):
        recall_battery.resolve_targets("fixture", [("q", "FIX-NOPE-NOPE-S999")])
    with pytest.raises(SystemExit, match="unresolved target"):
        recall_battery.resolve_targets("fixture", [("q", None)])


def _patch_register_store(monkeypatch) -> dict:
    """A fake substrate store whose read-back sees exactly what `remember` wrote."""
    store: dict[str, str] = {}

    def fake_remember(ns, key, content):
        assert ns == recall_battery.NAMESPACE
        store[key] = content

    def fake_read_back_rows(project):
        return [{"key": key} for key in store]

    monkeypatch.setattr(recall_battery, "read_back_rows", fake_read_back_rows)
    monkeypatch.setattr(recall_battery.auger, "remember", fake_remember)
    return store


def _fake_blocks(monkeypatch, texts: dict[str, str]) -> None:
    monkeypatch.setattr(
        recall_battery,
        "load_blocks",
        lambda project: [
            {"id": bid, "text": text, "status": "active"} for bid, text in texts.items()
        ],
    )


def test_register_is_idempotent_by_read_back(monkeypatch):
    """AUG-181 AC2: a second register run on an unchanged corpus writes ZERO new rows.

    A memory write APPENDS and there is no row DELETE route, so the guard must be the
    read-back of stored keys, not the previous run's log.
    """
    _fake_blocks(
        monkeypatch,
        {
            "FIX-INTRO-SETUP-S001": "Install the tool.",
            "FIX-INTRO-TEARDOWN-S003": "Tear it down.",
        },
    )
    _patch_register_store(monkeypatch)
    first = recall_battery.register("fixture")
    assert first["rows_planned"] == 2
    assert first["rows_written"] == 2 and first["skipped_existing"] == 0
    second = recall_battery.register("fixture")
    assert second["rows_written"] == 0
    assert second["skipped_existing"] == 2


def test_register_skips_partial_prefixes_and_names_failures(monkeypatch):
    """A half-registered prefix (or a newly named block) only writes the MISSING keys."""
    _fake_blocks(
        monkeypatch,
        {
            "FIX-INTRO-SETUP-S001": "Install the tool.",
            "FIX-NEW-BLOCK-S004": "New prose.",
        },
    )
    store = _patch_register_store(monkeypatch)
    # The prefix already holds ONE of the two keys (an earlier run wrote it, or it was
    # written under the append regime). Only the genuinely missing key may be POSTed.
    store[f"{recall_battery.project_key('fixture')}FIX-INTRO-SETUP-S001"] = (
        "already there"
    )
    report = recall_battery.register("fixture")
    assert report["rows_written"] == 1 and report["skipped_existing"] == 1
    assert f"{recall_battery.project_key('fixture')}FIX-NEW-BLOCK-S004" in store


def test_register_failed_writes_are_named_not_counted(tmp_path, monkeypatch):
    """A row that 500s through every retry is named in `failed_rows` and NOT counted as added."""
    _fake_blocks(monkeypatch, {"FIX-INTRO-SETUP-S001": "Install the tool."})
    _patch_register_store(monkeypatch)

    def failing_remember(ns, key, content):
        raise SystemExit(f"remember {key} failed (500): INTERNAL_ERROR")

    monkeypatch.setattr(recall_battery.auger, "remember", failing_remember)
    report = recall_battery.register("fixture")
    assert report["rows_written"] == 0 and report["failed_rows"], report
    assert "FIX-INTRO-SETUP-S001" in report["failed_rows"][0]


def test_census_derives_counts_from_read_back(monkeypatch):
    """AUG-181 AC1: keys/rows/duplicate_keys come from the read-back rows, never a log."""
    prefix = recall_battery.project_key("fixture")
    rows = (
        [{"key": f"{prefix}A"}] * 2
        + [{"key": f"{prefix}B"}]
        + [
            {"key": f"{prefix}C-P01"},
            {"key": f"{prefix}C-P01"},
            {"key": f"{prefix}C-P02"},
        ]
    )
    monkeypatch.setattr(recall_battery, "read_back_rows", lambda project: rows)
    row = recall_battery.census("fixture")
    assert row["keys"] == 4
    assert row["rows"] == 6
    assert row["duplicate_keys"] == 2
    assert row["duplicate_rows"] == 4
    assert row["max_copies"] == 2
    # Every count must carry the read-back command that produced it (AC3 FAILIF).
    assert "/api/memories?namespace=auger" in row["read_back"]
    assert "prefix=" in row["read_back"] and "limit=" in row["read_back"]


# ------------------------------------------------------------------ AUG-177
# hermes-canopy conversion: Blocks-header -> depends-on edges, shipped-corpus
# integrity and recall targets. The AUG-176 projects above are untouched; these
# tests cover only the new corpus.

AUG177_CORPUS = REPO_ROOT / "corpora" / "hermes-canopy"


def _write_dependency_fixture(root: Path) -> Path:
    """Two specs in the canopy header shape plus one research file."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "SPEC-AA-01-upstream.md").write_text(
        "# SPEC-AA-01 — Upstream Spec\n\n"
        "> **Status:** Spec | **Blocks:** SPEC-AA-02, BE-05 (Task Service), Phase 2\n\n"
        "---\n\n## 1. Purpose\n\nUpstream content.\n\n---\n\n## 2. DDL\n\n```sql\n"
        "CREATE TABLE x (id uuid);\n```\n\n## 3. End\n\nTail.\n",
        encoding="utf-8",
    )
    (root / "SPEC-AA-02-downstream.md").write_text(
        "# SPEC-AA-02 — Downstream Spec\n\n"
        "> **Status:** Spec | **Blocks:** SPEC-AA-03 (never present)\n\n"
        "---\n\n## 1. Purpose\n\nDownstream content depends on the upstream DDL.\n",
        encoding="utf-8",
    )
    (root / "ARCHITECTURE.md").write_text(
        "# Hermes Canopy — Architecture\n\n"
        "> **Status:** Confirmed | **Blocks:** Phase 2 (Data Model Specs)\n\n"
        "---\n\n## 1. Executive Summary\n\nArchitecture prose.\n",
        encoding="utf-8",
    )
    return root


_CONFIG_BACKUP: dict = {}


def _convert_dependency_fixture(tmp_path: Path, cyclic: bool = False):
    project = "aug177-fixture"
    if not _CONFIG_BACKUP:
        _CONFIG_BACKUP.update(ingest.PROJECTS)
    ingest.PROJECTS[project] = {
        "prefix": "FIX",
        "spec_id": "FIXTURE-CORPUS",
        "scope": "ingest.aug177-fixture",
        "source_root": str(_write_dependency_fixture(tmp_path / "src")),
        "globs": ["*.md"],
        "source_label": "test fixture",
        "blocks_depends": True,
    }
    if cyclic:
        extra = ingest.PROJECTS[project]["source_root"] + "/SPEC-AA-02-downstream.md"
        path = Path(extra)
        path.write_text(
            path.read_text(encoding="utf-8").replace(
                "**Blocks:** SPEC-AA-03 (never present)", "**Blocks:** SPEC-AA-01"
            ),
            encoding="utf-8",
        )
    out_root = tmp_path / "corpus"
    try:
        manifest = ingest.convert_project(project, out_root)
    finally:
        ingest.PROJECTS.clear()
        ingest.PROJECTS.update(_CONFIG_BACKUP)
    return out_root, manifest, project


def test_blocks_header_edges_invert_to_dependson(tmp_path):
    """AUG-177 AC1: 'Blocks: X' means X depends on the file — the edge rides X's preamble."""
    out_root, manifest, _project = _convert_dependency_fixture(tmp_path)
    upstream = out_root / "SPEC-AA-01-upstream.xml"
    downstream = out_root / "SPEC-AA-02-downstream.xml"
    downstream_text = downstream.read_text(encoding="utf-8")
    assert 'depends-on="FIX-SPEC-AA-01-UPSTREAM-PREAMBLE-S000"' in downstream_text
    assert "depends-on=" not in upstream.read_text(encoding="utf-8")
    # The edge target is a REAL block of the corpus: the upstream preamble exists as a
    # section whose id equals the depends-on token.
    downstream_ids = {
        block.get("id")
        for block in ET.parse(str(downstream)).findall(f".//{NS}section")
    }
    assert "FIX-SPEC-AA-02-DOWNSTREAM-PREAMBLE-S000" in downstream_ids
    downstream_manifest = [
        document
        for document in manifest["documents"]
        if document["source"].endswith("SPEC-AA-02-downstream.md")
    ][0]
    preamble_record = next(
        block
        for block in downstream_manifest["blocks"]
        if block["id"] == "FIX-SPEC-AA-02-DOWNSTREAM-PREAMBLE-S000"
    )
    assert preamble_record["anchor"] == "preamble"
    assert preamble_record["text_sha256"]


def test_unmapped_blocks_tokens_carry_named_reasons(tmp_path):
    """Task-board/phase ids stay unmapped WITH a reason; nothing dangles."""
    _out_root, manifest, _project = _convert_dependency_fixture(tmp_path)
    unresolved_tokens: list[str] = []
    for document in manifest["documents"]:
        dep = document["blocks_depends"]
        unresolved_tokens += [u["token"] for u in dep["unresolved_tokens"]]
        for unresolved in dep["unresolved_tokens"]:
            assert unresolved["reason"].strip(), unresolved
    assert "BE-05 (Task Service)" in unresolved_tokens
    assert "Phase 2" in unresolved_tokens
    # a SPEC token that names no real document is unmapped too, with a reason
    assert any("SPEC-AA-03" in token for token in unresolved_tokens)
    # the report's totals reconcile
    assert manifest["totals"]["unresolved_dep_tokens"] == len(unresolved_tokens)
    assert manifest["totals"]["depends_edges"] == 1


def test_cyclic_blocks_graph_refuses_before_emission(tmp_path):
    """A cycle in the declared Blocks graph is refused loudly, not emitted to the corpus."""
    with pytest.raises(SystemExit, match="cyclic"):
        _convert_dependency_fixture(tmp_path, cyclic=True)


def test_non_spec_sources_are_not_edge_endpoints(tmp_path):
    """ARCHITECTURE.md has no SPEC-* id of its own; its tokens are carried, not mapped."""
    _out_root, manifest, _project = _convert_dependency_fixture(tmp_path)
    architecture = [
        document
        for document in manifest["documents"]
        if document["source"].endswith("ARCHITECTURE.md")
    ][0]
    dep = architecture["blocks_depends"]
    assert dep["no_blocks_header"] is False
    assert architecture["blocks_depends"]["doc_id"] is None
    assert all(
        unresolved["reason"] == ingest.UNRESOLVED_NON_SPEC_SOURCE_REASON
        for unresolved in dep["unresolved_tokens"]
    )
    # and no document's preamble points at the architecture preamble
    for document in manifest["documents"]:
        for block in document["blocks"]:
            emitted = 'depends-on="FIX-ARCHITECTURE-PREAMBLE-S000"' in (
                document.get("blocks_depends", {}).get("depends_on_targets") or ()
            )
            assert not emitted


@pytest.mark.skipif(
    not AUG177_CORPUS.exists() or not (AUG177_CORPUS / "manifest.json").exists(),
    reason="shipped hermes-canopy corpus not generated yet",
)
def test_canopy_shipped_manifest_reconciles_and_block_digests():
    """Portable leg: shipped blocks still hash to their committed text_sha256 digests."""
    manifest = json.loads((AUG177_CORPUS / "manifest.json").read_text(encoding="utf-8"))
    ingest.validate_manifest(manifest)
    assert manifest["totals"]["sections"] == manifest["totals"]["blocks"]
    for document in manifest["documents"]:
        tree = ET.parse(str(AUG177_CORPUS / document["document"]))
        blocks = tree.findall(f".//{NS}section")
        assert len(blocks) == document["block_count"], document["source"]
        digests = {b["id"]: b["text_sha256"] for b in document["blocks"]}
        for block in blocks:
            body = " ".join((block.text or "").split())
            assert (
                hashlib.sha256(body.encode("utf-8")).hexdigest()
                == digests[block.get("id")]
            ), f"{document['source']}: {block.get('id')}"


@pytest.mark.skipif(
    not AUG177_CORPUS.exists() or not (AUG177_CORPUS / "manifest.json").exists(),
    reason="shipped hermes-canopy corpus not generated yet",
)
def test_canopy_shipped_blocks_are_verbatim_source_spans():
    """Host containment leg against /home/kara/hermes-canopy/specs (named skip)."""
    manifest = json.loads((AUG177_CORPUS / "manifest.json").read_text(encoding="utf-8"))
    config = ingest.PROJECTS["hermes-canopy"]
    source_root = Path(config["source_root"])
    digest_test = "test_canopy_shipped_manifest_reconciles_and_block_digests"
    try:
        root_exists = _path_exists(source_root)
    except OSError as exc:
        pytest.skip(
            _source_root_skip_reason(
                "hermes-canopy", source_root, "UNREADABLE", exc, digest_test
            )
        )
    if not root_exists:
        pytest.skip(
            _source_root_skip_reason(
                "hermes-canopy", source_root, "MISSING", digest_test=digest_test
            )
        )
    live_revision = None
    probe = subprocess.run(
        ["git", "-C", str(source_root), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if probe.returncode == 0:
        live_revision = probe.stdout.strip() or None
    bound = manifest.get("source_revision")
    for document in manifest["documents"]:
        source = source_root / document["source"].split("/", 2)[2]
        assert source.exists(), f"source vanished: {source}"
        normalized = " ".join(source.read_text(encoding="utf-8").split())
        tree = ET.parse(str(AUG177_CORPUS / document["document"]))
        for block in tree.findall(f".//{NS}section"):
            body = " ".join((block.text or "").split())
            if body not in normalized:
                if bound and live_revision and live_revision != bound:
                    pytest.skip(
                        f"upstream hermes-canopy source drift past the manifest's "
                        f"bound revision (bound {bound}, live {live_revision}) — "
                        "regenerate corpora/hermes-canopy to re-bind"
                    )
                assert body in normalized, (
                    f"{document['source']}/{block.get('id')} is not a verbatim "
                    "source span"
                )


def test_unreadable_canopy_source_root_is_a_typed_skip(tmp_path, monkeypatch):
    source_root = tmp_path / "canopy-denied"
    monkeypatch.setitem(
        ingest.PROJECTS["hermes-canopy"], "source_root", str(source_root)
    )
    original_stat = Path.stat

    def denied_stat(path, *args, **kwargs):
        if path == source_root:
            raise PermissionError(13, "Permission denied", str(path))
        return original_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", denied_stat)
    with pytest.raises(pytest.skip.Exception) as raised:
        test_canopy_shipped_blocks_are_verbatim_source_spans()
    reason = str(raised.value)
    assert "SOURCE ROOT UNREADABLE" in reason, reason
    assert "hermes-canopy" in reason and str(source_root) in reason, reason
    assert "portable digest" in reason, reason


@pytest.mark.skipif(
    not AUG177_CORPUS.exists() or not (AUG177_CORPUS / "manifest.json").exists(),
    reason="shipped hermes-canopy corpus not generated yet",
)
def test_canopy_shipped_dependson_edges_resolve_with_no_dangling_refs():
    """AC1: every emitted depends-on target is a real block id of the corpus."""
    manifest = json.loads((AUG177_CORPUS / "manifest.json").read_text(encoding="utf-8"))
    all_ids = {
        block["id"]
        for document in manifest["documents"]
        for block in document["blocks"]
    }
    emitted = 0
    for document in manifest["documents"]:
        tree = ET.parse(str(AUG177_CORPUS / document["document"]))
        for block in tree.findall(f".//{NS}section"):
            attribute = block.get("depends-on") or ""
            for target in attribute.split():
                assert target in all_ids, (
                    f"{document['source']}: {block.get('id')} depends-on={target} "
                    "is a dangling reference (AC1)"
                )
                emitted += 1
    assert emitted == manifest["totals"]["depends_edges"]


@pytest.mark.skipif(
    not AUG177_CORPUS.exists() or not (AUG177_CORPUS / "manifest.json").exists(),
    reason="shipped hermes-canopy corpus not generated yet",
)
def test_canopy_recall_query_targets_all_resolve():
    """AC3: every hermes-canopy query names a block id that really exists."""
    manifest = json.loads((AUG177_CORPUS / "manifest.json").read_text(encoding="utf-8"))
    all_ids = {
        block["id"]
        for document in manifest["documents"]
        for block in document["blocks"]
    }
    queries = recall_battery.QUERIES.get("hermes-canopy")
    assert queries and len(queries) >= 10
    for query, target in queries:
        assert target in all_ids, f"query {query!r} names unknown target {target}"
    # the key prefix must be the AUG-177 one, not the AUG-176 shared prefix
    assert recall_battery.project_key("hermes-canopy").startswith("/auger/AUG177-")
    assert recall_battery.project_key("code-factory").startswith("/auger/AUG176-")


def test_all_recall_battery_targets_resolve_against_shipped_corpora():
    """Every query target of EVERY project must exist in the shipped corpus.

    AUG-181: `run` resolves all targets up front and exits on the first unknown one, so a
    corpus regeneration that renumbers a section turns the whole battery into a single
    `SystemExit` and no hit rates at all — which is exactly what happened when the
    auger-docs corpus was regenerated after the SPEC-003 rewrite (a86d606/c529571) and
    AD-SPEC-003-XML-SPECS-REFUSAL-CONTRACT moved from -S005 to -S013. The hermes-canopy
    twin above covered only its own project; this pins the shared list too, through
    `load_blocks` — the same active-block view `resolve_targets` resolves against.
    """
    for project, queries in recall_battery.QUERIES.items():
        manifest = REPO_ROOT / "corpora" / project / "manifest.json"
        assert manifest.exists(), f"{project}: shipped manifest missing ({manifest})"
        active_ids = {block["id"] for block in recall_battery.load_blocks(project)}
        assert active_ids, f"{project}: no active blocks loaded from the shipped corpus"
        assert queries, f"{project}: no queries"
        for query, target in queries:
            assert target in active_ids, (
                f"{project}: query {query!r} names unknown target {target} — the corpus "
                f"was regenerated; repoint the target at the same section's new block id"
            )
