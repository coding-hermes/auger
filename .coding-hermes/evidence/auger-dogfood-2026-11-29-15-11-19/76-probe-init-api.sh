#!/bin/bash
# dogfood run 20 — leg 6: init the corpus namespace, then re-probe the api /recall route
set -u
R=/home/kara/.hermes/cache/scratch/df20
export DUCKBRAIN_URL=http://127.0.0.1:3921
export DUCKBRAIN_API_KEY="$(cat "$R/dd/key.txt")"
export DUCKBRAIN_NAMESPACES_PATH=$R/dd/namespaces
cd /home/kara/auger
echo "### status BEFORE init"; python3 auger.py -n auger status > "$R/logs/status-preinit.out" 2> "$R/logs/status-preinit.err"; echo "RC=$?"; head -c 700 "$R/logs/status-preinit.out"; echo; tail -2 "$R/logs/status-preinit.err"
echo
echo "### init"; /usr/bin/time -f 'INIT_WALL_S=%e' python3 auger.py -n auger init > "$R/logs/init.out" 2> "$R/logs/init.err"; echo "RC=$?"; tail -4 "$R/logs/init.out"; tail -2 "$R/logs/init.err"
echo
echo "### api /recall AFTER init"
setsid nohup python3 auger.py -n auger api --port 8773 > "$R/logs/api2.out" 2> "$R/logs/api2.err" < /dev/null &
API_PID=$!
sleep 4
Q="how does the control host search fleet memory"
curl -s -m 90 --get "http://127.0.0.1:8773/api/ns/auger/recall" --data-urlencode "q=$Q" --data-urlencode "limit=5" -o "$R/logs/api-recall2.json" -w 'api recall %{http_code} %{time_total}\n'
head -c 600 "$R/logs/api-recall2.json"; echo
kill $API_PID 2>/dev/null || true
