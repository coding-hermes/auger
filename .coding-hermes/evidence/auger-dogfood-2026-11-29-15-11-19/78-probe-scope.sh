#!/bin/bash
# dogfood run 20 — leg 8: project-scoped recall (-p) re-proof + contains= latency at this corpus size
set -u
R=/home/kara/.hermes/cache/scratch/df20
export DUCKBRAIN_URL=http://127.0.0.1:3921
export DUCKBRAIN_API_KEY="$(cat "$R/dd/key.txt")"
cd /home/kara/auger
P=$(grep -oE 'P-[0-9]+' "$R/logs/start.out" | head -1)
echo "project=$P"
echo "### recall scoped to the project (corpus keys must NOT appear)"
python3 auger.py -n auger -p "$P" recall "how does the control host search fleet memory" --limit 5 > "$R/logs/recall-scoped.out" 2> "$R/logs/recall-scoped.err"
echo "RC=$?"; head -c 900 "$R/logs/recall-scoped.out"; echo
echo "### contains= latency at 102 corpus rows"
curl -s -m 120 -H "x-api-key: $(cat "$R/dd/key.txt")" "http://127.0.0.1:3921/api/memories?namespace=auger&contains=inbox&limit=3" -o "$R/logs/contains-probe.json" -w 'contains= %{http_code} %{time_total}\n'
wc -c "$R/logs/contains-probe.json"
