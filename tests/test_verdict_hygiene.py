"""Verdict-hygiene regression tests (AUG-158 / AUG-159).

Two tier1 reds from the 2026-11-08 GitReins verdict (b15d6edc) that had nothing to do
with the judged change but blocked EVERY verdict in this repo:

* AUG-158 — the repo gate's lint arm grades only ``auger.py``, while gitreins' tier1
  lint grades ALL tracked python. A committed evidence probe carrying an unused import
  (``evidence/sg8/arm_bite_probe.py:19``) turned every verdict's lint arm red.
* AUG-159 — the ``sk-api-key`` gitleaks rule had no left boundary, so the repo's own
  error-code literal ``task-invalid-acceptance-ref`` (whose tail reads ``sk-`` + 23
  chars) fired it five-plus times per scan.

Both tests FAIL on the pre-fix tree and PASS after it. They are offline by design:
no live DuckBrain substrate, and gitleaks itself is never shelled out to from the
unit test (the real-binary catch proof is a documented manual step in the row's
evidence dir, not a flaky network/tool dependency here).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib

import pytest

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GATE = REPO_ROOT / "tests" / "gate.sh"
GITLEAKS_TOML = REPO_ROOT / ".gitleaks.toml"

# The error-code literal carried by auger.py / tests / the board JSONL. Its tail is
# exactly what the old rule matched; the boundary fix must keep refusing it.
ERROR_CODE_LITERAL = "task-invalid-acceptance-ref"
# A real-shaped key: "sk-" + 32 alphanumerics.
FAKE_KEY = "sk-" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6"


def _sk_api_key_rule_regex() -> str:
    """Return the regex of the sk-api-key rule from .gitleaks.toml."""
    data = tomllib.loads(GITLEAKS_TOML.read_text(encoding="utf-8"))
    rules = [r for r in data.get("rules", []) if r.get("id") == "sk-api-key"]
    assert rules, "the sk-api-key rule vanished from .gitleaks.toml — it must exist"
    return rules[0]["regex"]


class TestGitleaksLeftBoundary:
    """AUG-159: the sk-api-key rule needs a LEFT boundary, not a path allowlist."""

    def test_rule_regex_has_no_lookbehind(self):
        rx = _sk_api_key_rule_regex()
        # RE2 (gitleaks' engine) rejects lookbehinds/lookaheads outright — a Python
        # dialect pattern would make the whole config unloadable there. Non-capturing
        # groups (?:...) are fine and are in fact the fix's boundary.
        for dialect in ("(?<", "(?=", "(?!"):
            assert dialect not in rx, (
                f"Python/PCRE dialect {dialect} in sk-api-key regex: {rx}"
            )

    def test_error_code_literal_does_not_match(self):
        rx = _sk_api_key_rule_regex()
        # bare literal
        assert re.search(rx, ERROR_CODE_LITERAL) is None, (
            "sk-api-key still fires inside the repo's own error-code literal"
        )
        # the literal embedded in realistic contexts (JSONL line, python source)
        for context in (
            f'{{"code": "{ERROR_CODE_LITERAL}"}}',
            f'raise SpecError("{ERROR_CODE_LITERAL}")',
            f"# hint: {ERROR_CODE_LITERAL} means the acceptance ref is dangling",
        ):
            assert re.search(rx, context) is None, f"false positive in: {context!r}"

    def test_real_shaped_key_still_matches(self):
        rx = _sk_api_key_rule_regex()
        # at start of input (the ^ alternative)
        assert re.search(rx, FAKE_KEY) is not None
        # mid-text after a non-alphanumeric delimiter
        assert re.search(rx, f"OPENROUTER_API_KEY={FAKE_KEY}") is not None
        # and after whitespace
        assert re.search(rx, f"key {FAKE_KEY}") is not None

    def test_quoted_literal_is_allowlisted_but_key_is_not(self):
        # The board prose / evidence transcripts quote the literal after a boundary
        # char (e.g. "('.sk-invalid-acceptance-ref'"), which the left boundary alone
        # still flags. The config carries a value allowlist for that ONE literal;
        # simulate gitleaks' net verdict (rule match MINUS allowlist match).
        rx = _sk_api_key_rule_regex()
        quoted = "'.sk-invalid-acceptance-ref'"
        rule_match = re.search(rx, quoted)
        assert rule_match is not None, (
            "left boundary unexpectedly refuses the quoted form"
        )
        allowlist = tomllib.loads(GITLEAKS_TOML.read_text(encoding="utf-8")).get(
            "allowlist", {}
        )
        allowlist_rx = allowlist.get("regexes", [])
        assert allowlist_rx, "value allowlist for the error-code literal vanished"
        assert any(re.search(p, rule_match.group(0)) for p in allowlist_rx), (
            "the quoted error-code literal is no longer allowlisted — tier1 secrets goes red"
        )
        # and a real-shaped key is NEVER covered by the allowlist
        assert not any(re.search(p, FAKE_KEY) for p in allowlist_rx)


class TestLintScopeMatchesTier1:
    """AUG-158: everything gitreins' tier1 lints, the repo must lint too."""

    def test_gate_arm_names_verdict_hygiene(self):
        # The pytest arm list in tests/gate.sh is hand-maintained and re-narrows
        # silently; this file is only enforced if the arm names it.
        assert "tests/test_verdict_hygiene.py" in GATE.read_text(encoding="utf-8"), (
            "tests/gate.sh's pytest arm no longer names tests/test_verdict_hygiene.py"
        )

    def test_all_tracked_python_is_ruff_clean(self):
        ruff = shutil.which("ruff")
        if ruff is None:
            # ~/.local/bin may not be on PATH under every runner — try the pinned spot.
            pinned = Path("/home/kara/.local/bin/ruff")
            if pinned.exists():
                ruff = str(pinned)
        if ruff is None:
            import pytest

            pytest.skip(
                "ruff not found on PATH or ~/.local/bin — lint scope NOT checked"
            )
        tracked = subprocess.run(
            ["git", "ls-files", "*.py"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        assert tracked, (
            "git ls-files returned no python files — run from a repo checkout"
        )
        proc = subprocess.run(
            [ruff, "check", "--force-exclude", *tracked],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, (
            "ruff over ALL tracked python is red (gitreins tier1 lints exactly this scope):\n"
            f"{proc.stdout}\n{proc.stderr}"
        )


# Synthetic by construction: matches the sk-api-key shape so gitleaks must fire
# on it, and all-zeros-plus-label means it can never authenticate anywhere.
# Concatenated (same pattern as FAKE_KEY above) so the contiguous literal never
# appears in this source file — the guard's gitleaks lane scans staged files.
# It is the only secret-shaped literal this module writes to disk.
SYNTHETIC_LOG_CANARY = "sk-" + "0000-synthetic-canary-not-a-real-key-0000"


class TestLogFilesAreSecretScanned:
    """Incident 2026-12-13: .gitleaks.toml carried a blanket ``.*\\.log`` path
    exemption that turned secret scanning off for every tracked log, so a real,
    since-revoked API key sat unnoticed in two AUG-161 evidence transcripts
    (a pytest env-dump under DEEPSEEK_DUCKBRAIN_SYNC_API_KEY). These tests pin
    the remediation: the exemption stays gone, the leaked transcripts stay
    untracked, tracked logs carry no key-shaped literals, and the scanner
    provably catches a secret-shaped literal in a ``.log`` file.
    """

    REMOVED_LOGS = (
        "evidence/AUG-161/prefix/test_auger.rel.log",
        "evidence/AUG-161/prefix/test_spec_alignment_check.rel.log",
    )

    @staticmethod
    def _allowlist_paths() -> list[str]:
        data = tomllib.loads(GITLEAKS_TOML.read_text(encoding="utf-8"))
        return data.get("allowlist", {}).get("paths", [])

    @staticmethod
    def _gitleaks_binary() -> str | None:
        found = shutil.which("gitleaks")
        if found:
            return found
        pinned = Path("/home/kara/.local/bin/gitleaks")
        return str(pinned) if pinned.exists() else None

    @staticmethod
    def _write_log_fixture(base: Path) -> None:
        # The incident shape: a key inside an environment dump written to a
        # .log file; run.txt is the non-log control for the same canary.
        (base / "run.log").write_text(
            f"env = {{'EXAMPLE_API_KEY': '{SYNTHETIC_LOG_CANARY}', 'HOME': '/x'}}\n",
            encoding="utf-8",
        )
        (base / "run.txt").write_text(f"key {SYNTHETIC_LOG_CANARY}\n", encoding="utf-8")

    @staticmethod
    def _scan(base: Path, config: Path, gitleaks: str) -> tuple[int, list[str]]:
        report = base / "report.json"
        proc = subprocess.run(
            [
                gitleaks,
                "detect",
                "--no-git",
                "--source",
                str(base),
                "--redact",
                "-c",
                str(config),
                "--report-format",
                "json",
                "--report-path",
                str(report),
            ],
            capture_output=True,
            text=True,
            timeout=180,
        )
        files: list[str] = []
        if report.exists():
            files = sorted(
                {f["File"] for f in json.loads(report.read_text(encoding="utf-8"))}
            )
        return proc.returncode, files

    def test_no_broad_log_path_exemption(self):
        # Any path pattern that exempts a GENERIC log path re-opens the hole
        # this incident walked through. Specific-file exemptions stay legal.
        for sentinel in ("incident/run.log", "logs/run.log"):
            for pattern in self._allowlist_paths():
                assert re.search(pattern, sentinel) is None, (
                    f"allowlist path {pattern!r} exempts generic log {sentinel!r}"
                )

    def test_leaked_evidence_logs_are_untracked(self):
        for rel in self.REMOVED_LOGS:
            proc = subprocess.run(
                ["git", "ls-files", "--error-unmatch", rel],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
            )
            assert proc.returncode != 0, (
                f"{rel} is tracked again — the leak remediation was undone"
            )

    def test_tracked_log_files_carry_no_key_shaped_literals(self):
        """Offline net verdict (custom rules minus the value allowlist) over
        every tracked ``*.log`` file: the incident class must stay empty."""
        data = tomllib.loads(GITLEAKS_TOML.read_text(encoding="utf-8"))
        rules = [(r["id"], r["regex"]) for r in data.get("rules", [])]
        allow = data.get("allowlist", {}).get("regexes", [])
        proc = subprocess.run(
            ["git", "ls-files", "*.log"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        tracked_logs = proc.stdout.split()
        assert tracked_logs, "no tracked .log files — incident scope misread"
        offenders = []
        for rel in tracked_logs:
            text = (REPO_ROOT / rel).read_text(encoding="utf-8", errors="replace")
            for rid, rx in rules:
                for m in re.finditer(rx, text):
                    if any(re.search(a, m.group(0)) for a in allow):
                        continue
                    offenders.append(f"{rel} [{rid}]")
        assert not offenders, "key-shaped literals in tracked .log files: " + ", ".join(
            offenders
        )

    def test_gitleaks_detects_synthetic_secret_in_log(self):
        gitleaks = self._gitleaks_binary()
        if gitleaks is None:
            pytest.skip("gitleaks binary not found — live detection proof skipped")
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            self._write_log_fixture(base)
            rc, files = self._scan(base, GITLEAKS_TOML, gitleaks)
        assert rc == 1, (
            f"gitleaks did not flag a synthetic key in a .log fixture (rc={rc})"
        )
        assert any(f.endswith("run.log") for f in files), (
            f".log fixture not scanned: {files}"
        )
        assert any(f.endswith("run.txt") for f in files), (
            f"non-log control fixture not scanned: {files}"
        )

    def test_pre_fix_exemption_really_did_miss_the_log(self):
        """Red/green control for the incident: restoring the blanket
        ``.*\\.log`` exemption must return the SAME fixture to blind on run.log
        while run.txt still fires — proving the exemption, not the rule, was
        the leak path."""
        gitleaks = self._gitleaks_binary()
        if gitleaks is None:
            pytest.skip("gitleaks binary not found — live detection proof skipped")
        text = GITLEAKS_TOML.read_text(encoding="utf-8")
        assert "'''.*\\.log'''" not in text, "the broad exemption is back"
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            self._write_log_fixture(base)
            cfg = base / "with-log-exemption.toml"
            cfg.write_text(
                text.replace("paths = [", "paths = [\n  '''.*\\.log''',", 1),
                encoding="utf-8",
            )
            rc, files = self._scan(base, cfg, gitleaks)
        assert [f for f in files if f.endswith("run.log")] == [], (
            f"exemption control: run.log still flagged under the blanket "
            f"exemption: {files}"
        )
        assert any(f.endswith("run.txt") for f in files), (
            f"exemption control: non-log control not flagged at all: {files} (rc={rc})"
        )


if __name__ == "__main__":
    sys.exit(0)
