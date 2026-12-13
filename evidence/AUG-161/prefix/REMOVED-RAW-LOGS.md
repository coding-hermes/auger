# Removed raw logs — incident remediation (2026-12-13)

The two pre-fix relative-PATH transcripts of this directory were removed from the
tracked tree on 2026-12-13 because each contained a real, since-revoked API key
inside pytest output: the runner's `DEEPSEEK_DUCKBRAIN_SYNC_API_KEY` leaked into a
test's environment dump, and the transcript carried that line (1 occurrence in
`test_auger.rel.log`, 19 in `test_spec_alignment_check.rel.log`).

They went undetected because `.gitleaks.toml` carried a blanket `.*\.log` path
exemption that turned secret scanning off for every tracked log. The exemption
is removed in the same remediation: every tracked `.log` file is secret-scanned
from now on. The key itself was revoked before this cleanup, and its value is
deliberately not quoted anywhere in this repository.

Removed:

- `evidence/AUG-161/prefix/test_auger.rel.log`
- `evidence/AUG-161/prefix/test_spec_alignment_check.rel.log`

Deliberately kept (useful, and scan-clean under the fixed config):

- `summary-prefix.txt` — paired rel/abs per-file counts, rc lines and timings for
  every run in this battery. This is the analysis-grade content of the removed
  transcripts; nothing needed for the AUG-161 conclusions was lost.
- all `*.abs.log` counterparts and the whole `postfix/` transcript set —
  the env-dump defect was already fixed by AUG-161 and those files are clean.
- `audit-scripts/make_summary.py` and `audit-scripts/prefix_paired.sh` — kept as
  provenance for the surviving summaries. `make_summary.py` reads the summary
  files, not the removed logs; `prefix_paired.sh` is the generator that wrote
  them and is retained as historical record.

Remaining, owner-decision-only: the removed blobs still exist in git history
(introduced by cb97480, AUG-161). Purging them requires a history rewrite, which
was explicitly out of scope for this fix. The regression tests in
`tests/test_verdict_hygiene.py::TestLogFilesAreSecretScanned` pin the exemption
removal, the untracked state of these two paths, and the fact that gitleaks now
catches a secret-shaped literal in a `.log` file.
