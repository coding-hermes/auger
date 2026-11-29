# Dogfood integration report — the corpus→retrieval surface

**Run:** tick `auger-dogfood-2026-11-29-15-11-19` (20th dogfood run) · 2026-11-29
**Tree measured:** `main` @ `1ec453b` (= `origin/main` at run time)
**Setup:** isolated scratch substrate (DuckBrain `http` on `127.0.0.1:3921`, isolated
data/namespaces/auth dirs under the run scratch tree), one namespace `auger`, corpora
registered from `corpora/code-factory/`. auger was driven as a user CLI; **no product
file outside this report, the evidence dir and the board changed.**
**Embedding backend substitution (disclosed):** the shared OpenRouter embedding key was
over its daily cap at tick time (`embed HTTP 403 … Key limit exceeded`), so the
substrate was booted against a local 1024-d `text-embedding-qwen3-embedding-0.6b`
(LM Studio) instead of the usual `qwen3-embedding-8b` (4096-d). Retrieval *quality*
numbers below are therefore not directly comparable to the 2026-11-17 baseline; the
*mechanisms* (registration, idempotence, census, three surfaces, guards) are.

## Promise tested this fire

*"A user can register a project's corpus into a namespace and get it back through
auger's three retrieval surfaces — `recall` on the CLI, `serve`, and `api /recall` —
idempotently, and with numbers they can trust."*

Runs 1–19 proved the decision loop, the graph family, the HTTP decision surfaces and
the spec-to-build loop. **None had driven the corpus-registration → retrieval
pipeline** (AUG-176/178/181 family), whose newest piece — the AUG-181 idempotent
register + read-back census — landed on 2026-11-25 (`73fa5b2`), after the 19th run.

## What worked, end to end

| Step | Command | Result |
|---|---|---|
| Namespace | `POST /api/namespaces {"name":"auger"}` | 201, namespace created (a fresh substrate must first be given an auth store — it refuses to fall back to the production one, DB-GAP-043) |
| Register (first) | `scripts/recall_battery.py register --project code-factory` | **102 rows written**, 0 failed, **6.69 s** |
| Register (second) | same command, immediately after | **rows_written=0, skipped_existing=102**, 0.15 s — **AUG-181 AC2 holds at HEAD** |
| Census | `scripts/recall_battery.py census --project code-factory` | `keys=102 rows=102 duplicate_keys=0`, 0.14 s, with its read-back command printed (`GET /api/memories?namespace=auger&prefix=…`) — **AUG-181 AC1 holds** |
| Quality battery | `scripts/recall_battery.py run --project code-factory` | **9/12 top-5 hits (75%)** over distinct blocks, 60.6 s (~5.05 s/query incl. the query embed), report list per query |
| CLI recall | `auger -n auger recall "how does the control host search fleet memory" --limit 5` | 200-style output, tier labelled `semantic`, **cold 7.23 s / second process 5.09 s** |
| serve | `GET /api/ns/auger/embeddings/search?q=…&limit=5` | 200 in **5.08 s**, `tier=semantic`, `embedding_healthy=true`, `count=5` |
| api | `GET /api/ns/auger/recall?q=…&limit=5` | 200 in **6.92 s**, `tier=semantic`, `count=5`, 5 hits |
| Project scope | `auger -n auger -p P-… recall …` on a namespace that ALSO holds 102 corpus rows | only `/auger/P-…/seed` returned — **AUG-082 fix holds under a harder setup than run 10's** |
| Contract arms (serve) | no `q` / `limit=99999` / `POST` / `/health` | **400 / 400 / 405 / 200** — as documented |

**Cross-surface consistency (the trust check):** the same query through the CLI, `serve`
and `api` returned the **identical five keys in identical order with identical scores**
(`79-cross-surface-compare.txt`; CLI==serve True, CLI==api True). Envelopes differ only
in field naming (`results` vs `hits`, documented).

Init/start on the same namespace: `init` 14/14 in 0.16 s; `start` stored+embedded the
seed in 3.37 s; `status` before a project row exits 1 with the correct remedy
(`no project row — run: auger start --seed-file <f> [--name N]`).

## Findings filed

- **AUG-216 (P2, bug)** — `api /recall` answers 404 with the **wrong cause** for a
  namespace that exists: pre-init `"namespace 'auger' does not exist — run: auger init
  first"` (the namespace was listed by `GET /api/namespaces` and `serve` answered 200 for
  the same query); post-init/pre-start `"unknown namespace 'auger'"` (tables declared,
  project table merely empty) with no path forward. The CLI's own `status` names the true
  state. Cause: `_namespace()` conflates "empty project table" with "unknown namespace"
  (`auger.py:7540-7543`); `_project()` maps a missing-table 404 to the init message
  (`auger.py:759-767`). This is the surface AUG-166's external consumer wires against.
- **AUG-217 (P2, task)** — the corpus→retrieval pipeline has **no documented user path**:
  `scripts/recall_battery.py` (register/census/run) and `corpora/` appear in **zero** of
  README.md / docs/VERBS.md / skills/auger-usage/SKILL.md / docs/SPEC-CORPUS.md
  (`grep -c recall_battery` = 0/0/0/0). "Make my docs searchable" is answerable only by
  reading the script's docstring.

## Re-proofs and corroborations (no new rows)

- **AUG-181** (idempotent registration) — verified live at HEAD; audit event 763 appended
  to the board with these numbers, so the owner can close on evidence.
- **AUG-082** (recall project scoping) — holds, and under a namespace that also carries
  102 corpus rows (a harder setup than the one that caught it).
- **REVIEW-AUGER-007** (one semantic recall has no query-embedding cache) — corroborated,
  not re-filed: 12 battery queries cost 60.6 s total; each CLI/server call re-embeds its
  query. With the local embedder that is ~5 s per call; the row owns the mechanism.
- **AUG-178** (the live `auger` namespace's `q=`/`contains=` hang) — did **not**
  reproduce at this size: `q=` 4.75 s, `contains=` 0.048 s at 102 corpus rows. The row's
  premise is about the live namespace's accumulated size/engine-lock state, which this
  isolated substrate does not have; recorded as scoped, not refuted.
- Hit-rate note: 9/12 vs the 2026-11-17 baseline 11/12 for code-factory is explained by
  the weaker embedder; misses were rank 7 (window) and outside the 25-row candidate
  window, not ranking corruption.

## Performance (Step 2b)

No new PERF row. The numbers above put every headline operation a user feels (a recall
query) at 5–7 s, which is owned by REVIEW-AUGER-007 (no query cache, no progress
attribution) and partly AUG-096 (namespace-scoped query cost). Registration itself is
fast (102 rows / 6.7 s, ~66 ms/row) and the idempotent second pass is effectively free
(0.15 s). Nothing slow enough to file was found that is not already owned.

## Install leg (ephemeral bunker)

- Launched `bunker-qa.sh launch /home/kara/auger` on **bunker-mvp**, agent **d91fee90**
  (TTL 4 h, tested tree head `1ec453b`); **collected to completion (25 cells)**; agent
  destroyed and absence proven (`bunker list --server bunker-mvp --status all` → only the
  two pre-existing foreign agents remain). Ledger: `90-bunker-evidence.jsonl`; per-cell
  logs and manifest committed under `.coding-hermes/evidence/qa-20261129T154110Z/`.
- **fresh-install PASS**: `pip install -e .` built a real console script
  (`~/tools/venv/bin/auger`, auger-0.3 + lxml + pyyaml) on a clean agent — the install
  cell is not a silent pass.
- **native tests FAIL**, and the same test fails the `ci-pass`, `ci-resource`-cap and
  chaos `tests` arms: `test_reingest_is_byte_identical` dies on the clean agent's absent
  default source root (`PermissionError … /home/kara/specs/coding-hermes-director`) — the
  **host-bound test class owned by QA-AUGER-19** (and the AUG-176 corpus row). Not
  re-filed; the chaos-resource cell's own detail confirms the 3G cap did not kill the
  runner (suite result, not a cap artifact).
- **upgrade FAIL** is the battery's own index defect already owned by **QA-AUGER-11-R4**:
  the cell PyPI-probes `auger==0.2.0` (tag-only release; no wheel ever published).
- **ci-act UNVERIFIED**: the act replay fails its FIRST gate step
  (`reject board shrink in the checked-out commit (AUG-194)`: shallow clone cannot
  resolve `HEAD^:…tasks.jsonl`). That is an act-shallow-checkout condition, not a
  product red; hosted CI remains authoritative and the cell is graded UNVERIFIED, as
  its own detail states.
- **chaos-corruption INFO** (vacuous fixture — owned by QA-AUGER-20); `docker-deploy` /
  `chaos-shutdown` SKIPPED by the controller safety gate; `chaos-disconnect` OK (fails
  fast on a network cut); `chaos-errorpath` OK (clean rc=2 on missing config);
  lint/docker/ui cells N/A by trigger.

## Verdict

🟡 **PROMISING-BUT-ROUGH** (the corpus→retrieval surface). The pipeline works and its
numbers are honest: registration is idempotent and read-back-derived, the three
retrieval surfaces agree down to the score, project scoping holds, and the input guards
are typed. The roughness is at the edges a new consumer touches first: the `api` tells a
live namespace it does not exist, and the whole registration path is undocumented.
