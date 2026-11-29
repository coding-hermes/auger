#!/bin/bash
# dogfood run 20 — leg 2: idempotent re-register (AUG-181 AC2) + read-back census (AC1)
set -u
R=/home/kara/.hermes/cache/scratch/df20
export DUCKBRAIN_URL=http://127.0.0.1:3921
export DUCKBRAIN_API_KEY="$(cat "$R/dd/key.txt")"
cd /home/kara/auger
/usr/bin/time -f 'REREGISTER_WALL_S=%e' python3 scripts/recall_battery.py register --project code-factory --out "$R/logs/register2.json" > "$R/logs/register2.out" 2> "$R/logs/register2.err"
echo "REREGISTER_RC=$?"
echo '--- stdout ---'; cat "$R/logs/register2.out"
echo '--- stderr (tail) ---'; tail -4 "$R/logs/register2.err"
/usr/bin/time -f 'CENSUS_WALL_S=%e' python3 scripts/recall_battery.py census --project code-factory > "$R/logs/census1.out" 2> "$R/logs/census1.err"
echo "CENSUS_RC=$?"
echo '--- census ---'; cat "$R/logs/census1.out"
echo '--- census stderr (tail) ---'; tail -3 "$R/logs/census1.err"
