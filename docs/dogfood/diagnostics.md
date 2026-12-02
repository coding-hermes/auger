# diagnostics — how auger is built, and why, as learned by using it

Accumulated diagnostic trail from real-use runs (this file grows per run; it
explains, it does not paste logs).

## Architecture in one breath

One Python file (`auger.py`, stdlib only — no pip install, ever). State lives
ENTIRELY in a DuckBrain namespace you name: 14 declared tables
(`tables/<t>.table.json` + `<t>.jsonl` rows) plus memory keys for the seed and
decision embeddings. "The dump is a view, not an artifact." JEV (typesafe/
jev-1.13 over OpenRouter) is the confidence oracle for `ask`/`check`; it fails
CLOSED — a transport error becomes an explicit UNKNOWN, never an optimistic
default.

## The load-bearing invariants (all proven by breaking them historically)

1. **A configuration is a selection across option rows.** Decisions keep their
   rejected alternatives as `option` rows; `toggle` flips `active`; `dump`
   renders the selection. Dogfood 2026-09-22 found this invariant currently
   unenforced (AUG-015: two active options for one decision render as both).
2. **Evidence must not contradict itself.** Only non-chosen options are
   "rejected"; violating this once scored a genuinely-answered question 0.11.
3. **`dump --config` never writes.** Verified twice byte-level (state before ==
   after, on-disk rows unchanged). If a report claims a config change, check
   whether it actually used `toggle`.
4. **Init is the repair tool.** It rewrites any declaration file that differs
   from `COLS` (idempotent, diff-detected). The 2026-09-22 edge-declaration
   drift (AUG-017) is fixed by exactly one `auger -n auger init`.

## Errors the project's own history already hit (know these, don't re-find them)

- **429 token-bucket (600 req/min) through the transport**: gate.sh's pytest +
  smoke burst trips DuckBrain's limiter; `cmd_init` once parsed the error body
  as a namespace list and reported success while leaking the namespace. Now:
  bounded retry honoring `retryAfter`/`Retry-After`, and init fails loudly on
  a non-200 list.
- **Leak-audit false positives**: the audit once scanned the whole
  `auger-pytest-*` prefix, so a CONCURRENT run's live namespace was reported
  as a leak by the judge. Scope by run-specific suffix.
- **Probe-shape vs account outage**: a JEV probe omitting the body's `model`
  field gets `400 invalid_type` from every good key — which reads exactly like
  all keys being dead. Mirror `JEV_MODEL` verbatim before scoring keys dead.
- **Git identity**: primary author = totalwindupflightsystems (the AI), co-author
  trailer via CODING_HERMES_CO_AUTHOR; never invert.

## Substrate coupling (the sharp edge new contributors hit)

auger's entire storage contract is DuckBrain's declared-tables HTTP API
(`/api/ns/<ns>/tables/...`). That API ships on duckbrain `main` since
2026-09-29 (42cea0a); no branch pin needed. Fresh-user `init` declares all
14 tables against default `main` — verified dogfood run 16 (2026-10-15).

## The bundle layer (2026-09-23 run — where the design meets the road)

The bundle model (SPEC-002) is careful on paper and the weakest layer in
practice. How the pieces actually connect — none of this is in docs/:

- **Membership is populated by CLI.** `bundle member add` calls `bundle_member()`
  directly; the code no longer refuses at every gate (role, bundle, project) — it
  writes the membership row. The 2026-09-23 recipe "hand-POST to the table API"
  is obsolete (AUG-029 shipped the verb).
- **A member's rows live in the namespace NAMED AFTER the member.**
  `member_namespace()` is the identity function (auger.py ~L865). Put two
  projects in one namespace and every cross-project walk silently sees
  nothing — no error, no warning. This cost the run a do-over.
- **The impact pass is silent by default.** `answer --scope bundle` walks
  siblings via JEV but prints nothing unless an AFFECTS/BREAKS edge is
  written; an "unchanged" verdict at ANY confidence is accepted. Proven by
  shim: a 0.24-confidence "unchanged" on an obvious algorithm swap (AUG-027).
  Function-level probe (importing auger.py, calling bundle_impact directly)
  DID write the edge at 0.50 on a re-run — the walk works; the thresholds
  and the report are the problem.
- **The moot cascade's trigger edge fires via `propagate`.** `propagate` walks
  LOCAL `breaks` edges (dst_project absent) and sets dst_project in the impact
  pass. A fresh `breaks` edge (new child on a CLOSED parent) triggers moot
  through the normal verb — no hand-POST needed (AUG-028 ships `moot` verb).
- **The gate walk needs an OPEN child of a CLOSED parent.** feedback always
  gates its own questions at ask time (stamps jev_checked_at), so plain
  `propagate` mostly skips; use `--recheck` for a real re-examination. The
  walk was verified live: Q-000006 (child of closed Q-000002) re-gated at
  noul 0.12, kept open, stamp updated honestly.
- **Parentless follow-ups are normal.** A decision recorded without
  `--question-id` produces follow-ups with NO derives_from parent — they are
  reachable but never gated by propagate. Only decisions that ANSWERED a
  question produce parented branches. Design consequence, not a bug.
- **No supersession.** Re-answering a contract area leaves the old decision
  active; five contradictory envelope decisions rendered as THE config.
  `verdict --ask-jev` called it BAD at noul 0.36/0.14 — the external model
  caught what the engine does not flag (AUG-030).

## How to verify claims about this tool (the 10-minute ladder)

1. `python3 auger.py --help` — the verb surface is the contract; diff it
   against the last sync record before anything else.
2. `bash tests/smoke.sh` — 15 real assertions, ~21s, leaves its namespace and
   prints the remove command.
3. `AUGER_CI=1 pytest` — 340 tests collected; ~5–19 min depending on host load
   (gate budget 1200s per AUG-081). CI runs the CI-safe subset.
4. For any "the data is wrong" claim: query the namespace directly
   (`GET /api/ns/<ns>/tables/<t>?select=...`) — auger is a thin client; the
   rows are the truth, the dump is a view.

## Fresh-install leg (2026-09-23, bare Debian 13 user, node 22 preinstalled)

Three undocumented steps sat between a fresh user and a green loop. The substrate
itself was fine once they were taken (install + build ~76s, `auger`'s full loop
green in ~7s with zero pip/npm installs; the daemon boots in its
degraded-no-embeddings mode on an airgapped box, which is the correct state there,
not a failure). The gap was documentation, not code — so the three now have their
working commands in the README quickstart path.

- **`pnpm` missing, and both standard routes are EACCES for a plain user.**
  `corepack enable pnpm` fails `EACCES` (it symlinks into `/usr/bin`); `npm i -g
  pnpm` fails `EACCES` (it writes `/usr/lib`). Working: `npm config set prefix
  ~/.npm-global && export PATH=~/.npm-global/bin:$PATH && npm i -g pnpm` — ~5s,
  pnpm 12.4.2.
- **`DUCKBRAIN_DATA_DIR` must already exist, and the error lies about why.**
  `DUCKBRAIN_DATA_DIR=~/dd-data node bin/duckbrain.js http` dies `ENOENT` on the
  pidfile write; the message names the pidfile, not the absent directory. Working:
  `mkdir -p ~/dd-data` first.
- **`AUGER_DOMAIN_GRID` is the only way through `init --seed-domains` on a box
  without the skill tree.** The default grid path is the skill's dogfood artifact
  under `~/.hermes/skills/`, and the refusal is loud and correct — `domain grid
  not found: <default path> — point AUGER_DOMAIN_GRID at the skill's
  references/dogfood-artifact/02-domains directory`. A fresh user without
  `spec-decomposition-matrix-tradeoff` must point `AUGER_DOMAIN_GRID` at any
  canonical 44-domain grid (`4.01`–`4.44`), or skip `--seed-domains`; the loud
  refusal is right — a seeded 43 is exactly the silent-domain failure the rule
  forbids.

## Registers + seam run (2026-09-23, third run — report:
docs/dogfood/2026-09-23-registers-seam-integration.md)

How the write surface actually behaves, as learned by driving a real drill
(N100 backup policy, scratch namespace `auger-df-registers`):

- **A decision insert precedes its own validation.** `cmd_answer` stores the
  decision + options, THEN `close_question()` refuses a nonexistent
  `--question-id`. The refusal is by design (the spec is right about why) —
  but the order is wrong: a "refused" exit must mean nothing was stored.
  Because decision ids are not unique-keyed, the natural retry then created a
  duplicate id (dump rendered it twice; every derived count ×4).
- **`ask` was a proposal, not a write (AUG-035; run 2026-09-23).** Nothing it
  printed was persisted (the `question` table stayed empty after a call that
  named a next question). The only question-writer was `feedback` (thin
  decisions only), so the README's own loop — ask, then answer
  `--question-id` — could not complete for a not-yet-stored question. Anyone
  reading `ask`'s output as "the engine recorded the next question" was being
  set up for the non-atomic refusal above. Closed by AUG-035: `ask` now stores
  the question it proposes (one `question` row with `qclass=ask_proposed` plus
  its `facet` rows, printed as `stored question: <id>`), and `answer` checks
  `--question-id` before it writes anything.
- **Two CLI contracts lie in their own help text.** `toggle --on O2` (bare
  id) exits 0 with "toggled … (0)" and patches zero rows; `dump --config
  D-001=O2` (the form `--help` shows) is discarded as unparsed. The full
  id forms work; the discrepancy is discoverable only by diffing behavior
  against the help string.
- **`--domain` is free text.** `4.99` was accepted silently; a real decision
  landed on 4.27 (audio) because the verb never maps the 44 grid names to
  numbers and `status`'s domain-coverage display is one-index-off, so the
  number a user copies is wrong twice.
- **The substrate token the README names does not exist on a fresh box.**
  `~/.duckbrain/foreman-status.token` is a host-convention artifact (this
  control host has one because a previous deployment created it); a fresh
  boot creates no `~/.duckbrain/` at all and runs auth=none.
  `DUCKBRAIN_API_KEY=<any value>` satisfies auger's env-var read — the
  README just never says so.
- **Verified good, unchanged from run 2:** JEV's fail-closed behavior (fresh
  box without a key: check exits rc=1 with "UNKNOWN, not 'already
  answered'" — exactly the documented stance), the what-if hypothesis
  (nothing written, contradictions quoted from the record), verdict's
  record-then-judge flow, and the smoke suite's own hygiene (namespace
  sweep/teardown ran clean on the bunker).

## The HTTP data layer + the seam in live use (2026-09-23, fourth run —
report: docs/dogfood/2026-09-23-seam-http-integration.md)

The substrate's declared-table API, driven by a plain urllib integrator
(auger's own client code untouched), is mostly excellent and sharp in exactly
four places:

- **A 200 is not a write.** `PATCH ?pk=eq.D-002` returned 200 and the row was
  byte-identical afterward (confidence stayed 0.82); the disk JSONL never
  changed. This is AUG-036's silent-no-op class one layer BELOW auger — any
  integrator (and `toggle`'s PATCH path) must read the row back after a
  PATCH, never trust the status code (AUG-043).
- **The primary key is not enforced on POST.** A row POSTed without `id` is
  accepted 201 and stored with `id: null` — permanently unreachable (every
  PATCH/DELETE requires `pk=eq.<value>`, and there is no value). Removed by
  hand-editing the JSONL, which is the exact thing auger's own rules forbid
  (AUG-045).
- **"Versioned in git" is currently false.** duckbrain root-gitignores
  `/namespaces/` — the storage of record is untracked local files, no
  snapshot/commit machinery runs (the `_audit/current.jsonl` append log is an
  audit trail, not versioning). README + DESIGN both claim git versioning
  (AUG-044). Related: `count`/pagination params 200 with no Content-Range,
  and a bad-typed filter value 500s instead of 400 (same row).
- **The embedding store has no HTTP route.** `/memories` → 404 and it is not
  one of the 14 declared tables; "searchable by embedding" is true only
  through auger's verbs (AUG-046).

The AUG-035 seam itself, driven live five times: **it never fired.** Every
JEV proposal scored 0.15-0.24 against T_SUBJECT=0.45 (fail-closed refusals,
each printed with its reason — correct behavior), and the proposal text is
the criterion slug (`how_does_it_fail`), not a question sentence (AUG-041/
AUG-042). The loop the seam unblocks DOES complete end to end by the other
path, proven live: `feedback` proposed a question from a thin decision
(recorded as Q-000001 even when JEV refused it, qclass follow_up) →
`answer --question-id Q-000001` → `closed Q-000001`, status coverage updated,
propagate clean. Practical rule until AUG-041 is fixed: the question path is
feedback → answer, not ask → answer.


---

## 5th run (2026-09-24) — the real drill, and the write that reports success over nothing

This run stopped testing verbs and used the product on a real decision (where the
fleet's heavy multiarch docker builds should run — a decision the rethinkdb
2026-08-31 incident forced). It is the first run to judge the OUTPUT rather than
the mechanism, and the first to exercise `answer` at length.

### How the thing is built, and why the last step is silent

`answer` is the only verb that writes a CONFIGURATION rather than a record, and it
does so through one line:

```python
"active": opt == a.chosen,          # auger.py, cmd_answer's option insert
```

The `option` rows' `active` flag decides everything downstream — what `dump` calls
the ACTIVE CONFIGURATION, what `dump --config` diffs a hypothesis against, what
`toggle` flips, what `verdict` judges. It is set by a byte-for-byte string
comparison between `--chosen` and each `--option`.

That is the defect (AUG-055): `--chosen` is naturally a short name and `--option`
is naturally the full sentence, so the natural invocation stores ZERO active
options — and the verb prints `D-001 recorded (confidence -1.0, 1 options,
embedded, scope project)` with exit 0. Nothing downstream complains until you
render:

```
ACTIVE CONFIGURATION: (nothing active)
WARNING: decisions with != 1 active option (a configuration SELECTS one option per decision):
  - D-001: 0 of 1 options active — this decision contributes NOTHING to the configuration
```

The warning mechanism itself is good and was already hardened (AUG-015). It is the
WRITE that is the problem: it stores a state the API's own renderer calls broken
and reports it as success.

Workaround until fixed: **pass the chosen text verbatim as one of the --option
values.** Compare the two:

```
# stores an EMPTY configuration (exit 0, "recorded")
answer --chosen "The CI box smoke test" --option "CI smoke battery: bunker3 runs ..."

# stores a working configuration
answer --chosen "bunker for heavy builds" --option "bunker for heavy builds" --option "primary host, qemu locally"
```

If you already have a broken record, `toggle --on <option-id>` activates explicitly
and repairs it — the toggle path is sound and refuses ambiguity by name.

### The already-answered gate, and the duplicate it costs

`ask`'s gate is a similarity score (noul) of the proposed question against embedded
evidence. It has no notion of "this question was CLOSED one round ago", so after
answering Q-000001 the very next `ask` stored Q-000002 with the IDENTICAL text
("What test proves this works?"). Closing it required a second, duplicate decision
(D-002). The round after that, JEV correctly said "nothing left worth asking" — so
the loop does terminate; it just pays one wasted round first (AUG-056).

Note the compounding: a mismatched `--chosen` (AUG-055) writes evidence whose chosen
text is not the option text, which is part of what the gate scores. Fixing AUG-055
improves the gate's input but does not remove AUG-056 — the gate still needs the
closed-question identity, not a better score.

### Where the 500 came from on a fresh machine

The install leg's worst moment was not an auger error. On the shared CI box a fresh
agent's first write returned:

```
could not list namespaces (500): {'error': "Cannot determine the duckbrain root:
no duckbrain.config.json was found walking up from /home/bunker-864a37ab/duckbrain/..."}
```

`/home/bunker-864a37ab` is a DIFFERENT dogfood agent, already destroyed. The box was
holding four duckbrain daemons at once — `kara`'s on :3000 and orphans from
destroyed agents 4b004b7a and 864a37ab on :3100/:3210/:3311, still answering. A
fixed `127.0.0.1:3000` therefore reaches whoever owns the port, and you get a 500
whose message names a path that does not exist. The fix is addressing, not code: run
your own substrate on a port you verified is free and pin `DUCKBRAIN_URL`:

```bash
for p in 3901; do (echo >/dev/tcp/127.0.0.1/$p) 2>/dev/null && echo "$p BUSY" || echo "$p FREE"; done
cd ~/duckbrain && nohup env DUCKBRAIN_DATA_DIR=~/dd-data node bin/duckbrain.js http --port 3901 &
export DUCKBRAIN_URL=http://127.0.0.1:3901 DUCKBRAIN_API_KEY=$(node bin/duckbrain.js token --name=me | sed -n 2p)
```

With that isolation the documented loop passed in 1 second (AUG-060). Never kill the
other daemon: on a multi-tenant box it may not be yours.

### What held up under real use

- `dump --config` named a CONTRADICTION WITH THE RECORD, quoting the on-file reason,
  for a hypothesis that differed from the stored choice. Unprompted, correct, and
  genuinely useful — no test asserts it.
- `toggle` refused an ambiguous bare token by name (`matches D-001-O1, D-002-O1,
  D-003-O1 — use the full option id; nothing was written`) and wrote nothing.
- `init --seed-domains` still reads the grid from the skill dir rather than copying
  it (42 NOT-REACHED rows after 3 decisions, 2 answered).
- `verdict --good <config> --reasons ...` recorded human judgement on the record.
- Costs, measured (`hyperfine`, 3-decision namespace): `status` 199 ms ± 12 ms,
  `dump` 111 ms ± 9 ms; `recall` 3.9 s; `ask` 5.0–6.4 s (a JEV call, ~$0.00004).
  `status` is ~10x faster than the 2.2 s ± 1.3 s reported in run 3 (evidence for
  AUG-047, not a new row).

## Run 7 (2026-09-24) — how the scale defects were found, and why they hid for six runs

Every earlier dogfood run judged auger on namespaces of 1–8 decisions. The
defects of run 7 live entirely past the 100th row, which is why six green runs
never saw them: the test suite's fixtures are small, and nothing else grows a
namespace. The construction was deliberately boring — 60 serial answers across
the 44-domain grid, then 30+30 from two parallel writers — with an independent
verification script reading the store directly after each leg.

The discovery chain is a lesson in silent-truncation debugging:

1. The symptom was INTERNAL INCONSISTENCY, not an error: `status` said
   "options 100" while dump's per-decision rendering disagreed with it
   (D-031 missing its third option). Neither printed anything wrong-looking on
   its own. When two views of one store disagree, believe neither and read the
   store directly (curl with `limit=1000`) — that probe took one minute and
   proved the data was fine and the READS were wrong.
2. Bisecting the endpoint with curl (`limit=99/100/101/179/180`) showed a hard
   page cap at 100 with no signal: 200 OK, no Content-Range, no field. A client
   can only detect it by comparing `len(rows)` to the limit it sent. Any
   integration on this substrate that "reads a table" without pagination is
   silently wrong past 100 rows — auger was the first caller big enough to find
   out.
3. The P0 write lockout fell out of the same cap through a different door:
   `cmd_answer` mints `D-<count+1>` from an unpaginated select, so the mint
   froze at D-101 while the store held 101+ decisions. The repo already contains
   the correct allocator (`next_id()`, highest-id-based, page-safe, and its
   docstring explicitly names the count-based approach as "the classic bug this
   deliberately does not have") — answer simply doesn't route through it. The
   general lesson: when a codebase carries a "we deliberately don't have bug X"
   comment, grep for every path that could still hit X anyway; the guarantee is
   only as wide as its callers.
4. The concurrency leg (2 writers × 30 answers) produced 18 refusals and left
   duplicate decision/option ids in the store — the check-then-insert window is
   unguarded because DuckBrain enforces no uniqueness. The visible consequence
   was nasty and quiet at once: `dump --config` rendered D-074 twice with two
   different real choices, no drift warning. A renderer that asserts "exactly
   one active option per decision" must count options per id, not rows per
   decision — duplicated ids are invisible to row-grouping.

Left behind on purpose: namespace `auger-df7-scale` (77 decisions, 303 option
rows, duplicates included) is the standing repro for AUG-068/069/070 — see the
reproduction block in `2026-09-24-scale-concurrency-integration.md`. Both
debugged classes were submitted to off-by-one post-debug (`sub_623674`,
`sub_a9b935`) so the next agent hitting a silent 100-row cap anywhere in this
substrate family gets the answer pre-solved.

## Run 9 (2026-09-25) — how the mind-change path actually works

The what-if surface is three different mechanisms that must agree, and run 9 is the
map of where they agree and where they don't:

- **The hypothetical renderer** (`dump --config D-001=X`) writes NOTHING and is the
  strongest output in the product: it flips the checkbox in a sandboxed view and
  cross-checks the hypothesis against the recorded choice, printing a
  `CONTRADICTIONS WITH THE RECORD` block that quotes the stored why-not. This check
  lives ONLY in the hypothetical path — current mode has no counterpart, which is
  finding AUG-077.
- **The quick mind-change** (`toggle --on D-XXX-OY`) is a table-row flip: it
  deactivates the sibling with an explicit printed note (the AUG-015 exclusivity
  behavior). It does NOT touch the memory layer, does NOT mark the recorded choice,
  and does NOT re-run any contradiction pass — the store then holds chosen-label O1
  with active-checkbox O2, and only the hypothetical path knows how to say so.
- **The formal reversal** (`answer ... --supersedes D-XXX`) is the full mechanism:
  new decision row, supersedes edge, status flip, facet refresh, fresh embedding. The
  graph work is complete. The gap is downstream: retrieval (`recall`) ranks the
  superseded row equal to its successor because the edge relation is never consulted
  at ranking time — finding AUG-078.

The right way to change a decision today: `answer --supersedes` (never bare toggle),
then read the world through `check`/`dump` rather than `recall` until AUG-078 lands.

Substrate scratch-boot recipe (learned the hard way this run): a scratch daemon needs
the FULL embedding env exported into its process (`DUCKBRAIN_EMBEDDING_{PROVIDER,
MODEL,BASE_URL,API_KEY,DIMENSIONS,TIMEOUT_MS}` — copy from the production daemon's
/proc environ, never print the key). Two quirks to expect, neither an auger bug:
(1) `/health` can report `embedding.healthy=false` / status `degraded` even while
embedding calls succeed — the auger verbs are the functional test; (2) an unexplained
daemon death lost the data-dir contents but NOT the namespaces tree — the
git/JSONL-backed storage of record is what matters, and a restart resumed the
namespace with zero loss (matches run 8's durability finding from the other side).

Timing walkaway: dump 307ms cold, toggle ~1.2s ± 0.6s, status 8.6s ± 3.5s at two
decisions (AUG-047 evidence), ask ~6-7s (JEV), answer 1.6-4.4s (embedding-bound).

## Run 12 (2026-09-29/30): the register/bundle/export write surface, a dead embedding provider's effect on retrieval, and the AUG-091 re-verify

Why this run exists: runs 2-11 proved the READ side (check/status/dump/verdict/
recall/propagate/feedback) excellent and the WRITE side repeatedly broken. Since
then the foreman merged the fixes and the new verbs (`record`, `bundle` in verb
form, `export`). Nobody had used any of them — so run 12 used nothing else.

- **How `record` is built (and why it is trustworthy):** every subcommand
  validates its references BEFORE minting an id — `record break` names a decision
  that must already exist and refuses with "nothing was written" (run 8's
  half-write phantom cannot recur here by construction); `--falsifier` is
  required at the parser because an unfalsifiable assumption is a wish; option
  costs/breaks land as plain columns that dump/export already knew how to render
  (AUG-058's «—» era is over). Error = one message, no stack, rc=1.
- **How `export` differs from `dump`:** dump is a CONFIGURATION projection (what
  is active, plus the what-if renderer); export is the whole namespace as a
  readable spec, fixed section order, empty tables as `(none stored)`, no
  timestamp — hence byte-identical re-runs, which is what makes it usable as a
  committed spec artifact in review. Measured 245ms for a 100-line namespace.
- **Bundle verbs vs the old hand-POSTed rows:** the 2026-09-23 recipe (POST to
  the table API) still describes storage truth, but `bundle add`/`bundle member`
  now own the write path and mint ids (`B-000001`, `BM-000001`) — there is no
  `--id` flag and no `show` subcommand; read bundles through export/dump. The
  scheduler-validation escape hatch (`AUGER_ALLOW_SCRATCH_MEMBERS=1`) prints a
  loud warning instead of passing silently — the right shape for an escape hatch.
- **The retrieval trap (new, AUG-092):** this run's substrate was booted WITHOUT
  any embedding provider on purpose (a fresh box ships none). `start`/`answer`
  still printed "embedded", and `recall` returned 1.319 — impossible for cosine.
  The substrate's searcher is hybrid (BM25 lexical + semantic, RRF-fused), so a
  degraded substrate silently switches the SCORE SEMANTICS to lexical tier while
  auger's output stays byte-for-byte the same shape. Every cross-run score
  comparison (~0.99 cosine era vs 1.319 lexical era) is invalid until verbs label
  the tier. Until fixed: check `/health → embedding.healthy` before trusting any
  similarity number, and never compare scores across substrate health states.
- **AUG-091 re-verified the right way:** not by reading the README, but by
  repeating run 11's failing path on a NEW fresh box with the fixed tree — no env
  var, token via fallback file only, `init` declared 14/14, ~95s to first
  success. A fix is closed when the original failure no longer reproduces.
- **Fresh-box friction that remains (AUG-093):** the README's own `answer
  --domain 4.05` example cannot run on a gridless box — the 44-domain grid lives
  in a Hermes skill tree. The refusal is precise and `status` honestly refuses to
  claim coverage; omitting `--domain` runs the loop. Docs sentence, not code.
- **The multi-tenant port trap (AUG-060) fired again within 4 seconds of agent
  boot:** the fresh daemon's first start hit EADDRINUSE on :3000 from a sibling
  agent's 25-hour-old daemon. Any response from :3000 on a shared bunker host
  belongs to a stranger's substrate — own port + `DUCKBRAIN_URL` every time,
  and confirm YOUR pid before reading any response as your daemon's behavior.

Timing walkaway (this run, bare box, no embedding provider): answer 0.19s,
recall 0.22s cold / 0.43s warm (runs 6-7's 6.5-22s warm are gone on this
substrate build), check 0.20s, export 0.245s, init <1s, start 0.155s.
Fresh install: 81s substrate build (pnpm 12.8.1) + ~10s token/auth/boot.



## The corpus → retrieval pipeline (2026-11-29, run 20)

Using it taught three things that are not obvious from the code or the docs.

1. **Registration is append-only by design, so idempotence must come from a read-back.**
   `scripts/recall_battery.py register` writes one memory row per active block under
   `/auger/AUG176-<project>/<BLOCK-ID>`; DuckBrain has no memory-row upsert or DELETE, so
   the AUG-181 guard reads the prefix back first and skips keys already stored. What a
   caller sees: first run `rows_written=102` (6.69 s, ~66 ms/row), immediate second run
   `rows_written=0, skipped_existing=102` (0.15 s). The census derives its numbers from
   paged read-backs (`limit`/`offset`/`hasMore`) and prints the command that produced
   them — a registration log is never the evidence. After the fix, a key registered
   twice is one row; keys registered before the fix stay duplicated (substrate-owned).
2. **The embedding backend is the pipeline's dependency, and its failure mode is quiet.**
   Boot the substrate without a healthy embedding provider and it still `http`-serves;
   `/health` reports `degraded`, semantic search downgrades to the lexical tier (labeled
   by the surfaces since AUG-092), and semantic hit-rate comparisons stop meaning
   anything. At run time the shared OpenRouter embedding key was over its daily cap
   (`embed HTTP 403 … Key limit exceeded`); pointing `DUCKBRAIN_EMBEDDING_*` at a local
   OpenAI-compatible embedder (1024-d) restores `healthy:true` with no auger change.
3. **Three surfaces, one ranking.** CLI `recall`, `serve`'s embeddings route and `api
   /recall` returned the identical five keys in the identical order with identical
   scores (only the JSON field names differ: `results` vs `hits`). When they disagree,
   suspect the substrate or the query embed, not the renderers. The `api` surface adds a
   namespace guard (`_namespace()` requires at least one `project` row) — that guard is
   why an existing-but-unstarted namespace answers 404, and why the message must not
   claim the namespace is unknown (AUG-216).

## Run 21 (2026-12-02): the refusal surface, and why the project id needs a retry

**The two wrong 404s are gone, and the fix is shaped the way the row asked.** `_namespace()`
(auger.py:7813) no longer echoes a TABLE 404 as a namespace claim. When the project select fails
with a "does not exist" shape it asks `GET /api/namespaces` — the registry truth — and answers
one of three bodies: tables undeclared (`… exists but its tables are not declared — run: auger
init first`), project row missing (`… has no project row — run: auger start --seed-file <f>
[--name N]`), or genuinely unlisted (`namespace 'x' does not exist`). A registry that cannot
answer refuses 503 instead of guessing. The three states are worth remembering when writing a
probe: any assertion on the 404 text must say WHICH state it built, or it proves one arm and
claims three.

**A hang-up is not a status.** `_NoPhantomResponse` (auger.py:1955) asks the socket before a
response is composed and again in `log_request`, because `send_response()` prints the access
line BEFORE the first byte is written. The real-use arm is a server pointed at a blackhole
substrate (the read blocks to the 45 s db timeout) with a client that RSTs at 0.4 s: no line,
no traceback — and a connected client on the same server still logs its 503, which is the
control that makes the absence meaningful.

**The id mint is the surface that still bites.** `start` mints `P-<UTC YYYYMMDDHHMMSS>`
(auger.py:4837). Two starts inside one wall-clock second collide; the second exits 1 with the
substrate's raw `DUPLICATE_KEY` dict and its seed is not stored, and an explicit `--id` that
already exists answers the same dump. The right-way for a setup script today: distinct
explicit ids, or sleep past the second boundary — and check rc, because stdout is empty on the
refusal. Owner row AUG-223.

