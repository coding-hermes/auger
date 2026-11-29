#!/bin/bash
# dogfood run 20 — leg 5: serve + api HTTP retrieval surfaces on the SAME query, cross-surface diff
set -u
R=/home/kara/.hermes/cache/scratch/df20
export DUCKBRAIN_URL=http://127.0.0.1:3921
export DUCKBRAIN_API_KEY="$(cat "$R/dd/key.txt")"
cd /home/kara/auger
Q="how does the control host search fleet memory"
setsid nohup python3 auger.py -n auger serve --port 8771 > "$R/logs/serve.out" 2> "$R/logs/serve.err" < /dev/null &
SERVE_PID=$!
setsid nohup python3 auger.py -n auger api --port 8772 > "$R/logs/api.out" 2> "$R/logs/api.err" < /dev/null &
API_PID=$!
sleep 4
echo "### serve boot"; head -5 "$R/logs/serve.out"; tail -2 "$R/logs/serve.err"
echo "### api boot"; head -3 "$R/logs/api.out"; tail -2 "$R/logs/api.err"
echo
echo "### serve route"
curl -s -m 90 --get "http://127.0.0.1:8771/api/ns/auger/embeddings/search" --data-urlencode "q=$Q" --data-urlencode "limit=5" -o "$R/logs/serve-search.json" -w 'serve %{http_code} %{time_total}\n'
echo "### api route"
curl -s -m 90 --get "http://127.0.0.1:8772/api/ns/auger/recall" --data-urlencode "q=$Q" --data-urlencode "limit=5" -o "$R/logs/api-recall.json" -w 'api %{http_code} %{time_total}\n'
echo
echo "### contract arms: missing q, bad limit, wrong method, health"
curl -s -m 10 "http://127.0.0.1:8771/api/ns/auger/embeddings/search" -o "$R/logs/serve-noq.json" -w 'serve noq %{http_code}\n'
curl -s -m 10 "http://127.0.0.1:8771/api/ns/auger/embeddings/search?q=x&limit=99999" -o "$R/logs/serve-badlimit.json" -w 'serve badlimit %{http_code}\n'
curl -s -m 10 -X POST "http://127.0.0.1:8771/api/ns/auger/embeddings/search?q=x" -o "$R/logs/serve-post.json" -w 'serve post %{http_code}\n'
curl -s -m 10 "http://127.0.0.1:8771/health" -o "$R/logs/serve-health.json" -w 'serve health %{http_code}\n'
kill $SERVE_PID $API_PID 2>/dev/null || true
sleep 1
echo done
