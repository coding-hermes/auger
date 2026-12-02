#!/usr/bin/env bash
# AUG-213: record RED (base worktree) and GREEN (this worktree) for the error-after-hangup arm,
# on both HTTP surfaces, with the same probe. Writes evidence/AUG-213/red-proof.txt.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BASE="${1:-/tmp/aug213-base}"
OUT="$HERE/evidence/AUG-213/red-proof.txt"
PY="$HERE/.venv/bin/python"
export DUCKBRAIN_URL="${DUCKBRAIN_URL:-http://127.0.0.1:3000}"

{
  echo "AUG-213 red proof — an error AFTER a client hang-up must not emit a phantom 5xx."
  echo "date:      $(date -Is)"
  echo "fixed tree: $HERE @ $(git -C "$HERE" rev-parse --short HEAD)"
  echo "base tree:  $BASE @ $(git -C "$BASE" rev-parse --short HEAD)"
  echo "python:     $("$PY" -V 2>&1)"
  echo
  echo "Probe: evidence/AUG-213/probe_hangup.py. auger is pointed at a SINK substrate this script"
  echo "runs; the sink's receipt of the route's substrate read IS route entry, so the RST is sent"
  echo "strictly after the route was entered, and the sink stops answering strictly after the RST."
  echo "No sleeps decide the ordering — a timer cannot be the proof here (see report.md)."
  echo

  for surface in serve api; do
    for hangup in rst fin; do
      echo "================================================================================"
      echo "RED — $surface surface, hangup=$hangup, PRE-FIX auger.py ($BASE)"
      echo "================================================================================"
      "$PY" "$HERE/evidence/AUG-213/probe_hangup.py" --surface "$surface" --hangup "$hangup" \
        --expect phantom --auger "$BASE/auger.py"
      echo "probe exit: $?"
      echo
      echo "================================================================================"
      echo "GREEN — $surface surface, hangup=$hangup, POST-FIX auger.py ($HERE)"
      echo "================================================================================"
      "$PY" "$HERE/evidence/AUG-213/probe_hangup.py" --surface "$surface" --hangup "$hangup" \
        --expect silent
      echo "probe exit: $?"
      echo
    done
  done

  echo "================================================================================"
  echo "AC4 falsifier — the committed regression test FAILS on base, PASSES on the fix"
  echo "================================================================================"
  echo "\$ cd $BASE && pytest tests/test_api_service.py -k 'error_route_hangup or unrelated_handler'"
  ( cd "$BASE" && "$PY" -m pytest tests/test_api_service.py \
      -k "error_route_hangup or unrelated_handler" -q -p no:cacheprovider 2>&1 | tail -60 )
  echo
  echo "\$ cd $HERE && pytest tests/test_api_service.py -k 'error_route_hangup or unrelated_handler'"
  ( cd "$HERE" && "$PY" -m pytest tests/test_api_service.py \
      -k "error_route_hangup or unrelated_handler" -q -p no:cacheprovider 2>&1 | tail -12 )
  echo
  echo "================================================================================"
  echo "Why a plain 'curl -m 0.5' arm is NOT the AC1 falsifier on a warm substrate"
  echo "================================================================================"
  cat <<'NOTE'
Measured on this host against the live DuckBrain (127.0.0.1:3000), the two error routes answer
in ~7ms:

  api   status=404 total=0.008283      serve status=502 total=0.007211
  api   status=404 total=0.007437      serve status=502 total=0.006973

So `curl -m 0.5` cannot land its RST inside the route: the response is already delivered, and
the 5xx access line it leaves is a REAL answer, not a phantom. A timeout-based probe is
therefore not a sound falsifier — it can only show a line, never prove the peer had gone before
the fallback write. The sink probe above makes route-entry and the fallback ordering explicit,
which is what AC1 asks for ("waits until the route is entered, then closes the socket").
NOTE
} > "$OUT" 2>&1

echo "wrote $OUT"
grep -c 'phantom 5xx access lines' "$OUT"
