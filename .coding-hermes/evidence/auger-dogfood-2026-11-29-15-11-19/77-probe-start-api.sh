#!/bin/bash
# dogfood run 20 — leg 7: status after init, start a project, then re-probe api /recall
set -u
R=/home/kara/.hermes/cache/scratch/df20
export DUCKBRAIN_URL=http://127.0.0.1:3921
export DUCKBRAIN_API_KEY="$(cat "$R/dd/key.txt")"
export DUCKBRAIN_NAMESPACES_PATH=$R/dd/namespaces
cd /home/kara/auger
echo "### status after init"; /usr/bin/time -f 'STATUS_WALL_S=%e' python3 auger.py -n auger status > "$R/logs/status2.out" 2> "$R/logs/status2.err"; echo "RC=$?"; head -c 900 "$R/logs/status2.out"; echo; tail -2 "$R/logs/status2.err"
echo
echo "### start"
printf 'The corpus is registered for retrieval.\\nA project row is what the HTTP api hangs its reads on.\\nRecall over the namespace must find the registered blocks.\\n' > "$R/seed-aw.txt"
/usr/bin/time -f 'START_WALL_S=%e' python3 auger.py -n auger start --name corpus-recall --seed-file "$R/seed-aw.txt" > "$R/logs/start.out" 2> "$R/logs/start.err"; echo "RC=$?"; head -c 700 "$R/logs/start.out"; echo; tail -3 "$R/logs/start.err"
echo
echo "### api /recall, /status, /dump AFTER start"
setsid nohup python3 auger.py -n auger api --port 8774 > "$R/logs/api3.out" 2> "$R/logs/api3.err" < /dev/null &
API_PID=$!
sleep 4
Q="how does the control host search fleet memory"
curl -s -m 90 --get "http://127.0.0.1:8774/api/ns/auger/recall" --data-urlencode "q=$Q" --data-urlencode "limit=5" -o "$R/logs/api-recall3.json" -w 'api recall %{http_code} %{time_total}\n'
head -c 700 "$R/logs/api-recall3.json"; echo
curl -s -m 30 "http://127.0.0.1:8774/api/ns/auger/status" -o "$R/logs/api-status.json" -w 'api status %{http_code} %{time_total}\n'
curl -s -m 30 "http://127.0.0.1:8774/api/ns/auger/dump" -o "$R/logs/api-dump.json" -w 'api dump %{http_code}\n'
kill $API_PID 2>/dev/null || true
