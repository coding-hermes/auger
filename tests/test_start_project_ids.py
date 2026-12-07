"""AUG-223: the project id mint collides inside one wall-clock second.

Before the fix, two sequential `auger start` calls in the same UTC second minted
the same ``P-<UTC second>`` id; the second seed was lost as DuckBrain's raw 409
(``Duplicate primary key ... DUPLICATE_KEY``). These cases pin the mint retry and
the typed refusal for an explicit --id that already exists.
"""

from __future__ import annotations

import pathlib

import pytest

import auger
from conftest import REPO_ROOT, run_cli, run_cli_exit

GATE = pathlib.Path(REPO_ROOT) / "tests" / "gate.sh"


def test_gate_arm_names_start_project_ids():
    # The pytest arm in tests/gate.sh is hand-maintained; this file is only
    # enforced in the full gate if the arm names it.
    assert "tests/test_start_project_ids.py" in GATE.read_text(encoding="utf-8")


def test_project_row_mint_suffixes_once_on_duplicate_key():
    """A 409 duplicate-key mint is retried with a -N suffix; other failures stay loud."""
    calls: list[str] = []

    def fake_insert(ns, table, rows):
        row = rows[0] if isinstance(rows, list) else rows
        calls.append(str(row["id"]))
        if len(calls) == 1:
            raise SystemExit(
                "insert project failed (409): {'error': 'Duplicate primary key for table "
                "project: id=P-20261202165020 already exists', 'code': 'DUPLICATE_KEY'}"
            )
        return {"table": table, "row": [rows] if isinstance(rows, dict) else rows}

    saved = auger.insert
    auger.insert = fake_insert
    try:
        result = auger._insert_project_row("auger-unit-223", {"id": "P-20261202165020"})
    finally:
        auger.insert = saved

    assert calls == ["P-20261202165020", "P-20261202165020-1"], calls
    assert result["row"][0]["id"] == "P-20261202165020-1", result


def test_project_row_mint_refuses_non_duplicate_failures():
    """A non-duplicate failure is never swallowed into a retry."""

    def fake_insert(ns, table, rows):
        raise SystemExit(
            "insert project failed (503): namespace write lock held by pid 7"
        )

    saved_insert, saved_select = auger.insert, auger.select
    auger.insert = fake_insert
    auger.select = lambda *a, **k: []
    try:
        with pytest.raises(SystemExit, match="namespace write lock held by pid 7"):
            auger._insert_project_row("auger-unit-223", {"id": "P-LOCK"})
    finally:
        auger.insert, auger.select = saved_insert, saved_select


def test_start_refuses_an_existing_explicit_id(monkeypatch):
    """An explicit --id that already exists is a typed refusal, not the raw substrate dump."""
    insert_calls: list = []
    monkeypatch.setattr(auger, "select", lambda *args, **kwargs: [])
    monkeypatch.setattr(
        auger,
        "select_or_empty",
        lambda *args, **kwargs: [{"id": "P-FIXED", "name": "old-project"}],
    )
    monkeypatch.setattr(
        auger,
        "insert",
        lambda ns_, table, rows: insert_calls.append((ns_, table, rows)) or {},
    )

    rc, message, out = run_cli_exit(
        ["-n", "auger-unit-223", "start", "--id", "P-FIXED", "--name", "second"]
    )

    assert rc != 0, message + out
    assert "refused: project id 'P-FIXED' already exists" in message + out, (
        message + out
    )
    assert "'old-project'" in message + out, message + out
    assert "Duplicate primary key" not in message + out, message + out
    assert "DUPLICATE_KEY" not in message + out, message + out
    assert insert_calls == []


def test_start_survives_two_mints_in_one_second(monkeypatch):
    """Two starts inside the same wall-clock second both register a distinct project."""
    ids_seen: list[str] = []
    attempt = {"n": 0}

    def fake_insert(ns, table, rows):
        row = rows[0] if isinstance(rows, list) else rows
        attempt["n"] += 1
        if attempt["n"] % 2:
            raise SystemExit(
                "insert project failed (409): {'error': 'Duplicate primary key for table "
                "project: id=P-1720000000 already exists', 'code': 'DUPLICATE_KEY'}"
            )
        ids_seen.append(str(row["id"]))
        return {"table": table, "row": [[row]]}

    monkeypatch.setattr(auger, "select", lambda *args, **kwargs: [])
    monkeypatch.setattr(auger, "select_or_empty", lambda *args, **kwargs: [])
    monkeypatch.setattr(auger, "remember", lambda *args, **kwargs: {})
    monkeypatch.setattr(auger, "retrieval_tier", lambda: None)
    monkeypatch.setattr(auger, "embed_claim", lambda tier: "")
    monkeypatch.setattr(auger, "insert", fake_insert)

    for n in range(2):
        attempt["n"] = 2 * n  # every start starts from a fresh collision
        rc, out = run_cli(["-n", "auger-unit-223", "start", "--id", f"P-1720000000{n}"])
        assert rc == 0, out
        assert f"project P-1720000000{n}-1" in out, out
    assert ids_seen == ["P-17200000000-1", "P-17200000001-1"], ids_seen
