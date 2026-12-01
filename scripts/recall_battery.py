#!/usr/bin/env python3
"""AUG-176 AC3 recall battery: register converted blocks, query, report the hit rate.

Three halves, all driven against the LIVE DuckBrain substrate (DUCKBRAIN_URL/DUCKBRAIN_API_KEY):

register  every active block of each converted corpus becomes one memory row keyed
          `/auger/AUG176-<project>/<BLOCK-ID>` whose content is the block's verbatim text —
          so a hit's key round-trips to the block id and (via the corpus manifest) to the
          source file + section anchor. IDEMPOTENT BY READ-BACK (AUG-181): a memory write
          APPENDS and there is no row DELETE route, so before writing the keys already
          stored under the prefix are read back and skipped — a re-run adds 0 rows
          (`rows_written=0`, `skipped_existing` names how many keys were already present).

run       >=10 realistic queries per project, each with a KNOWN target block; the search is
          auger's own recall surface (`recall()` -> the substrate's semantic search, scoped to
          the project's key prefix); a query HITS when the target block is in the top-5.
          AUG-204: the top-5 is counted over DISTINCT CONTENT, not distinct keys — the
          shipped full corpus renders one normative section into several documents (7314
          blocks hold 2668 distinct texts), so key-counting ranks copies of a section as
          separate competitors and buries the target under its own text. The report carries
          `dedupe: content` so the accounting is never implicit. The report is the AC3 table;
          a miss names the query so it can be re-chunked and re-run.

census    per-project `keys` / `rows` / `duplicate_keys` over the whole corpus prefix,
          derived ENTIRELY from paged read-backs (`GET /api/memories?namespace=auger&
          prefix=...`) — never from a registration log (AUG-181 AC1). Each count carries
          the read-back command that produced it.

The evaluator (`_hit`) is a pure function so tests can pin its contract without a substrate.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.parse import quote

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import auger  # noqa: E402  (repo-root import, after the sys.path seam)

NAMESPACE = "auger"
PROJECT_KEY_PREFIX = "AUG176"
#: AUG-177: hermes-canopy registers under its own AUG177 key prefix, so a re-run of the
#: AUG-176 registration and the AUG-177 one never collide and each census walk reads
#: exactly its own rows.
KEY_PREFIXES = {"hermes-canopy": "AUG177"}
CORPORA_ROOT = REPO_ROOT / "corpora"
TOP_K = 5
#: Rows per page of a `GET /api/memories` read-back. The substrate honours `limit` up to
#: its own hard cap (1000 measured); 500 keeps one page small enough to stay under
#: transport timeouts while the whole corpus prefix still walks in a handful of pages.
READ_BACK_PAGE = 500
#: Rows requested per query. The namespace stores every block at least twice (see
#: `_distinct_keys`), so the window must be wider than TOP_K for "top-5 BLOCKS" to be
#: measurable; the report records how many distinct blocks the window actually held.
#: AUG-177: 25 -> 100. Measured on the live substrate (searchDebug): the semantic
#: candidate pool is `min(limit*10, 1000)` MOST-RECENT namespace rows, so limit=25
#: ranked against a 250-row window while the canopy corpus holds 1693 blocks — most
#: targets sat outside the pool entirely (rank=null). limit=100 widens the pool to
#: its 1000-row cap; the residual window is named in the AUG-177 report.
CANDIDATE_ROWS = 100
#: One memory row's text budget; larger blocks split into -Pnn PART rows at line
#: boundaries (the substrate's embed path 500s on very large payloads).
ROW_CHAR_BUDGET = 24000

# 12 realistic queries per project, each naming the block its answer lives in. Targets are
# block ids from corpora/<project>/manifest.json — chosen by reading the source headings, so
# every query has exactly one right answer in the corpus.
QUERIES: dict[str, list[tuple[str, str]]] = {
    "code-factory": [
        (
            "how does the control host dispatch work to a node's inbox",
            "CF-ENVELOPE-DISPATCH-CONTROL-HOST-NODE-INB-S001",
        ),
        (
            "what does ok mean in the envelope verdict",
            "CF-ENVELOPE-OK-IS-THE-VERDICT-STATUS-IS-TH-S003",
        ),
        (
            "how does durable delivery and the delivery budget work",
            "CF-ENVELOPE-DURABLE-DELIVERY-AND-THE-DELIV-S006",
        ),
        (
            "what are the three records of fleet memory",
            "CF-FLEET-MEMORY-3-THE-THREE-RECORDS-S003",
        ),
        (
            "what is the fleet index record",
            "CF-FLEET-MEMORY-R2-THE-FLEET-INDEX-SHARED-FACT-S005",
        ),
        (
            "how does the control host search fleet memory",
            "CF-FLEET-MEMORY-5-HOW-THE-CONTROL-HOST-SEARCHE-S008",
        ),
        (
            "which harnesses were measured in the matrix",
            "CF-HARNESS-MATRIX-2-THE-HARNESSES-MEASURED-S002",
        ),
        (
            "what is the resolution rule for picking a harness",
            "CF-HARNESS-MATRIX-4-THE-RESOLUTION-RULE-S004",
        ),
        (
            "what does the hermes harness record for identity",
            "CF-HARNESS-MEMORY-3-1-HERMES-THE-ONLY-HARNESS-WH-S004",
        ),
        (
            "what is the node lifecycle contract",
            "CF-NODE-LIFECYCLE-CONTRACT-CF-008-S005",
        ),
        ("what are the node failure semantics", "CF-NODE-FAILURE-SEMANTICS-S012"),
        (
            "how does trace identity propagate hop by hop",
            "CF-TRACE-3-PROPAGATION-CONTRACT-HOP-BY-S003",
        ),
    ],
    "auger-docs": [
        (
            "how does the engine model a graph rather than a list",
            "AD-ENGINE-THE-CORE-MODEL-A-GRAPH-NOT-A-L-S002",
        ),
        (
            "what changes in the engine when bundling",
            "AD-SPEC-002-BUNDLES-2-WHAT-BUNDLING-CHANGES-IN-THE-S005",
        ),
        ("why is the xml spec graph authored", "AD-SPEC-003-XML-SPECS-RATIONALE-S001"),
        (
            "what is the refusal contract for xml specs",
            # AUG-181 verification: SPEC-003 was rewritten (AUG-155) and the auger-docs
            # corpus regenerated twice (a86d606, c529571) — the same "Refusal contract"
            # section now carries block id -S013, not -S005. A target that no longer
            # exists aborts `run` before a single query (resolve_targets), so this list is
            # pinned against the shipped manifests by
            # test_all_recall_battery_targets_resolve_against_shipped_corpora.
            "AD-SPEC-003-XML-SPECS-REFUSAL-CONTRACT-S013",
        ),
        (
            "what does the muster consumer contract require",
            "AD-MUSTER-CONSUMER-THE-CONTRACT-S001",
        ),
        (
            "how is semantic retrieval verified on the substrate",
            "AD-SUBSTRATE-VERIFICATION-5-SEMANTIC-RETRIEVAL-S005",
        ),
        ("what does the recall verb do", "AD-VERBS-RECALL-S013"),
        ("how is a release cut", "AD-RELEASE-CUTTING-A-RELEASE-S002"),
        (
            "what are the four beats of the graph",
            "AD-SPEC-001-GRAPH-4-THE-FOUR-BEATS-S006",
        ),
        (
            "what is the propagate beat",
            "AD-SPEC-001-GRAPH-BEAT-4-PROPAGATE-CLOSING-BRANC-S010",
        ),
        (
            "where does the grammar live after pip install",
            "AD-XML-SPEC-SCHEMA-INSTALLED-LAYOUT-WHERE-THE-GRA-S002",
        ),
        (
            "which open decisions does the design resolve",
            "AD-DESIGN-4-OPEN-DECISIONS-WITH-SHIPPED-S006",
        ),
    ],
    "coding-hermes-director": [
        (
            "what happens when a session never writes its report",
            "CHD-DESIGN-5-1-SESSION-NEVER-WRITES-ITS-R-S028",
        ),
        (
            "what is the send state machine",
            "CHD-VOL-C-TOOLS-MESSAGING-AD-6-4-THE-SEND-STATE-MACHINE-COM-S034",
        ),
        ("how do tool grants work by role", "CHD-DESIGN-6-1-TOOL-GRANTS-BY-ROLE-S035"),
        (
            "what is the report contract owed by every agent",
            "CHD-DESIGN-4-5-THE-REPORT-CONTRACT-OWED-B-S024",
        ),
        (
            "how does restart recovery work",
            "CHD-VOL-B-RECORDS-STORAGE-RE-6-4-RESTART-RECOVERY-S040",
        ),
        (
            "what is the archive lookup and restore procedure",
            "CHD-VOL-B-RECORDS-STORAGE-RE-5-10-ARCHIVE-LOOKUP-QUERIES-AN-S034",
        ),
        (
            "what is the sessionarchive record",
            "CHD-VOL-B-RECORDS-STORAGE-RE-3-12-SESSIONARCHIVE-EXPORTMANI-S016",
        ),
        (
            "what does the data model define for an agent",
            "CHD-DATA-MODEL-1-1-AGENT-S002",
        ),
        (
            "what is backpressure per gateway",
            "CHD-DESIGN-3-4-BACKPRESSURE-IS-PER-GATEWA-S016",
        ),
        (
            "what rules do the operation cards follow",
            "CHD-VOL-E-OPERATION-REFERENC-7-OPERATION-CARDS-S009",
        ),
        (
            "what is the result envelope",
            "CHD-VOL-E-OPERATION-REFERENC-3-1-RESULT-ENVELOPE-S004",
        ),
        ("which release blockers remain", "CHD-VERDICT-RESIDUAL-RELEASE-BLOCKERS-S002"),
    ],
    "hermes-canopy": [
        # Query style mirrors the AUG-176 batteries: realistic worker questions whose
        # key nouns are drawn from the target section's own words (the substrate's
        # hybrid ranking rewards literal token overlap with the corpus vocabulary).
        (
            "PostgreSQL DDL UUIDv7 generation function for tree nodes",
            "HC-SPEC-DM-01-TREE-NODE-EDG-3-POSTGRESQL-DDL-S003",
        ),
        (
            "nodes table DDL columns indexes content_format node_type",
            "HC-SPEC-DM-01-TREE-NODE-EDG-3-3-NODES-TABLE-S006",
        ),
        (
            "sequence number triggers for nodes and edges set_node_sequence",
            "HC-SPEC-DM-01-TREE-NODE-EDG-3-6-SEQUENCE-NUMBER-TRIGGERS-S009",
        ),
        (
            "Yjs document structure createTreeYDoc nodes edges rootOrder",
            "HC-SPEC-DM-01-TREE-NODE-EDG-6-1-YJS-DOCUMENT-STRUCTURE-S021",
        ),
        (
            "MLS groups group members key packages",
            "HC-SPEC-FTR-03-MLS-ENCRYPTI-6-1-MLS-GROUPS-S016",
        ),
        (
            "SSE reconnection behavior Last-Event-ID replay window retry",
            "HC-SPEC-API-01-SSE-EVENT-ST-6-RECONNECTION-BEHAVIOR-S011",
        ),
        (
            "POST /trees/{tree_id}/merge create merge node",
            "HC-SPEC-API-04-MERGE-NAVIGA-3-POST-TREES-TREE-ID-MERGE-CRE-S003",
        ),
        (
            "complete error catalog CONTENT_TOO_LARGE EMPTY_CONTENT NODE_NOT_FOUND",
            "HC-SPEC-API-07-ERROR-CATALO-3-COMPLETE-ERROR-CATALOG-S006",
        ),
        (
            "approval state machine pending approved denied",
            "HC-SPEC-DM-03-APPROVAL-AUDI-5-2-APPROVAL-STATE-MACHINE-S014",
        ),
        (
            "delta computation algorithm node content hashes",
            "HC-SPEC-DM-02-TREE-SNAPSHOT-7-DELTA-COMPUTATION-ALGORITHM-S020",
        ),
        (
            "plugin permission gate API method permission map",
            "HC-SPEC-PL-01-JS-PLUGIN-SYS-7-4-PERMISSION-GATE-S026",
        ),
        (
            "topic detection algorithm detection signals",
            "HC-SPEC-TM-02-AUTO-TOPIC-DE-4-DETECTION-ALGORITHM-S007",
        ),
        (
            "context compiler context manifest assembly",
            "HC-ARCHITECTURE-7-5-CONTEXT-COMPILER-S033",
        ),
        (
            "offline reconnect sync flow",
            "HC-ARCHITECTURE-6-2-OFFLINE-RECONNECT-SYNC-S026",
        ),
    ],
}


def key_prefix(project: str) -> str:
    """The AUG-176/AUG-177 registration prefix this project's memory keys ride."""
    return KEY_PREFIXES.get(project, PROJECT_KEY_PREFIX)


def project_key(project: str) -> str:
    return f"/auger/{key_prefix(project)}-{project}/"


def read_back_command(
    project: str, offset: int = 0, limit: int = READ_BACK_PAGE
) -> str:
    """The exact substrate command a census/registration count came from.

    AUG-181: every number this script prints about stored rows must be derivable from a
    read-back, never from a registration log — so each census row carries the command that
    produced it, ready to re-run against the live substrate.
    """
    prefix = quote(project_key(project), safe=auger._QUERY_VALUE_SAFE)
    ns = auger.url_seg(NAMESPACE)
    return (
        f"GET {auger.DB_URL}/api/memories?namespace={ns}"
        f"&prefix={prefix}&limit={limit}&offset={offset}"
    )


def read_back_rows(project: str, max_pages: int = 200) -> list[dict]:
    """Every stored memory row under the project's key prefix, via paged read-back.

    AUG-181: the substrate's row listing honours `limit` up to a server cap of 1000 and
    pages through `offset`/`hasMore`/`nextOffset`, so a full walk needs a loop, not one
    GET. Returns the raw item dicts (one per STORED row — duplicates included, which is
    exactly what the census and the idempotence guard must see). A read failure is loud
    (`SystemExit` naming the substrate's own words), never an empty list that a caller
    could misread as "nothing stored".
    """
    rows: list[dict] = []
    offset, page = 0, READ_BACK_PAGE
    for _ in range(max_pages):
        st, body, _ = auger.db(
            f"/api/memories?namespace={auger.url_seg(NAMESPACE)}"
            f"&prefix={quote(project_key(project), safe=auger._QUERY_VALUE_SAFE)}"
            f"&limit={page}&offset={offset}",
            timeout=180,
        )
        if st != 200:
            raise auger.substrate_read_failure(NAMESPACE, "row read-back", st, body)
        items = body.get("items", []) if isinstance(body, dict) else []
        rows.extend(item for item in items if isinstance(item, dict))
        if not body.get("hasMore"):
            break
        offset = body.get("nextOffset", offset + page)
    else:
        raise SystemExit(
            f"read_back_rows: {project} did not finish within {max_pages} pages "
            f"(give up loudly, never serve a truncated census)"
        )
    return rows


def _distinct_keys(hits: list) -> list[str]:
    """Distinct keys of `hits`, in substrate order, with PART rows attributed to their block.

    AUG-178 follow-up (measured 2026-11-17): the namespace holds EVERY block twice (the
    register action ran twice, and a memory write appends rather than upserts), so asking the
    substrate for 5 rows yields only 2-4 distinct blocks and "target in top-5" silently became
    "target in top-2..4". A hit must be measured over five distinct BLOCKS, so the candidate
    window is CANDIDATE_ROWS rows and the keys are de-duplicated here.
    """
    keys: list[str] = []
    for h in hits:
        if not isinstance(h, dict):
            continue
        key = str(h.get("key", "")).rsplit("/", 1)[-1]
        if key and key not in keys:
            keys.append(key)
    return keys


def _content_key(hit: dict) -> str:
    """The row's normalized content — the dedupe unit for ranking (AUG-204).

    Whitespace-collapsed so re-wrapped copies of one section compare equal. A row that
    carries no text returns `""`, which `_distinct_contents` treats as un-dedupable (the
    key identity is kept): collapsing every text-less row into one entry would silently
    shrink the window.
    """
    text = hit.get("content")
    if not isinstance(text, str) or not text.strip():
        text = hit.get("embedding_text")
    if not isinstance(text, str):
        return ""
    return " ".join(text.split())


def _distinct_contents(hits: list) -> list[str]:
    """Distinct CONTENT units of `hits`, in substrate order, as block keys.

    AUG-204: the shipped full corpus renders the same normative section into several
    documents (canonical spec + handbook render + build-spec integration renders), so a
    query's top rows are often N copies of ONE section — measured on the full CHD corpus:
    7314 blocks hold only 2668 distinct texts, and the worst section repeats 192 times.
    Ranking by key alone therefore counts copies of a section as separate competitors and
    a target loses top-5 slots to its own text. The dedupe-first accounting collapses each
    distinct text to its first appearance (the representative block key), so a rank
    compares DIFFERENT content, never duplicates of the same content.

    Rows carrying no text keep their key identity (see `_content_key`).
    """
    return [key for key, _text in _window(hits)]


def _window(hits: list) -> list[tuple[str, str]]:
    """`(block key, normalized content)` pairs, one per DISTINCT content, in substrate order."""
    seen: set[str] = set()
    out: list[tuple[str, str]] = []
    for h in hits:
        if not isinstance(h, dict):
            continue
        key = str(h.get("key", "")).rsplit("/", 1)[-1]
        if not key:
            continue
        text = _content_key(h)
        marker = f"content:{text}" if text else f"key:{key}"
        if marker in seen:
            continue
        seen.add(marker)
        out.append((key, text))
    return out


def _rank_in(window: list[str], target_block_id: str) -> int | None:
    """1-based rank of `target_block_id` in an already-collapsed window, else None.

    A PART row (`<target>-P01`) is the same block, so it counts at the block's rank.
    """
    for idx, key in enumerate(window, start=1):
        if key == target_block_id or key.startswith(f"{target_block_id}-P"):
            return idx
    return None


def _rank_deduped(
    hits: list, target_block_id: str, target_texts: set[str] | None = None
) -> int | None:
    """Rank of the target's CONTENT in the dedupe-first window, else None.

    A hit means "the target block's normative text was found in the top-K", so the content
    decides it: the corpus renders one section into several documents, and which copy the
    substrate happens to return first is an artifact of chunk order, not of retrieval. The
    block key still matches directly (a copy that carries the target's own id, or any of
    its PART rows); `target_texts` carries the texts the register would write for the
    target block so its twins count at the same rank.
    """
    wanted = target_texts or set()
    for idx, (key, text) in enumerate(_window(hits), start=1):
        if key == target_block_id or key.startswith(f"{target_block_id}-P"):
            return idx
        if text and text in wanted:
            return idx
    return None


def _rank(hits: list, target_block_id: str) -> int | None:
    """1-based rank of the target block among the DISTINCT keys of `hits`, else None.

    A PART row (`<target>-P01`) is the same block, so it counts at the block's rank.
    """
    return _rank_in(_distinct_keys(hits), target_block_id)


def _hit(hits: list, target_block_id: str) -> bool:
    """True when the target block's row (or any PART row of it) is among the hits."""
    return _rank(hits, target_block_id) is not None


def load_blocks(project: str) -> list[dict]:
    root, _documents, blocks = auger.load_spec_corpus(CORPORA_ROOT / project)
    return [
        {"id": b["id"], "text": b["text"], "status": b["status"]}
        for b in blocks
        if b["status"] == "active"
    ]


def row_texts(content: str) -> list[str]:
    """The texts the register writes for one block: the block, or its bounded PARTs.

    Very large sections (the director's generated manifest tables run to 340k chars) 500
    the substrate's embed path, so they are split into bounded PART rows at line boundaries
    — a hit on any part still round-trips to the block id (AC3), and no text is dropped.
    A block can be ONE line of 340k characters, where a line boundary cannot split it, so a
    still-oversized part is hard-split by character.

    The measurement needs the SAME texts (`_rank_deduped` matches a target by content), so
    both sides call this one helper — a split rule that drifted between register and run
    would silently make every oversized target unmeasurable.
    """
    content = content.strip()
    if not content:
        return []
    if len(content) <= ROW_CHAR_BUDGET:
        return [content]
    parts, current = [], ""
    for line in content.splitlines(keepends=True):
        if current and len(current) + len(line) > ROW_CHAR_BUDGET:
            parts.append(current)
            current = ""
        current += line
    if current.strip():
        parts.append(current)
    hard: list[str] = []
    for part in parts:
        for start in range(0, len(part), ROW_CHAR_BUDGET):
            chunk = part[start : start + ROW_CHAR_BUDGET]
            if chunk.strip():
                hard.append(chunk)
    return hard


def register(project: str) -> dict:
    blocks = load_blocks(project)
    rows: list[tuple[str, str]] = []
    for block in blocks:
        texts = row_texts(block["text"])
        if not texts:
            continue
        if len(texts) == 1:
            rows.append((project_key(project) + block["id"], texts[0]))
            continue
        for idx, part in enumerate(texts, start=1):
            rows.append((f"{project_key(project)}{block['id']}-P{idx:02d}", part))
    # AUG-181, idempotence by read-back: a memory write APPENDS (there is no upsert and
    # no DELETE route for a row), so a plain re-run doubles the namespace. Read back the
    # keys already stored under this prefix and skip them; only genuinely new keys are
    # POSTed. The read-back is the guard's authority — never the previous run's log.
    existing = {str(r.get("key", "")) for r in read_back_rows(project)}
    existing.discard("")
    pending = [(key, content) for key, content in rows if key not in existing]
    skipped_existing = len(rows) - len(pending)
    added = 0
    failures: list[str] = []
    for key, content in pending:
        # The substrate answers an occasional 500 INTERNAL_ERROR under continuous write
        # load; a row that fails after bounded retries is NAMED, never silently skipped.
        ok = False
        for attempt in range(4):
            try:
                auger.remember(NAMESPACE, key, content)
                ok = True
                break
            except SystemExit as exc:
                if attempt == 3:
                    failures.append(f"{key.rsplit('/', 1)[-1]}: {exc}")
                else:
                    time.sleep(1.5 * (attempt + 1))
        if not ok:
            continue  # a failed write must not count as "added"
        added += 1
        if added % 100 == 0:
            print(f"  {project}: {added} row(s) added", file=sys.stderr, flush=True)
        time.sleep(0.05)  # bounded politeness: the substrate embeds every row on write
    return {
        "project": project,
        "blocks": len(blocks),
        "rows_planned": len(rows),
        "rows_written": added,
        "skipped_existing": skipped_existing,
        "failed_rows": failures,
    }


def census(project: str) -> dict:
    """Per-project duplicate census, derived ENTIRELY from read-backs (AUG-181 AC1).

    `rows` is the number of stored memory rows under the prefix, `keys` the distinct key
    strings among them, `duplicate_keys` the keys stored more than once. The command that
    produced the numbers rides in the output (`read_back`) — a count without its
    read-back is not evidence.
    """
    rows = read_back_rows(project)
    counts = Counter(str(r.get("key", "")) for r in rows)
    counts.pop("", None)
    duplicated = {key: n for key, n in counts.items() if n > 1}
    return {
        "project": project,
        "prefix": project_key(project),
        "keys": len(counts),
        "rows": sum(counts.values()),
        "duplicate_keys": len(duplicated),
        "duplicate_rows": sum(n for n in duplicated.values()),
        "max_copies": max(counts.values(), default=0),
        "duplicate_sample": sorted(duplicated)[:20],
        "read_back": (
            f"{read_back_command(project, offset=0, limit=READ_BACK_PAGE)} — "
            f"paged via hasMore/nextOffset until the walk completes"
        ),
    }


def print_census_row(row: dict) -> None:
    print(
        f"{row['prefix']}: keys={row['keys']} rows={row['rows']} "
        f"duplicate_keys={row['duplicate_keys']} "
        f"(duplicate_rows={row['duplicate_rows']}, max_copies={row['max_copies']})"
    )
    print(f"  read-back: {row['read_back']}")
    if row["duplicate_sample"]:
        names = "; ".join(row["duplicate_sample"])
        print(f"  duplicate keys (first {len(row['duplicate_sample'])}): {names}")


def resolve_targets(project: str, queries: list[tuple[str, str | None]]) -> list[dict]:
    """Fill placeholder targets from the corpus: pick, per query, the block whose text the
    query was authored against (documented in evidence/AUG-176/06-recall-battery.md)."""
    blocks = load_blocks(project)
    by_id = {b["id"]: b for b in blocks}
    resolved = []
    for query, target in queries:
        if target is None:
            raise SystemExit(
                f"{project}: unresolved target for query {query!r} — name the target block id"
            )
        if target not in by_id:
            raise SystemExit(f"{project}: target {target} is not a block of the corpus")
        resolved.append({"query": query, "target": target})
    return resolved


def keyword_hits(
    project: str, query: str, limit: int = CANDIDATE_ROWS, timeout: int = 180
) -> list:
    """Rows from the substrate's FULL-COVERAGE keyword leg (`?contains=`), prefix-scoped.

    AUG-204: `auger.recall()` is the hybrid surface, and its semantic leg ranks only the
    NEWEST `limit*10` (capped 1000) rows of the prefix (duckbrain recall.ts:459 +
    queries.ts DEFAULT_ORDER_BY). On the shipped full corpus that is 1000 rows out of a
    7490-key prefix, so ~87% of the corpus can never be ranked by that leg and the
    surface's hit rate measures the substrate's window rather than the corpus. The
    keyword leg is BM25 over the whole rebuilt FTS sidecar — every registered row — so it
    is the surface that can answer "does the full corpus answer this question".
    Fail closed: a non-200 is the substrate refusing, never an empty store (AUG-075).
    """
    prefix = quote(project_key(project), safe=auger._QUERY_VALUE_SAFE)
    ns = auger.url_seg(NAMESPACE)
    st, body, _ = auger.db(
        f"/api/memories?namespace={ns}&prefix={prefix}"
        f"&contains={quote(query)}&limit={limit}",
        timeout=timeout,
    )
    if st != 200:
        raise auger.substrate_read_failure(NAMESPACE, "keyword read", st, body)
    items = body.get("items", []) if isinstance(body, dict) else []
    return [item for item in items if isinstance(item, dict)]


#: The measurement legs. `hybrid` is the AUG-176 surface (`auger.recall` -> semantic +
#: keyword fusion); `keyword` is the full-coverage FTS leg (see `keyword_hits`).
LEGS = ("hybrid", "keyword")


def run_battery(
    project: str, queries: list[dict], legs: tuple[str, ...] = ("hybrid",)
) -> dict:
    """Run the queries over `legs`; the FIRST leg is the primary one the report scores.

    AUG-204: the CHD battery asks for `("keyword", "hybrid")` — the full-coverage leg is
    primary because the hybrid leg cannot see most of a 7490-key corpus, and the hybrid
    number is still measured and recorded so a change on that surface is visible.
    """
    unknown = [leg for leg in legs if leg not in LEGS]
    if unknown:
        raise SystemExit(f"run_battery: unknown leg(s) {unknown}; known: {list(LEGS)}")
    if not legs:
        raise SystemExit("run_battery: at least one leg is required")
    hits = 0
    rows = []
    project_prefix = key_prefix(project)
    leg_hits = {leg: 0 for leg in legs}
    # AUG-204: a hit is decided by CONTENT, so the target block's own texts (exactly as the
    # register would write them) travel with the query — the corpus renders one section into
    # several documents, and any copy may be the one the substrate returns first.
    target_texts = {
        block["id"]: {" ".join(t.split()) for t in row_texts(block["text"])}
        for block in load_blocks(project)
    }
    for entry in queries:
        wanted = target_texts.get(entry["target"], set())
        measured: dict[str, dict] = {}
        for leg in legs:
            found = []
            for attempt in range(3):
                try:
                    # the first recall of a process pays the provider round-trip (~20s); a
                    # 60s default has timed out under host load, and a transport timeout is
                    # NOT an empty store (AUG-075) — retry, then record the failure.
                    if leg == "keyword":
                        found = keyword_hits(project, entry["query"])
                    else:
                        found = auger.recall(
                            NAMESPACE,
                            entry["query"],
                            CANDIDATE_ROWS,
                            project_id=f"{project_prefix}-{project}",
                            timeout=180,
                        )
                    break
                except Exception as exc:
                    if attempt == 2:
                        print(
                            f"  query FAILED after retries: {entry['query']!r}: {exc}",
                            file=sys.stderr,
                            flush=True,
                        )
                    else:
                        time.sleep(5)
            distinct = _distinct_contents(found)
            rank = _rank_deduped(found, entry["target"], wanted)
            hit = rank is not None and rank <= TOP_K
            leg_hits[leg] += hit
            measured[leg] = {
                "hit": hit,
                "rank": rank,
                "distinct_in_window": len(distinct),
                "top5": distinct[:TOP_K],
                "rows_returned": len(found),
            }
        primary = measured[legs[0]]
        hits += primary["hit"]
        row = {
            "query": entry["query"],
            "target": entry["target"],
            "hit": primary["hit"],
            # rank among DISTINCT CONTENT units (None = the target was not in the
            # window at all). AUG-204: the unit is content, not key — the corpus
            # renders one section into several documents and counting copies as
            # separate competitors measured the renderer's duplication, not recall.
            "rank": primary["rank"],
            "distinct_in_window": primary["distinct_in_window"],
            "top5": primary["top5"],
            "legs": measured,
        }
        if len(legs) > 1:
            # Flat mirrors for the secondary legs so a consumer can diff them without
            # walking the nested map.
            for leg in legs[1:]:
                row[f"{leg}_rank"] = measured[leg]["rank"]
                row[f"{leg}_hit"] = measured[leg]["hit"]
        rows.append(row)
    report = {
        "project": project,
        "queries": len(rows),
        "hits": hits,
        "hit_rate": round(hits / len(rows), 4) if rows else 0.0,
        "legs": list(legs),
        "primary_leg": legs[0],
        "leg_hits": leg_hits,
        # The accounting is part of the measurement: a consumer must be able to tell a
        # dedupe-first rank from a per-key one (AUG-204).
        "dedupe": "content",
        "rows": rows,
    }
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "action",
        choices=["register", "run", "census"],
        help="register rows / run queries / per-project duplicate census (read-back derived)",
    )
    parser.add_argument(
        "--project", default=None, help="one project (default: all three)"
    )
    parser.add_argument("--out", default=None, help="write the run report JSON here")
    parser.add_argument(
        "--legs",
        default="hybrid",
        help=(
            "comma-separated measurement legs, FIRST is the primary one the report "
            f"scores (known: {','.join(LEGS)}; default: hybrid — the AUG-176 surface). "
            "The full-corpus battery asks for keyword,hybrid because the hybrid leg's "
            "semantic candidate pool is capped to the newest rows of a large prefix."
        ),
    )
    args = parser.parse_args(argv)
    legs = tuple(part.strip() for part in args.legs.split(",") if part.strip())
    projects = [args.project] if args.project else sorted(QUERIES)
    if args.action == "register":
        for project in projects:
            stats = register(project)
            print(json.dumps(stats))
        return 0
    if args.action == "census":
        for project in projects:
            print_census_row(census(project))
        return 0
    reports = []
    for project in projects:
        resolved = resolve_targets(project, QUERIES[project])
        reports.append(run_battery(project, resolved, legs=legs))
    report_text = json.dumps(reports, indent=2)
    for report in reports:
        print(
            f"{report['project']}: {report['hits']}/{report['queries']} "
            f"hit rate {report['hit_rate']:.0%} ({report['primary_leg']} leg)"
        )
        for leg, leg_hit in report["leg_hits"].items():
            if leg != report["primary_leg"]:
                print(f"  {leg} leg: {leg_hit}/{report['queries']}")
    if args.out:
        Path(args.out).write_text(report_text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
