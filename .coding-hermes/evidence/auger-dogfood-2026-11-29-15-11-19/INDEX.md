# Evidence index — tick auger-dogfood-2026-11-29-15-11-19 (20th auger dogfood run)

Measured tree: main @ 1ec453b (= origin/main at run time). Substrate: isolated
DuckBrain `http` on 127.0.0.1:3921, isolated data/namespaces/auth dirs, local
1024-d embedding backend (OpenRouter embedding key was over its daily cap at run
time — see the integration report). Raw outputs, unedited except `.err`/`.out`
naming; the probe scripts are the exact ones that produced the numbers.

| File | What it proves |
|---|---|
| 00-identity.txt | tick, UTC/host-local time, measured tree sha, origin/main sha, python, loadavg |
| 01-substrate-health.txt | the scratch substrate's `/health`: healthy, embedding provider/model |
| 10-register-first-run.out | AUG-181 register: `rows_written=102` on a fresh namespace (6.69 s in the report) |
| 11-register-second-run.out | AUG-181 AC2: immediate second run `rows_written=0 skipped_existing=102` |
| 12-census.out | AUG-181 AC1: `keys=102 rows=102 duplicate_keys=0` + the read-back command that produced it |
| 13-battery-report.json | AUG-176-style quality battery: 12 queries, 9 hits (75%), per-query rank/window/top-5 |
| 13-battery-stderr.txt | the battery's own embed-progress lines |
| 20-cli-recall-cold.out/.err | CLI `recall` cold process: tier line + scored hits; stderr progress line |
| 21-cli-recall-warm.err | second process: 5.09 s wall (timing line) |
| 22-recall-project-scoped.out | `-p <project>` returns only the project's own key while the namespace holds 102 corpus rows (AUG-082 fix) |
| 30-serve-search.json | `serve` route 200: tier/embedding_healthy/count/results |
| 31-serve-noq.json | missing `q` → 400 |
| 32-serve-badlimit.json | `limit=99999` → 400 |
| 33-serve-post.json | POST → 405 |
| 34-serve-health.json | serve `/health` 200 |
| 40-api-recall-preinit-404.json | AUG-216 arm 1: 404 "namespace 'auger' does not exist — run: auger init first" while the namespace is listed |
| 41-api-recall-postinit-404.json | AUG-216 arm 2: 404 "unknown namespace 'auger'" after init (project table empty) |
| 42-api-recall-after-start.json | AUG-216 recovery arm: 200, 5 hits, tier semantic (6.92 s) |
| 43-api-status.json | api `/status` 200 after start |
| 44-namespace-list.json | `GET /api/namespaces` lists `auger` — the fact that makes the two 404s wrong |
| 50-status-preinit.out/.err | CLI `status` pre-init: stderr names 'namespace does not exist — run: auger init first' (rc=1) |
| 51-status-postinit.err | CLI `status` post-init/pre-start: the true state — "no project row — run: auger start …" |
| 52-init.out | `init`: 14/14 tables declared in 0.16 s |
| 53-start.out | `start`: project + seed stored and embedded (3.37 s) |
| 60-substrate-q-probe.json | substrate `q=` at 102 corpus rows: 200, 4.75 s |
| 61-substrate-contains-probe.json | substrate `contains=` at 102 corpus rows: 200, 0.048 s (AUG-178 hang did not reproduce at this size) |
| 62-embed-probe.json | local embedder probe response (1024-d) — the disclosed substitution |
| 70–78-probe-*.py/.sh | the probe scripts (executable record of every arm above) |
| 79-cross-surface-compare.txt | CLI vs serve vs api: identical keys, order and scores; envelopes differ in field naming only |
| 90-bunker-evidence.jsonl | the completed 25-cell bunker battery ledger: fresh-install PASS; tests/ci-pass/chaos-resource FAIL on the QA-AUGER-19 host-bound test; upgrade FAIL = QA-AUGER-11-R4; ci-act UNVERIFIED (act shallow-clone AUG-194 gate); chaos-corruption INFO = QA-AUGER-20 |
| 91-battery-ci-log.txt | the pulled per-cell act/CI log (`.coding-hermes/evidence/qa-20261129T154110Z/logs/…/ci.log`) showing the failing step named by the ci-act cell |
| 2026-11-29-corpus-retrieval-integration.md | copy of the committed integration report |

Transformations: none to the raw arms. The `q=`/`contains=` probes carry the full
row bodies (corpus text), not credentials. Tokens appear in no artifact.
