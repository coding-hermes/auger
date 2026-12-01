"""AUG-203: the foreman's selection-time CHD alignment — one recall, one JSON verdict line.

Contracts (`auger spec align-selection`, auger.py selection_alignment):

  * an aligned subject — the best non-superseded decision's lexical similarity
    (auger's own AUG-063 term-frequency cosine of the subject against the hit's
    content) at or above the calibrated threshold — answers verdict `align`,
    exit 0;
  * a misaligned subject answers verdict `misalign`, exit 1: a DECIDED,
    surfaceable refusal the foreman must override explicitly before dispatching;
  * every `unknown` is a typed refusal, exit 2 (AUG-075, fail-closed — a dispatch
    consumer treats rc != 0 as "do not dispatch"): blank input, a retrieval tier
    outside the calibration, an empty retrieval, no active decision among the
    hits, every hit superseded, or the substrate unreadable;
  * stdout is EXACTLY ONE machine-readable JSON line carrying row, subject,
    verdict, top_decision_ids, scores, tier and threshold — never a corpus dump,
    never invented context;
  * the substrate's fused retrieval score is NEVER compared to the threshold: it
    is rank-derived RRF (retriever agreement), not a similarity, and the recorded
    calibration shows it ranking nonsense subjects ABOVE aligned ones. The
    verdict's similarity is computed in code from the hit's own content, so a
    replay of the same recall reproduces the verdict exactly.

HERMETIC: no DuckBrain, no network. The substrate seam (recall, retrieval_tier,
supersession_for) is faked at the module seam exactly like the AUG-200
enrichment tests; one subprocess leg proves the REAL CLI's fail-closed JSON
against a deliberately unreachable substrate URL.

ch:trace row=AUG-203 spec=docs/prd/xml-spec-graph.md#2-selection-and-assembly test=tests/test_spec_selection_alignment.py evidence=evidence/AUG-203/ verdict=none:not-judged commit=none:pre-commit
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import auger  # noqa: E402  (needs REPO_ROOT on sys.path first)

THRESHOLD = auger.SELECTION_ALIGN_THRESHOLDS["semantic"]
REQUIRED_KEYS = {
    "row",
    "subject",
    "verdict",
    "top_decision_ids",
    "scores",
    "tier",
    "threshold",
}

# The hit shape the real /api/memories?q= response carries: a key under the
# project's prefix, a (rank-derived, often meaningless) score, and the row's
# OWN content — the text the verdict's similarity is computed against.
ALIGNED_CONTENT = (
    "Question: 4.43. Decision D-012: we chose Director sets assignment completion "
    "conditions; managers carry them to supervisors rather than freely replacing "
    "them. Missing replies after a configured interval escalate."
)
DISJOINT_CONTENT = (
    "Decision D-050: the verify loop produces escalations_24h{agent} whose readout "
    "is the owner-page trigger. Piano tuning happens every six months."
)


def hit(key: str, content: str, score: float = 0.5) -> dict:
    return {"key": key, "content": content, "score": score}


ALIGNED_SUBJECT = (
    "director sets assignment completion conditions managers carry them to supervisors"
)
MISALIGNED_SUBJECT = "sourdough bread recipe gluten-free"


@pytest.fixture()
def run(monkeypatch):
    """Drive `auger.main` in-process with the substrate seam faked; returns (rc, out, err, calls)."""
    call_box: dict = {"calls": []}

    def _run(*argv, hits=None, tier="semantic", raises=None, superseded=()):
        def fake_recall(ns, q, limit=5, missing_ok=False, project_id=None, timeout=60):
            call_box["calls"].append(
                {"ns": ns, "q": q, "limit": limit, "project": project_id}
            )
            if raises is not None:
                raise raises
            return list(hits or [])

        def fake_tier(timeout=60):
            return tier

        def fake_supersession(ns, decision_id):
            return (
                decision_id in superseded,
                "D-999" if decision_id in superseded else "",
            )

        monkeypatch.setattr(auger, "recall", fake_recall)
        monkeypatch.setattr(auger, "retrieval_tier", fake_tier)
        monkeypatch.setattr(auger, "supersession_for", fake_supersession)

        rc_box: dict = {}

        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc_box["rc"] = auger.main(["spec", "align-selection", *argv])
            except SystemExit as exc:  # argparse / fail-loud exits
                rc_box["rc"] = exc.code if isinstance(exc.code, int) else 1
        return (
            rc_box["rc"],
            out.getvalue(),
            err.getvalue(),
            call_box["calls"],
        )

    return _run


def parse_one_json_line(stdout: str) -> dict:
    """The stdout contract: exactly ONE line, and it is a JSON object."""
    lines = [line for line in stdout.splitlines() if line.strip()]
    assert len(lines) == 1, f"expected exactly one stdout line, got {len(lines)}"
    payload = json.loads(lines[0])
    assert isinstance(payload, dict)
    return payload


# ---------------------------------------------------------------- verdicts


def test_aligned_subject_answers_align_with_exit_zero(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/D-012", ALIGNED_CONTENT)]
    rc, out, _err, calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, hits=hits
    )
    payload = parse_one_json_line(out)
    assert rc == 0
    assert payload["verdict"] == "align"
    assert payload["top_decision_ids"] == ["D-012"]
    assert payload["scores"][0] >= THRESHOLD
    assert payload["threshold"] == THRESHOLD
    assert payload["tier"] == "semantic"
    assert payload["subject"] == ALIGNED_SUBJECT
    assert payload["row"] == "AUG-203"
    assert set(payload) == REQUIRED_KEYS


def test_misaligned_subject_answers_misalign_with_exit_one(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/D-050", DISJOINT_CONTENT)]
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", MISALIGNED_SUBJECT, hits=hits
    )
    payload = parse_one_json_line(out)
    assert rc == 1
    assert payload["verdict"] == "misalign"
    assert payload["scores"][0] < THRESHOLD


def test_the_substrate_fused_score_is_never_what_the_verdict_compares(run) -> None:
    """The RRF fused score is retriever agreement, not similarity: with a fused 1.0
    over disjoint content the verdict is still misalign, and a low fused score over
    overlapping content is still align. Recorded calibration showed nonsense
    subjects scoring at or above the aligned class on the fused scale."""
    strong_mismatch = [hit("/auger/P-CHD-SPEC-SYSTEM/D-013", DISJOINT_CONTENT, 1.0)]
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", MISALIGNED_SUBJECT, hits=strong_mismatch
    )
    assert rc == 1
    assert parse_one_json_line(out)["verdict"] == "misalign"

    weak_signal_aligned = [hit("/auger/P-CHD-SPEC-SYSTEM/D-012", ALIGNED_CONTENT, 0.1)]
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, hits=weak_signal_aligned
    )
    assert rc == 0
    assert parse_one_json_line(out)["verdict"] == "align"


def test_scores_are_the_per_hit_similarities_sorted_descending(run) -> None:
    best = hit("/auger/P-CHD-SPEC-SYSTEM/D-066", ALIGNED_CONTENT)
    weaker = hit(
        "/auger/P-CHD-SPEC-SYSTEM/D-008",
        ALIGNED_CONTENT + " entirely unrelated filler prose and zero subject tokens",
    )
    # The expected ORDER is derived from the same cosine the verb uses — this
    # test pins the wiring (one similarity per hit, sorted), not an assumption.
    sims = {
        "D-008": auger._lexical_cosine(ALIGNED_SUBJECT, weaker["content"]),
        "D-066": auger._lexical_cosine(ALIGNED_SUBJECT, best["content"]),
    }
    expected = sorted(sims, key=lambda did: -sims[did])
    hits = [weaker, best]
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, hits=hits
    )
    payload = parse_one_json_line(out)
    assert rc == 0
    assert payload["top_decision_ids"] == expected
    assert payload["scores"] == sorted(payload["scores"], reverse=True)


def test_the_exact_threshold_tie_reads_align(monkeypatch) -> None:
    """The calibrated rule is "at or above": a best similarity exactly AT the
    threshold is align (the threshold is the calibrated minimum of the aligned
    class)."""

    monkeypatch.setattr(
        auger,
        "_lexical_cosine",
        lambda _q, _c: auger.SELECTION_ALIGN_THRESHOLDS["semantic"],
    )
    payload, rc = auger.selection_alignment(
        "AUG-203",
        ALIGNED_SUBJECT,
        "semantic",
        [hit("/auger/P-CHD-SPEC-SYSTEM/D-100", "irrelevant content")],
    )
    assert rc == 0
    assert payload["verdict"] == "align"


def test_the_pure_decision_is_replayable_without_the_cli() -> None:
    hits = [
        hit("/auger/P-CHD-SPEC-SYSTEM/D-012", ALIGNED_CONTENT),
        hit(
            "/auger/P-CHD-SPEC-SYSTEM/seed",
            "project seed text",
        ),
        hit("/some/writer/row", "another writer's memory"),
    ]
    payload, rc = auger.selection_alignment(
        "AUG-203", ALIGNED_SUBJECT, "semantic", hits
    )
    assert rc == 0
    assert payload["verdict"] == "align"
    assert payload["top_decision_ids"] == ["D-012"]
    assert set(payload) == REQUIRED_KEYS


# ---------------------------------------------------------------- unknowns


def test_blank_subject_is_a_typed_unknown_and_never_recalls(run) -> None:
    rc, out, err, calls = run("--row", "AUG-203", "--subject", "   ")
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"
    assert "reason" in payload
    assert calls == []  # the ask is refused before it is performed


def test_blank_row_id_is_a_typed_unknown(run) -> None:
    rc, out, _err, calls = run("--row", "  ", "--subject", "a subject")
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"
    assert calls == []


def test_uncalibrated_tier_is_a_typed_unknown(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/D-012", ALIGNED_CONTENT)]
    rc, out, _err, _calls = run(
        "--row",
        "AUG-203",
        "--subject",
        ALIGNED_SUBJECT,
        hits=hits,
        tier="lexical",
    )
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"
    assert "lexical" in payload["reason"]


def test_an_unattributable_health_tier_is_a_typed_unknown(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/D-012", ALIGNED_CONTENT)]
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, hits=hits, tier="unknown"
    )
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"


def test_empty_retrieval_is_a_fail_closed_unknown(run) -> None:
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, hits=[]
    )
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"
    assert "empty retrieval" in payload["reason"]


def test_only_non_decision_rows_is_a_typed_unknown(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/seed", "seed text")]
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, hits=hits
    )
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"
    assert "superseded" in payload["reason"] or "non-decision" in payload["reason"]


def test_substrate_failure_is_fail_closed_and_never_an_alignment(run) -> None:
    refusal = auger.SubstrateError(
        "substrate read failed for 'auger' (status 0): transport refused"
    )
    rc, out, _err, _calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, raises=refusal
    )
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"
    assert "substrate unavailable" in payload["reason"]
    assert payload["top_decision_ids"] == []


def test_superseded_decisions_are_removed_from_the_governing_ids(run) -> None:
    hits = [
        hit("/auger/P-CHD-SPEC-SYSTEM/D-021", ALIGNED_CONTENT, 0.9),
        hit("/auger/P-CHD-SPEC-SYSTEM/D-022", ALIGNED_CONTENT.replace("a", "the")),
    ]
    rc, out, _err, _calls = run(
        "--row",
        "AUG-203",
        "--subject",
        ALIGNED_SUBJECT,
        hits=hits,
        superseded={"D-021"},
    )
    payload = parse_one_json_line(out)
    assert rc in (0, 1)
    assert payload["verdict"] == "align"
    assert "D-021" not in payload["top_decision_ids"]
    assert payload["top_decision_ids"] == ["D-022"]


def test_every_hit_superseded_is_a_typed_unknown(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/D-021", ALIGNED_CONTENT)]
    rc, out, _err, _calls = run(
        "--row",
        "AUG-203",
        "--subject",
        ALIGNED_SUBJECT,
        hits=hits,
        superseded={"D-021"},
    )
    payload = parse_one_json_line(out)
    assert rc == 2
    assert payload["verdict"] == "unknown"
    assert (
        "superseded" in payload["reason"] or "no active decision" in payload["reason"]
    )


# ---------------------------------------------------------------- the CLI surface


def test_the_cli_emits_exactly_one_json_line(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/D-012", ALIGNED_CONTENT)]
    rc, out, err, _calls = run(
        "--row", "AUG-203", "--subject", ALIGNED_SUBJECT, hits=hits
    )
    assert rc == 0
    payload = json.loads(out.strip())
    assert payload["verdict"] == "align"
    assert out.endswith("\n")
    # stdout is the product; operational noise is allowed only on stderr.
    assert len(out.strip().splitlines()) == 1


def test_the_call_shape_is_one_recall_over_the_subject(run) -> None:
    hits = [hit("/auger/P-CHD-SPEC-SYSTEM/D-012", ALIGNED_CONTENT)]
    _rc, _out, _err, calls = run(
        "--row", "AUG-200", "--subject", "task packet approval judge leg", hits=hits
    )
    assert len(calls) == 1, f"exactly one recall call, got {len(calls)}"
    assert calls[0]["q"] == "task packet approval judge leg"
    assert calls[0]["project"] == "P-CHD-SPEC-SYSTEM"
    assert calls[0]["limit"] == 5


# ---------------------------------------------------------------- subprocess leg


def test_the_real_cli_fails_closed_with_one_json_line_on_an_unreachable_substrate(
    tmp_path: Path,
) -> None:
    """A deliberately unreachable substrate: the REAL binary answers with a typed
    `unknown` on its single stdout line and a non-zero exit — the fail-closed
    contract (AC4) in the shape the dispatch plane actually reads."""
    env = dict(os.environ)
    env["DUCKBRAIN_URL"] = "http://127.0.0.1:9/"
    env.pop("AUGER_NS", None)
    proc = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "auger.py"),
            "spec",
            "align-selection",
            "--row",
            "AUG-203",
            "--subject",
            ALIGNED_SUBJECT,
        ],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        env=env,
        timeout=120,
    )
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    assert len(lines) == 1, f"exactly one stdout line expected, got {lines!r}"
    payload = json.loads(lines[0])
    assert proc.returncode == 2
    assert payload["verdict"] == "unknown"
    assert "reason" in payload
    assert payload["top_decision_ids"] == []
    assert payload["row"] == "AUG-203"
    assert payload["subject"] == ALIGNED_SUBJECT


# ---------------------------------------------------------------- the -p of recall


@pytest.fixture()
def recall_record(monkeypatch):
    """A fake cmd_recall seam: `main` parses and dispatches; we record the args."""
    calls: list = []
    monkeypatch.setattr(
        auger,
        "retrieval_tier",
        lambda timeout=60: "semantic",
    )
    monkeypatch.setattr(
        auger,
        "supersession_for",
        lambda ns, decision_id: (False, ""),
    )

    def fake_recall(ns, q, limit=5, missing_ok=False, project_id=None, timeout=60):
        calls.append({"ns": ns, "q": q, "limit": limit, "project": project_id})
        return [
            {
                "key": f"/auger/{project_id}/D-012",
                "score": 0.5,
                "content": "Decision D-012 content.",
            }
        ]

    monkeypatch.setattr(auger, "recall", fake_recall)
    return calls


def test_recall_honors_p_after_the_subcommand(monkeypatch, recall_record) -> None:
    """AC2 names the row-attached shape: `python3 auger.py recall -p PROJECT "<subject>"`.
    With AUG-203 the -p now parses at the recall subcommand too, and its value
    reaches the same surface the enrichment verb reads."""
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = auger.main(
            ["recall", "-p", "P-CHD-SPEC-SYSTEM", "task packet approval judge leg"]
        )
    assert rc == 0
    assert len(recall_record) == 1
    assert recall_record[0]["project"] == "P-CHD-SPEC-SYSTEM"
    assert recall_record[0]["q"] == "task packet approval judge leg"


def test_recall_keeps_a_top_level_p_before_the_subcommand(
    monkeypatch, recall_record
) -> None:
    """The SUPPRESS default on the subcommand copy is load-bearing: the subcommand
    must not stomp a value given before `recall` with its own default."""
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = auger.main(["-p", "P-TOP", "recall", "task packet approval judge leg"])
    assert rc == 0
    assert recall_record[0]["project"] == "P-TOP"


def test_a_suppress_default_never_writes_the_attribute() -> None:
    """The SUPPRESS copy must not add a fresh project_id to the parse result when it
    is not provided — that is what would have stomped the top-level value. The
    exact seam the recall subparser carries is pinned on a bare parser of the
    same shape."""
    import argparse

    s = argparse.ArgumentParser()
    s.add_argument("query")
    s.add_argument("--project-id", "-p", dest="project_id", default=argparse.SUPPRESS)
    ns = s.parse_args(["hello"])
    assert not hasattr(ns, "project_id")
