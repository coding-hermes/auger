#!/usr/bin/env bash
# AC3 probe: a CONNECTED client still gets its real status on both surfaces (no over-silencing).
set -u
cd /home/kara/worktrees/auger-AUG-213
export DUCKBRAIN_URL=http://127.0.0.1:3000
.venv/bin/python auger.py serve --port 18233 >/tmp/aug213-ac3-serve.log 2>&1 &
S1=$!
.venv/bin/python auger.py api --port 18234 >/tmp/aug213-ac3-api.log 2>&1 &
S2=$!
sleep 3
echo "--- connected client probes ---"
curl -s -w '\n[serve nonexistent-ns] status=%{http_code}\n' -m 10 "http://127.0.0.1:18233/api/ns/auger-cos-probe-nonexistent/embeddings/search?q=x"
curl -s -w '\n[api nonexistent-ns]  status=%{http_code}\n' -m 10 "http://127.0.0.1:18234/api/ns/auger-cos-probe-nonexistent/status"
curl -s -w '\n[serve health]         status=%{http_code}\n' -m 10 "http://127.0.0.1:18233/health"
curl -s -w '\n[api health]           status=%{http_code}\n' -m 10 "http://127.0.0.1:18234/health"
curl -s -w '\n[api POST 405]         status=%{http_code}\n' -X POST -m 10 "http://127.0.0.1:18234/api/ns/auger-cos-probe-nonexistent/status"
sleep 1
kill "$S1" "$S2" 2>/dev/null
sleep 1
echo "--- serve server log ---"
cat /tmp/aug213-ac3-serve.log
echo "--- api server log ---"
cat /tmp/aug213-ac3-api.log
