#!/bin/bash
# dogfood run 20 — leg 3: the recall battery (12 realistic queries, target in top-5 of distinct blocks)
set -u
R=/home/kara/.hermes/cache/scratch/df20
export DUCKBRAIN_URL=http://127.0.0.1:3921
export DUCKBRAIN_API_KEY="$(cat "$R/dd/key.txt")"
cd /home/kara/auger
/usr/bin/time -f 'BATTERY_WALL_S=%e' python3 scripts/recall_battery.py run --project code-factory --out "$R/logs/battery-code-factory.json" > "$R/logs/battery-code-factory.out" 2> "$R/logs/battery-code-factory.err"
echo "BATTERY_RC=$?"
cat "$R/logs/battery-code-factory.out"
echo '--- stderr (tail) ---'; tail -6 "$R/logs/battery-code-factory.err"
