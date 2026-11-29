#!/bin/bash
# dogfood run 20 — leg 1: register the code-factory corpus (AUG-181 idempotent register), timed
set -u
R=/home/kara/.hermes/cache/scratch/df20
mkdir -p "$R/logs"
export DUCKBRAIN_URL=http://127.0.0.1:3921
export DUCKBRAIN_API_KEY="$(cat "$R/dd/key.txt")"
export OPENROUTER_API_KEY="unused-local-embed"
cd /home/kara/auger
KEY="$(cat "$R/dd/key.txt")"
# ensure the namespace exists (a fresh substrate has none)
curl -s -m 15 -X POST "$DUCKBRAIN_URL/api/namespaces" -H "x-api-key: $KEY" -H 'Content-Type: application/json' -d '{"name":"auger"}' -o "$R/logs/ns-create.json" -w 'ns_create %{http_code}\n'
head -c 300 "$R/logs/ns-create.json"; echo
/usr/bin/time -f 'REGISTER_WALL_S=%e' python3 scripts/recall_battery.py register --project code-factory --out "$R/logs/register1.json" > "$R/logs/register1.out" 2> "$R/logs/register1.err"
RC=$?
echo "REGISTER_RC=$RC"
echo '--- stdout ---'; cat "$R/logs/register1.out"
echo '--- stderr (tail) ---'; tail -8 "$R/logs/register1.err"
