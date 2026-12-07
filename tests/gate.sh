#!/usr/bin/env bash
# The repo's real quality gate. Verifies the module parses, lints, and that the
# end-to-end smoke loop passes against a live throwaway DuckBrain namespace.
#
#   bash tests/gate.sh
#
# CI: `AUGER_CI=1` (set by .github/workflows/ci.yml) marks a GitHub-hosted runner with NO live
# DuckBrain and NO JEV key. It is accepted only when GITHUB_ACTIONS or CI also identifies a real
# runner. On a development host, a leaked AUGER_CI=1 fails before syntax/tests instead of silently
# downgrading the gate. The arms that need live services then SKIP OUT LOUD — named here and
# repeated in the closing summary — instead of failing the job. A green CI run therefore means
# "syntax + lint + the tests that need no live API passed"; it never means the live arms passed.
# Nothing is dropped silently: every skip prints a `SKIPPED [<arm>]: <why>` line.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$HERE"

runner_marker_present(){
  if [ "${GITHUB_ACTIONS:-}" = "true" ]; then
    return 0
  fi
  case "${CI:-}" in
    1|true|TRUE|yes|YES) return 0 ;;
  esac
  return 1
}

select_gate_mode(){
  case "${AUGER_CI:-0}" in
    1)
      if runner_marker_present; then
        printf '%s\n' "hosted-ci-skip"
      else
        echo "ERROR: refusing AUGER_CI=1 downgrade on a non-runner host; require GITHUB_ACTIONS=true or CI=1/true." >&2
        return 2
      fi
      ;;
    0|'') printf '%s\n' "live" ;;
    *)
      echo "ERROR: AUGER_CI must be 0 or 1 (got ${AUGER_CI})" >&2
      return 2
      ;;
  esac
}

GATE_MODE="$(select_gate_mode)" || exit $?
if [ "${GATE_MODE_ONLY:-0}" = "1" ]; then
  echo "gate mode: $GATE_MODE"
  exit 0
fi

# Prefer the checkout's environment, including for Python subprocesses in tests.
GATE_PYTHON=""
for candidate in "$HERE/.venv/bin/python" "$HERE/venv/bin/python"; do
  if [ -x "$candidate" ]; then
    GATE_PYTHON="$candidate"
    PATH="$(dirname "$candidate"):$PATH"
    export PATH
    break
  fi
done
if [ -z "$GATE_PYTHON" ]; then
  GATE_PYTHON="$(command -v python3 || true)"
fi
echo "gate pytest interpreter: ${GATE_PYTHON:-unavailable}"

# AUG-197 (AC1): attribute a killed pytest arm. The gate exports the progress file the
# suite's conftest appends every test's start/report JSON line to (writing is a no-op
# when the variable is unset, so a plain `pytest` run pays nothing); on a budget
# overrun the gate reads it back and names the test IN FLIGHT at the kill, in place
# of the unattributed `first_failing_test: none detected` shape measured on this
# host. CI runners get the same attribution for free.
export AUGER_GATE_PROGRESS_FILE
AUGER_GATE_PROGRESS_FILE="$(mktemp "${TMPDIR:-/tmp}/auger-gate-pytest-progress.XXXXXX")" || AUGER_GATE_PROGRESS_FILE=""

require_live_prerequisites(){
  [ "$GATE_MODE" = "live" ] || return 0
  if [ -z "${DUCKBRAIN_URL:-}" ]; then
    echo "ERROR: DuckBrain URL missing — set DUCKBRAIN_URL before running the live gate (or use AUGER_CI=1 on hosted CI)." >&2
    return 1
  fi
  if [ -z "${DUCKBRAIN_API_KEY:-}" ] &&
     [ ! -s "$HOME/.duckbrain/foreman-status.token" ] &&
     [ ! -s "$HOME/.duckbrain/token" ]; then
    echo "ERROR: DuckBrain API key missing — set DUCKBRAIN_API_KEY or provide ~/.duckbrain/foreman-status.token before running the live gate." >&2
    return 1
  fi
  if [ -z "${OPENROUTER_API_KEY:-}" ] && [ -z "${OR_API_KEY:-}" ] &&
     ! grep -qE 'sk-or-v1-[A-Za-z0-9_-]{20,}' "$HOME/.hermes/.env" 2>/dev/null; then
    echo "ERROR: JEV/OpenRouter key missing — set OPENROUTER_API_KEY or OR_API_KEY, or provide a key in ~/.hermes/.env before running the live gate." >&2
    return 1
  fi
}
if ! require_live_prerequisites; then
  exit 2
fi

# INT-GITREINS-20260927-01: doc-only fast path.
# Skip pytest + e2e smoke only when all changed files are documentation.
# Prefer staged files, then GATE_BASE..HEAD, then merge-base(origin/main)..HEAD
# for a divergent HEAD, falling back to HEAD~1..HEAD. Empty diffs run full.
# The docs-check arm still runs; GATE_FULL=1 forces the full gate.
DOC_ONLY=0
if [ "${GATE_FULL:-0}" != "1" ]; then
  # Staged files describe the pending pre-commit change, not a committed wave.
  CHANGED=""
  if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    STAGED="$(git diff --cached --name-only 2>/dev/null)"
    if [ -n "$STAGED" ]; then
      CHANGED="$STAGED"
    elif [ -n "${GATE_BASE:-}" ]; then
      CHANGED="$(git diff --name-only "$GATE_BASE" HEAD 2>/dev/null)" || CHANGED=""
    elif git rev-parse --verify origin/main >/dev/null 2>&1; then
      if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
        BASE="$(git merge-base HEAD origin/main 2>/dev/null)" || BASE=""
        if [ -n "$BASE" ]; then
          CHANGED="$(git diff --name-only "$BASE" HEAD 2>/dev/null)" || CHANGED=""
        fi
      fi
      # HEAD at origin/main has no known unreviewed range: run the full gate.
    elif git rev-parse HEAD~1 >/dev/null 2>&1; then
      CHANGED="$(git diff --name-only HEAD~1 HEAD 2>/dev/null)" || CHANGED=""
    fi
  fi
  if [ -n "$CHANGED" ]; then
    # If ANY changed file is NOT a doc file, run the full gate
    NON_DOC="$(echo "$CHANGED" | grep -vE '^(README\.md|CHANGELOG\.md|docs/|.*\.md$|LICENSE|\.gitignore)' || true)"
    if [ -z "$NON_DOC" ]; then
      DOC_ONLY=1
    fi
  fi
fi

if [ "$DOC_ONLY" = "1" ]; then
  echo "== gate mode: DOC-ONLY fast path (skipping pytest + e2e smoke) =="
else
  echo "== gate mode: FULL gate =="
fi

SKIPPED=""
# AUG-130: a skip is not always acceptable. `SKIPPED` records every arm that did
# not run; `REQUIRED_SKIPPED` records the ones whose absence means the change was
# never tested at all (no interpreter with pytest, no linter, no parity inputs).
# Before this split the gate printed "arms SKIPPED: pytest" and still ended in
# "GATE PASS", so a host whose python3 simply could not import pytest graded the
# whole 415-test suite as passing — twice, measured on this host. A gate that
# reports PASS for work it did not do is worse than no gate: it is a false
# record. Required skips now fail the run unless AUGER_ALLOW_SKIPPED_ARMS=1
# explicitly accepts a DEGRADED pass that names them.
REQUIRED_SKIPPED=""
SUBSTANTIVE_GREEN=0
LIVE_ARMS_RAN=0
LIVE_ARMS_SKIPPED=0
LIVE_SKIPPED=""
skip_arm(){ SKIPPED="${SKIPPED}${SKIPPED:+, }$1"; echo "  SKIPPED [$1]: $2"; }
# An arm whose absence voids the coverage claim. Deliberately NOT used for the
# doc-only fast path or for the live arms the hosted-CI mode is built to skip:
# those are declared, accepted modes, not missing coverage.
skip_required_arm(){
  REQUIRED_SKIPPED="${REQUIRED_SKIPPED}${REQUIRED_SKIPPED:+, }$1"
  skip_arm "$1" "$2"
}
run_live_arm(){ LIVE_ARMS_RAN=$((LIVE_ARMS_RAN + 1)); }
skip_live_arm(){
  LIVE_ARMS_SKIPPED=$((LIVE_ARMS_SKIPPED + 1))
  LIVE_SKIPPED="${LIVE_SKIPPED}${LIVE_SKIPPED:+, }$1"
  skip_arm "$1" "$2"
}

# AUG-081: pytest runs as the leader of its OWN SESSION, so the wrapper's
# TERM (at budget) and SIGKILL (after --kill-after) reach it no matter how
# the gate's parent died — a gateway drain, tick death, or dropped ssh no
# longer leaves orphaned pytest children running forever against the shared
# DuckBrain substrate (2026-09-25 incident: two 6h-old orphans poisoned a
# guard run that had nothing to do with their diff). On overrun (exit 124)
# the gate fails LOUDLY naming the arm; a plain pytest failure propagates
# as before.
# RELEASE-017: the default was 1200s against a ~1170s measured wall on a QUIET
# host (REVIEW-AUGER-005, commit 8a9de98: "GATE PASS rc=0, ~19.5min wall"),
# i.e. ~30s of headroom — so under ordinary fleet load the arm died on its own
# budget, not on a test failure (guard-20261022T215539.703096Z.log: "GATE
# TIMEOUT: the pytest arm exceeded 1200s" with three concurrent pytest
# batteries running), and contributors were pushed to --no-verify on trees CI
# passes. The inner budget must also stay well inside .gitreins/config.yaml's
# outer test_timeout/hook_timeout, or the outer raises never take effect.
# 2400s = 2x the measured wall (~1170s), leaving ~1230s for load-induced
# slowdown. Override with AUGER_GATE_PYTEST_BUDGET when a soak run needs more.
run_pytest_arm(){
  local budget="${AUGER_GATE_PYTEST_BUDGET:-2400s}"
  local kill_after="${AUGER_GATE_PYTEST_KILL_AFTER:-30s}"
  local rc=0
  # AUG-211 (AC2): LOCK-ATTRIBUTED skip-count bound for this arm. The AUG-209
  # typed-contention skips are the right per-test answer, but a chronic 503
  # SERIALIZER_LOCKED storm can convert dozens of tests into skips while the
  # battery still exits 0 "green". The arm's output is therefore captured (-rs
  # so every attributed skip prints its REASON) and its lock-attributed skip
  # count graded against this ceiling (at-or-below passes) by
  # scripts/gate_skip_bound.py; a storm past the ceiling fails the gate LOUDLY.
  # Ceiling: 10 LOCK-attributed skips. Other skips (hosted-CI live-arm skips,
  # unrelated foreign-leg contention) are OUT of scope and never trip the
  # bound. Raise only with AUGER_GATE_SKIP_CEILING and a named reason.
  local skip_ceiling="${AUGER_GATE_SKIP_CEILING:-10}"
  local pytest_out
  pytest_out="$(mktemp "${TMPDIR:-/tmp}/auger-gate-pytest-out.XXXXXX")" || pytest_out=""
  if [ -z "$pytest_out" ]; then
    echo "AUG-211: could not create the pytest output capture — the skip-count bound is UNPROVEN for this run" >&2
  fi
  # tests/test_xml_specs.py (AUG-118): the XML spec corpus suite — hermetic (no DuckBrain, no JEV),
  # so it runs in the hosted-CI mode too. Named here so the guard's test command (`bash tests/gate.sh`)
  # cannot silently stop covering the XML surface.
  # tests/test_verification_graph.py (AUG-123): the literal acceptance proofs for typed test/verification
  # obligations. tests/test_usage_skill.py: the usage-skill doc contract. Both were written as proofs but
  # were NOT in this list, so neither CI nor the guard ever ran them and a real red sat on main unnoticed.
  # tests/test_teardown_resilience.py (AUG-131): the teardown retry contract — hermetic, ~2s, and it
  # guards the leak audit that, twice in a row, blocked a board commit on 2026-11-03.
  # tests/test_spec_validators_agree.py (AUG-134) and tests/test_spec_validate_obligations.py
  # (AUG-132): the one-verdict contract for the XML surface. Both drive `auger spec ...` as a
  # subprocess over every fixture corpus, so they are named here for the same reason as the other
  # XML proofs: a file outside this list is never executed by CI or the guard.
  # tests/test_xsd_conformance.py (AUG-125/AUG-133): the published XSD is loaded with a real XSD 1.0
  # processor (lxml) and every corpus is graded against it — the fixture corpus, the mutation check
  # that a processor-rejected facet fails the suite, the attribute inventory derived from auger.py's
  # AST, and the fail-closed proof for a host with no processor. Same rule: unlisted means unrun.
  # tests/test_spec_check_node_list.py (AUG-152): `spec check`'s reported node list covers
  # every resolvable block KIND — acceptance included (SPEC-VERBS-SELECTION-AC1) — the node
  # set is pinned against the corpus census by kind, and the typed ref rules still refuse
  # an acceptance-only dangling target. Hermetic (~1s).
  # tests/test_spec_repository_root.py (AUG-127): test obligations resolve in the CONSUMING
  # repository, not in auger's own checkout — proved from throwaway git repositories built inside a
  # tmp dir (AC1 consumer corpus, AC2 tracked-then-deleted, AC3 --repo-root, AC4 untracked and
  # escaping paths). Hermetic (~2s, no DuckBrain). Its own `test_gate_arm_runs_this_file` fails if
  # this list drops any of the XML proof files, so the arm cannot quietly narrow again.
  # tests/test_spec_obligation_gate.py (AUG-150): the obligation gate keys on the POINTER, not on
  # one spelling — a fixture pair that differs only in whether `type="test"` or `method="test"`
  # carries the word test (plus a variant carrying neither) is refused for a missing path, a
  # method-only corpus is NOT over-blocked, the authored corpus is graded after every `type="test"`
  # is stripped, and mutating one cited path in a copy of `specs/` refuses. Hermetic (~3s).
  # tests/test_spec_decision_ref.py (AUG-138): the typed `decision-ref` edge into DuckBrain records
  # — resolved in the namespace the caller names, refused when the record is absent, reported when
  # it is superseded, a named substrate error when the ledger cannot answer, and zero mutating
  # requests on the read path. The hermetic arms replace the transport; the two live arms use the
  # session's disposable `auger-pytest-<tag>-` namespace and skip loudly without a substrate.
  # tests/test_spec_rollback.py (AUG-143): the rollback declaration — a closed vocabulary in the
  # code AND in the loaded grammar, a `tracked-test` claim refused unless the block carries the
  # obligation pointer that proves it, and the declaration visible in `spec check` output and in
  # the generated corpus view. Hermetic (~2s).
  # tests/test_spec_render.py (AUG-139, PRD AC-5): `auger spec render` regenerates EVERY shipped
  # view (Markdown + HTML) from the XML source; two runs are byte-identical; a source-only body
  # mutation moves the mutated block's section in both views and leaves untouched blocks
  # byte-identical; the render path is read-only on the corpus and refuses an --out inside it.
  # Hermetic (~1s), and it is the arm that would have caught a cached/stale body.
  # tests/test_spec_assembly_report.py (AUG-140, PRD AC-14): `assemble --measure` reports real
  # input/output bytes, documents read, blocks indexed/parsed and a clock-measured elapsed_ms; the
  # unmeasured document is untouched (AC-4) and the indexed loader's blocks equal the full loader's.
  # Hermetic (~1s).
  # tests/test_trace_artifact.py (AUG-141, PRD AC-15): the sample end-to-end trace in
  # docs/prd/evidence/ — every one of the eleven ch:trace fields resolves against the real board
  # row, spec block, tracked test and commit, the generator REFUSES an unresolvable pointer, a
  # double build is byte-identical, `--check` catches a stale artifact and the shipped `spec align`
  # checker accepts the marker. Hermetic (~3s, drives real git in throwaway repos).
  # tests/test_smoke_teardown.py (REVIEW-AUGER-006): hermetic proof that smoke.sh's
  # teardown consults the DELETE status BEFORE rmtree (a 409 keeps the directory AND the
  # registry row — the AUG-117 recurrence) and retries it on the bounded conflict ladder,
  # and that the hygiene sweep reaps stale/ghost auger-pytest-* rows under the prefix and
  # >24h gates while sparing fresh directories and foreign prefixes. Drives the real
  # ns_helper heredoc against a stub auger module — no live substrate. Hermetic (<1s).
  # tests/test_spec_as_of.py (AUG-167): corpus time-travel — `spec list|assemble
  # --as-of <ref>` reads the corpus as it existed at a git ref (hermetic two-commit
  # fixture proves the OLD body returns), `--as-of HEAD` is byte-identical to plain
  # selection on the shipped corpus, and the four typed refusals (unknown-ref,
  # not-a-repository, corpus-missing, git-unavailable) answer rc 2 on empty stdout.
  # The run is read-only over specs/ and leaves no temp litter. Hermetic (~3s).
  setsid timeout --kill-after="$kill_after" "$budget" "$GATE_PYTHON" -m pytest tests/test_auger.py tests/test_start_project_ids.py tests/test_row_evidence_binding.py tests/test_openapi_parity.py tests/test_api_service.py tests/test_upgrade_path.py tests/test_xml_specs.py tests/test_spec_check_node_list.py tests/test_verification_graph.py tests/test_spec_validators_agree.py tests/test_spec_validate_obligations.py tests/test_spec_obligation_gate.py tests/test_spec_decision_ref.py tests/test_spec_rollback.py tests/test_spec_render.py tests/test_spec_assembly_report.py tests/test_trace_artifact.py tests/test_smoke_teardown.py tests/test_xsd_conformance.py tests/test_spec_repository_root.py tests/test_spec_alignment_check.py tests/test_spec_semantic_findings.py tests/test_spec_corpus_view.py tests/test_xml_task_contract.py tests/test_spec_context.py tests/test_plan_approval.py tests/test_task_context.py tests/test_task_packet.py tests/test_row_approval_binding.py tests/test_brief_spec_context.py tests/test_prd_proofs.py tests/test_usage_skill.py tests/test_packaging.py tests/test_packaging_wheel.py tests/test_teardown_resilience.py tests/test_board_evidence_audit.py tests/test_verdict_hygiene.py tests/test_executable_path_robustness.py tests/test_spec_as_of.py tests/test_spec_missing_git.py tests/test_ci_boardctl_install.py tests/test_board_shrink_check.py tests/test_spec_ingest.py tests/test_chd_full_corpus.py tests/test_substrate_hygiene.py -rs "$@" 2>&1 | tee "$pytest_out" || rc=$? # python3 -m pytest: source-inventory marker
  if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then
    echo "GATE TIMEOUT: the pytest arm exceeded ${budget} and was killed as a process group (setsid+timeout, AUG-081) — investigate hung tests; failing the gate" >&2
    # AUG-197 (AC1): a bounded, ATTRIBUTED result. Name the test in flight at the
    # kill (and any failed-test evidence the same arm recorded) — never the bare
    # unattributed kill. Fails closed regardless of what the report says.
    if [ -n "$AUGER_GATE_PROGRESS_FILE" ] && [ -s "$AUGER_GATE_PROGRESS_FILE" ]; then
      "$GATE_PYTHON" "$HERE/scripts/gate_timeout_report.py" \
        --progress "$AUGER_GATE_PROGRESS_FILE" --budget "$budget" >&2 || true
    else
      echo "AUG-197: attribution UNAVAILABLE — no per-test progress was recorded (did the suite even reach conftest?); first failing test: none attributable" >&2
    fi
    exit 1
  fi
  # AUG-211 (AC2): a zero-exit battery is only green when its LOCK-ATTRIBUTED
  # skip count is at or below the stated ceiling — a lock storm must be named,
  # never averaged into a pass. The bound grades the captured summary (the
  # -rs short summary above carries every skip's reason); its loud SKIP STORM
  # block goes to stderr and the gate fails.
  if [ "$rc" -eq 0 ] && [ -n "$pytest_out" ]; then
    if ! "$GATE_PYTHON" "$HERE/scripts/gate_skip_bound.py" \
        --summary-file "$pytest_out" --ceiling "$skip_ceiling"; then
      echo "GATE FAIL: pytest skip-count bound exceeded (AUG-211) — see the SKIP STORM block above; failing the gate" >&2
      [ -n "$AUGER_GATE_PROGRESS_FILE" ] && rm -f "$AUGER_GATE_PROGRESS_FILE"
      [ -n "$pytest_out" ] && rm -f "$pytest_out"
      exit 1
    fi
  fi
  [ -n "$AUGER_GATE_PROGRESS_FILE" ] && rm -f "$AUGER_GATE_PROGRESS_FILE"
  [ -n "$pytest_out" ] && rm -f "$pytest_out"
  return "$rc"
}

echo "== syntax =="
python3 -m py_compile auger.py || exit 1

echo "== lint =="
if command -v ruff >/dev/null 2>&1; then
  ruff check auger.py || exit 1
else
  skip_required_arm "lint" "ruff not on PATH — lint arm NOT run, NOT passed (install the pinned ruff: pip install ruff==0.15.22)"
fi

echo "== pytest =="
if [ "$DOC_ONLY" = "1" ]; then
  skip_arm "pytest" "doc-only fast path — pytest skipped (no code changed)"
elif [ -z "$GATE_PYTHON" ] || ! "$GATE_PYTHON" -c 'import pytest' 2>/dev/null; then
  skip_required_arm "pytest" "pytest not importable by ${GATE_PYTHON:-unavailable interpreter} — suite arm NOT run, NOT passed"
elif [[ "$GATE_PYTHON" != "$HERE/.venv/bin/python" && "$GATE_PYTHON" != "$HERE/venv/bin/python" ]] && ! "$GATE_PYTHON" -c 'import lxml.etree, setuptools' 2>/dev/null; then
  skip_required_arm "pytest" "dev dependencies not importable by external interpreter $GATE_PYTHON — suite arm NOT run, NOT passed"
elif [ "$GATE_MODE" = "hosted-ci-skip" ]; then
  skip_live_arm "pytest-live" "cases needing the live DuckBrain/JEV APIs SKIP — reasons in the summary"
  run_pytest_arm -q -ra || exit 1
else
  run_live_arm
  run_pytest_arm -q || exit 1
fi

echo "== wrapper regression (AUG-081) =="
# Hermetic: no live DuckBrain, no network, no pytest import. Runs in BOTH
# gate modes — the regression covers the group-kill wrapper itself plus a
# source check that BOTH pytest arms carry it, so a future edit that
# unwraps either arm fails the gate even on a hosted CI runner where the
# real suite cannot run.
if [ "${AUGER_GATE_INNER:-0}" = "1" ]; then
  # Test seam (AUG-130): tests/test_gate_mode.sh drives THIS gate as a
  # subprocess to prove the skipped-arm policy. That inner run must not spawn
  # the wrapper regression, which would spawn this gate again — a fork bomb,
  # not a verdict. The OUTER gate always runs the arm, so the coverage claim is
  # unchanged; this seam only exists for the inner invocation, and it is named
  # in the skip list so a run using it says so.
  skip_arm "wrapper-regression" "AUGER_GATE_INNER=1 — inner gate invocation from tests/test_gate_mode.sh; the outer gate runs this arm"
elif bash tests/test_gate_mode.sh; then
  :
else
  rc=$?
  echo "AUG-081 wrapper regression FAILED (rc=$rc): a hung pytest arm must die as a process group — see tests/test_gate_mode.sh" >&2
  exit 1
fi

echo "== end-to-end smoke =="
if [ "$DOC_ONLY" = "1" ]; then
  skip_arm "e2e-smoke" "doc-only fast path — e2e smoke skipped (no code changed)"
elif [ "$GATE_MODE" = "hosted-ci-skip" ]; then
  skip_live_arm "e2e-smoke" "tests/smoke.sh needs a live DuckBrain namespace — arm NOT run, NOT passed"
else
  run_live_arm
  bash tests/smoke.sh || exit 1
  # AUG-040: the substantive suite (pytest above exits hard on failure, smoke
  # just did) has printed success. Anything crashing from here on — the docs
  # summarizer heredoc in particular — is post-suite and must not flip the
  # gate red on its own.
  SUBSTANTIVE_GREEN=1
fi

echo "== openapi-parity (AUG-066) =="
# The muster contract must never drift from the code: regenerate the spec and
# demand byte identity with the committed docs/openapi.yaml (AUG-066). Offline
# by construction (imports auger, touches no service), so it runs in BOTH gate
# modes — a doc-only commit that hand-edits the spec is caught here even when
# the doc-only fast path skips pytest. The full parity suite (operationId ->
# registry mapping, safety classes, served-route templates, credential scan)
# runs inside the pytest arm as tests/test_openapi_parity.py.
if [ -f scripts/gen_openapi.py ] && [ -f docs/openapi.yaml ]; then
  GENOUT="$(mktemp "${TMPDIR:-/tmp}/auger-gate-openapi.XXXXXX")" || GENOUT=""
  if [ -n "$GENOUT" ]; then
    if python3 scripts/gen_openapi.py >"$GENOUT" 2>/tmp/aug066-gate-gen.err; then
      if ! cmp -s "$GENOUT" docs/openapi.yaml; then
        echo "openapi parity FAILED: docs/openapi.yaml differs from scripts/gen_openapi.py's output" >&2
        echo "  regenerate: python3 scripts/gen_openapi.py > docs/openapi.yaml" >&2
        diff "$GENOUT" docs/openapi.yaml | sed -n '1,15p' >&2
        rm -f "$GENOUT"
        exit 1
      fi
      echo "  docs/openapi.yaml matches the generator byte-for-byte"
    else
      echo "openapi parity FAILED: scripts/gen_openapi.py could not run" >&2
      sed -n '1,15p' /tmp/aug066-gate-gen.err >&2
      rm -f "$GENOUT"
      exit 1
    fi
    rm -f "$GENOUT"
  else
    skip_required_arm "openapi-parity" "mktemp failed — arm NOT run, NOT passed"
  fi
else
  skip_required_arm "openapi-parity" "scripts/gen_openapi.py or docs/openapi.yaml missing from the checkout — arm NOT run, NOT passed"
fi
rm -f /tmp/aug066-gate-gen.err

echo "== spec corpus (AUG-136) =="
# The authored corpus under specs/ is the repository's own use of the machinery it ships. Validating
# it here is what stops the corpus rotting into decoration the day a verb, id or test it names moves.
# A corpus-wide refusal is load-bearing: it names the document, block and resolved path.
# An empty corpus is NOT a pass — that is the pre-AUG-136 state this arm exists to prevent returning.
if [ -f specs/schema/auger-spec-1.0.xsd ] && [ -n "$(find specs -name '*.xml' -print -quit 2>/dev/null)" ]; then
  python3 auger.py spec validate specs || exit 1
  python3 auger.py spec check specs >/dev/null || exit 1
else
  echo "spec corpus MISSING: specs/ holds no authored *.xml — this arm would pass vacuously" >&2
  exit 1
fi

echo "== converted corpora (AUG-176) =="
# The ingested markdown corpora (AUG-176) ride the SAME loader and grammar as specs/: each
# corpus root validates and obligation-checks, and a missing root is a named skip — never a
# vacuous pass.
for corpus_project in code-factory auger-docs coding-hermes-director; do
  if [ -f "corpora/$corpus_project/manifest.json" ]; then
    python3 auger.py spec validate "corpora/$corpus_project" || exit 1
    python3 auger.py spec check "corpora/$corpus_project" >/dev/null || exit 1
  else
    skip_arm "corpus-$corpus_project" "corpora/$corpus_project not present in this checkout"
  fi
done

echo "== prd proofs (AUG-137) =="
# The PRD's own "Success criteria — replayable proofs" section, replayed on every gate. The runner
# reconciles the bullets against the reviewed allowlist docs/prd/xml-spec-graph-proofs.json, replays
# every REQUIRED proof, and reports a proof it cannot exercise as NOT RUN (never as a pass) — a
# required proof that failed OR did not run fails the gate. `--check` additionally requires the
# committed artifact to agree with this run, so a regression cannot rest quietly in an artifact
# recorded last week. Needs the checkout + lxml only: no DuckBrain, no JEV.
if [ -f scripts/replay_prd_proofs.py ] && [ -f docs/prd/xml-spec-graph-proofs.json ]; then
  python3 scripts/replay_prd_proofs.py --check || exit 1
else
  skip_required_arm "prd-proofs" "scripts/replay_prd_proofs.py or docs/prd/xml-spec-graph-proofs.json missing from the checkout — arm NOT run, NOT passed"
fi

echo "== docs check =="
# README-003: execute the README's claims instead of reading them — the loop verb list
# vs real subparsers, the init tally vs COLS, and every env/path the README names vs a
# real reference in auger.py. Needs only the checkout (python3 + greps): no live
# DuckBrain, no JEV key, so it runs in BOTH gate modes.
#
# AUG-040: this arm ends in a `SUMMARY="$(python3 ... <<'PY' ... PY)"` heredoc. A crash
# INSIDE that heredoc (e.g. a None-surface TypeError under host load) used to exit 1
# through `|| exit 1` and flip the whole gate red AFTER pytest and smoke had already
# passed and GATE PASS had already printed — the red-by-harness shape of verdict
# 1987bcbb. The arm's output is now captured: when it failed but the log already
# carries this run's `GATE PASS` line, that line is the authority — the substantive
# arms passed and the crash is reported loudly without flipping the verdict. A docs
# failure BEFORE GATE PASS still fails the gate with the log attached.
DOCSCHK_RC=0
DOCSCHK_LOG=""
if [ -f README.md ] && [ -f docs/VERBS.md ] && [ -f auger.py ]; then
  DOCSCHK_LOG="$(mktemp "${TMPDIR:-/tmp}/auger-gate-docschk.XXXXXX")" || DOCSCHK_LOG=""
  if [ -n "$DOCSCHK_LOG" ]; then
    bash tests/docs_check.sh >>"$DOCSCHK_LOG" 2>&1 || DOCSCHK_RC=$?
  else
    bash tests/docs_check.sh || exit 1
  fi
else
  skip_required_arm "docs-check" "README.md/docs/VERBS.md/auger.py missing from the checkout — arm NOT run, NOT passed"
fi

if [ "$DOCSCHK_RC" -ne 0 ] && [ "${SUBSTANTIVE_GREEN:-0}" = "1" ] && grep -qE 'Traceback|TypeError: argument of type .NoneType. is not iterable|MemoryError|OSError: \[Errno' "$DOCSCHK_LOG"; then
  echo "AUG-040: docs-check CRASHED after the substantive suite passed (post-suite summarizer heredoc)."
  echo "  The substantive arms (syntax/lint/pytest/smoke) already passed; the crash is"
  echo "  reported loudly, but a harness crash must not flip a green suite red. Detail:"
  sed -n '1,15p' "$DOCSCHK_LOG"
elif [ "$DOCSCHK_RC" -ne 0 ]; then
  echo "docs check FAILED (verdict-relevant; substantive-green=${SUBSTANTIVE_GREEN:-0}):" >&2
  cat "$DOCSCHK_LOG" >&2
  exit 1
fi
[ -n "$DOCSCHK_LOG" ] && rm -f "$DOCSCHK_LOG"

echo "LIVE ARMS: ran $LIVE_ARMS_RAN; skipped $LIVE_ARMS_SKIPPED"
if [ -n "$LIVE_SKIPPED" ]; then
  echo "  live arms SKIPPED (not passed): $LIVE_SKIPPED"
fi

# AUG-130: the verdict now depends on WHICH arms were skipped, not just on the
# ones that ran. A required arm that did not run means the change was never
# tested, and the gate must not print PASS for that.
if [ -n "$REQUIRED_SKIPPED" ]; then
  if [ "${AUGER_ALLOW_SKIPPED_ARMS:-0}" = "1" ]; then
    echo "GATE PASS (DEGRADED)"
    echo "  required arms NOT run: $REQUIRED_SKIPPED"
    echo "  AUGER_ALLOW_SKIPPED_ARMS=1 accepted this run. This is NOT proof the suite ran:"
    echo "  re-run on a host with the tool(s) installed before trusting the verdict (AUG-130)."
  else
    echo "GATE FAIL: required arms did not run: $REQUIRED_SKIPPED" >&2
    echo "  A host that cannot run these arms has not tested this change — install the tool and re-run," >&2
    echo "  or set AUGER_ALLOW_SKIPPED_ARMS=1 to accept a DEGRADED pass that names every skipped arm (AUG-130)." >&2
    exit 1
  fi
else
  echo "GATE PASS"
fi
if [ -n "$SKIPPED" ]; then
  echo "arms SKIPPED (not passed): $SKIPPED"
  if [ "$GATE_MODE" = "hosted-ci-skip" ]; then
    echo "  AUGER_CI=1 accepted on a runner (GITHUB_ACTIONS/CI marker present): the live DuckBrain/JEV arms cannot run here. See tests/gate.sh."
  fi
fi
