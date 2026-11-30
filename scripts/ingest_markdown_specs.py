#!/usr/bin/env python3
"""Markdown -> auger XML corpus converter (AUG-176).

Zero-loss ingestion of external markdown spec sets into `auger spec` corpora:

  project                  prefix  corpus root                    sources
  ------------------------ ------- ------------------------------ -----------------------------
  code-factory             CF      corpora/code-factory/          /home/kara/code-factory/specs/*.md
  auger-docs               AD      corpora/auger-docs/            docs/*.md of this repo
  coding-hermes-director   CHD     corpora/coding-hermes-director/ /home/kara/specs/coding-hermes-director/

Conversion rules (AUG-176 AC1/AC2/AC5):

  * Every `##` and `###` heading opens one `<section>` block; the prose the heading closes
    (up to the next `##`/`###` heading) is the block body, VERBATIM (leading/trailing blank
    lines trimmed, per-line trailing whitespace stripped — whitespace-only changes).
  * The text before the first `##`/`###` heading (the preamble, typically the document title
    and intro) is one more block, titled `(preamble)`. Nothing else is dropped: a section that
    is NOT converted must be listed with a reason in the manifest's `skipped` list.
  * Provenance rides in an XML comment immediately before each block —
    `<!-- source: <repo-relative path>#<anchor> -->` — because the published XSD declares a
    CLOSED attribute inventory (tests/test_xsd_conformance.py derives it from auger.py's AST):
    an invented `source=` attribute would be refused `schema-invalid`. The manifest carries the
    same mapping in machine-readable form, so citation round-trips both ways.
  * Block ids are stable and derived only from (project, source path, heading text, ordinal):
    `<PREFIX>-<FILE>-<SLUG>-S<NNN>` — FILE is the path slug (upper-case, <=24 chars), SLUG the
    heading slug (upper-case, <=30 chars), NNN the zero-padded ordinal within the file
    (preamble = 000). Ids over 80 chars are shortened by trimming the slugs, then by appending
    a 6-hex md5 digest of the full key. Same inputs -> byte-identical output, always.
  * Every manifest block also carries `text_sha256`: the SHA-256 of the block's
    whitespace-normalized text as it was emitted FROM THE SOURCE SPAN (the same
    normalization the verbatim test applies to the source). The digest is committed in
    `corpora/*/manifest.json`, so the shipped XML can be re-verified against its
    conversion-time text WITHOUT the external source trees existing on the host
    (AUG-179): a mutated or truncated block refuses with the block id named.

The emitted documents are ordinary authored specs: `<spec xmlns="urn:auger:spec:1" ...>` with
`kind="section"` blocks, validating under `auger spec validate <root>` AND `auger spec check
<root>`.

AUG-198 adds `source_revision` to the manifest when the source root lives inside a git
worktree: the HEAD the conversion bound. The verbatim host leg uses it to classify a
containment failure against a live tree that has MOVED PAST that revision as upstream
source drift (a typed skip naming both revisions — regenerate the corpus to re-bind),
while a failure at the bound revision stays a hard assertion. The shipped corpus keeps
its full integrity coverage through the portable digest leg either way.

AUG-204 adds the FULL-TREE pipeline for coding-hermes-director: every one of the 648 canonical
.md paths is classified by directory scope in `coverage-manifest.json` — build-spec /
contracts / review / sections / DESIGN.md render first-class; `handbook/` is content-hash
deduped against the first-class pool (a duplicate carries provenance pointers to the render
that already holds its content and never gets a render of its own; unique normative content
renders ONCE); `audit/*.md` becomes a provenance/attachment record with no render. The
AUG-176 distilled set keeps its stem-slug ids and flat corpus placement byte-stable
(`stem_slug_globs`); every other render mirrors its source path under the corpus root with a
parent-path-aware slug. Same inputs -> byte-identical output, still.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import xml.sax.saxutils as saxutils
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

HEADING_RE = re.compile(r"^(#{2,3})\s+(.*?)\s*#*\s*$")
HEADING_LEVEL_RE = re.compile(r"^(#{2,3})(\s|$)")

# Whole-file exclusions, each with the named reason AC2 requires.
EXCLUSIONS: dict[str, list[dict]] = {
    "auger-docs": [
        {
            "path": "docs/SPEC-CORPUS-VIEW.md",
            "reason": "generated view (scripts/gen_spec_view.py) of the specs/ XML corpus, not "
            "authored prose — converting it would snapshot a derived artifact and drift on every "
            "regeneration",
        },
    ],
    "coding-hermes-director": [
        {
            "path": "tickets/",
            "reason": "process artifact (ticket tracker), not spec content — holds no "
            "markdown; AUG-204 accounts every canonical .md path and tickets/ holds none",
        },
        {
            "path": "non-markdown files (openapi.yaml, config templates, JSON schemas, "
            "fixtures, PDFs, __pycache__, validate_config.py, review evidence .txt / "
            "review-log.json / packaging non-md files)",
            "reason": "machine-readable or binary files — not prose; the canonical set "
            "this corpus accounts is the 648 canonical .md paths (AUG-204)",
        },
        {
            "path": "audit/*.md (47 files)",
            "reason": "NOT excluded from accounting (AUG-204 sub-scope rule 3): each "
            "audit transcript is carried as a provenance/attachment record in "
            "coverage-manifest.json — no first-class XML render is authored for audit "
            "files",
        },
        {
            "path": "handbook/*.md (490 files)",
            "reason": "NOT excluded from accounting (AUG-204 sub-scope rule 2): the "
            "content-hash dedupe classifies every handbook file in coverage-manifest.json "
            "— duplicates (of a canonical first-class render or of another handbook "
            "render) carry provenance pointers and never their own render; unique "
            "normative content renders ONCE",
        },
    ],
}

# The enumerated target sets (AC2). Globs resolve against the project's source root; order is
# sorted-path order so output is deterministic.
PROJECTS: dict[str, dict] = {
    "code-factory": {
        "prefix": "CF",
        "spec_id": "CODE-FACTORY-CORPUS",
        "scope": "ingest.code-factory",
        "source_root": "/home/kara/code-factory/specs",
        "globs": ["*.md"],
        "source_label": "code-factory repo, specs/ (7 files)",
    },
    "auger-docs": {
        "prefix": "AD",
        "spec_id": "AUGER-DOCS-CORPUS",
        "scope": "ingest.auger-docs",
        "source_root": str(REPO_ROOT / "docs"),
        "globs": ["*.md"],
        "exclude_paths": {"docs/SPEC-CORPUS-VIEW.md"},
        "source_label": "auger repo, docs/ residual prose",
    },
    "coding-hermes-director": {
        "prefix": "CHD",
        "spec_id": "CHD-CORPUS",
        "scope": "ingest.coding-hermes-director",
        "source_root": "/home/kara/specs/coding-hermes-director",
        "globs": [
            "DESIGN.md",
            "contracts/*.md",
            "sections/*.md",
            "build-spec/*.md",
            "review/PLAN.md",
            "review/PLAN-3.3.md",
        ],
        "source_label": "coding-hermes-director spec tree (AUG-204 full-tree scope: every "
        "canonical .md path accounted — first-class renders, handbook dedupe, audit "
        "provenance records)",
        "full_tree": {
            "first_class_globs": [
                "DESIGN.md",
                "build-spec/**/*.md",
                "contracts/**/*.md",
                "review/**/*.md",
                "sections/*.md",
            ],
            # The AUG-176 distilled set: stem-slug ids + flat corpus placement, pinned
            # byte-stable so the AUG-176 block ids (recall battery targets) never move.
            "stem_slug_globs": [
                "DESIGN.md",
                "contracts/*.md",
                "sections/*.md",
                "build-spec/*.md",
                "review/PLAN.md",
                "review/PLAN-3.3.md",
            ],
            "dedupe_dir": "handbook",
            "audit_dir": "audit",
            "coverage_manifest": "coverage-manifest.json",
            "audit_note": "audit transcript (process artifact, not spec content) — carried "
            "as a provenance/attachment record per AUG-204 sub-scope rule 3; no first-class "
            "XML render is authored for audit files",
        },
    },
    "hermes-canopy": {
        "prefix": "HC",
        "spec_id": "HERMES-CANOPY-CORPUS",
        "scope": "ingest.hermes-canopy",
        "source_root": "/home/kara/hermes-canopy/specs",
        "globs": ["*.md"],
        "blocks_depends": True,  # AUG-177: the `**Blocks:**` header -> depends-on edges
        "source_label": "hermes-canopy repo, specs/ (33 SPEC-* spec files plus "
        "ARCHITECTURE.md, AGENTS.md and the 8 T1.x research notes — every .md in the "
        "source root converts, nothing excluded)",
    },
}

MAX_ID = 80

# ---------------------------------------------------------------- AUG-177 (hermes-canopy)
# The canopy specs open with a header blockquote whose `**Blocks:**` field names the
# documents/tasks each spec BLOCKS (canopy meaning: the listed things DEPEND on this spec —
# confirmed against each file's own "Hilo Impact" / "What depends on this component"
# tables). That header maps onto auger's `depends-on` edge with the direction INVERTED: the
# named target's preamble block carries `depends-on=<this file's preamble id>`. Task/phase
# ids (BE-05, FE-02, "Phase 3", TEST-02, ...) are NOT documents in the source set, so they
# are recorded as unresolved tokens with a named reason instead of being silently dropped
# or emitted as dangling references.

DOC_ID_RE = re.compile(r"^SPEC-[A-Z0-9][A-Z0-9-]*$")
BLOCKS_TAG = "**Blocks:**"
#: A resolved Blocks token class: canopy task-board ids / phases, not spec documents.
UNRESOLVED_TASK_TOKEN_REASON = (
    "task-board or phase identifier, not a SPEC-* document in the source set — "
    "carried in the preamble prose verbatim, not emitted as a depends-on edge "
    "(it would be a dangling reference)"
)
UNRESOLVED_SELF_TOKEN_REASON = (
    "the file names itself in its own Blocks header — a self reference is refused "
    "by the corpus loader"
)
UNRESOLVED_NON_SPEC_SOURCE_REASON = (
    "this source document has no SPEC-* document id of its own (architecture/research "
    "file), so its Blocks tokens are carried verbatim in the preamble prose and not "
    "mapped to depends-on edges"
)
UNRESOLVED_RANGE_TOKEN_REASON = (
    "a range expression in the Blocks header (\"X through Y\"), not a single document — "
    "carried verbatim, not mapped"
)
NO_BLOCKS_HEADER_NOTE = (
    "no `**Blocks:**` header in this file — nothing to map to depends-on edges"
)


def blocks_dependency_token_reason(token: str) -> str:
    """The named reason an unmapped Blocks token did NOT become a depends-on edge."""
    first = token.split()[0] if token.split() else token
    if DOC_ID_RE.match(first) and first.rstrip(":") == first and "-" in first:
        return UNRESOLVED_SELF_TOKEN_REASON
    if re.search(r"\bthrough\b", token, flags=re.IGNORECASE):
        return UNRESOLVED_RANGE_TOKEN_REASON
    return UNRESOLVED_TASK_TOKEN_REASON


def read_source_text(path: Path) -> str:
    """The one text read every consumer of a source file shares."""
    return path.read_text(encoding="utf-8", errors="replace")


def doc_id_of_source(text: str) -> str | None:
    """The SPEC-* document id a file's own `# ` title declares, else None.

    Canopy H1s start with the id (`# SPEC-DM-01 — Tree Node & Edge DDL`); ARCHITECTURE.md,
    AGENTS.md and the T1.x research notes do not carry one and are not edge endpoints.
    """
    for line in text.splitlines():
        if line.startswith("# "):
            first = line[2:].split()[0] if line[2:].split() else ""
            candidate = first.rstrip(":")
            return candidate if DOC_ID_RE.match(candidate) else None
    return None


def blocks_header_tokens(text: str) -> list[str]:
    """The comma-separated token list of the file's `**Blocks:**` header field.

    The header lives in the top blockquote; the field is one canonical line per source
    (probed: no canopy Blocks list wraps). Tokens keep their parenthetical annotation
    (`SPEC-PL-02 (File Viewer Plugins)`) so the manifest records what the source wrote.
    """
    for line in text.splitlines():
        if BLOCKS_TAG in line:
            raw = line.split(BLOCKS_TAG, 1)[1].strip()
            return [chunk.strip() for chunk in raw.split(",") if chunk.strip()]
    return []


def blocks_dependency_targets(
    project: str, paths: list[Path]
) -> tuple[dict[Path, tuple[str, ...]], dict[Path, dict]]:
    """Plan the Blocks-header -> depends-on edges for one project (AUG-177).

    Returns (per-file `depends-on` targets for the preamble block, per-file report) and
    refuses loudly when the declared token graph is cyclic or a token maps to more than
    one document — a converter that emitted a dangling or cycle edge would hand the corpus
    loader a refusal it should never see.
    """
    prefix = PROJECTS[project]["prefix"]
    parsed: dict[Path, dict] = {}
    by_doc_id: dict[str, Path] = {}
    for path in paths:  # source_files() order is sorted, so the pass is deterministic
        text = read_source_text(path)
        file_slug = slug(Path(path).stem)[:24] or "DOC"
        preamble_id = block_id(prefix, file_slug, "PREAMBLE", 0)
        doc_id = doc_id_of_source(text)
        if doc_id is not None:
            owner = by_doc_id.get(doc_id)
            if owner is not None:
                raise SystemExit(
                    f"{project}: Blocks-token graph ambiguous — {doc_id} is declared by "
                    f"both {owner.name} and {path.name}; refusing to emit edges whose "
                    "resolution depends on which file you happen to read first"
                )
            by_doc_id[doc_id] = path
        parsed[path] = {
            "doc_id": doc_id,
            "preamble_id": preamble_id,
            "tokens": blocks_header_tokens(text),
        }
    dep_edges: dict[Path, set[Path]] = {}
    reports: dict[Path, dict] = {}
    for path, info in parsed.items():
        tokens = info["tokens"]
        if not tokens:
            reports[path] = {
                "no_blocks_header": True,
                "note": NO_BLOCKS_HEADER_NOTE,
                "doc_id": info["doc_id"],
                "blocks_tokens": [],
                "resolved": [],
                "unresolved_tokens": [],
            }
            continue
        resolved: list[dict] = []
        unresolved: list[dict] = []
        for token in tokens:
            head = token.split()[0].rstrip(":") if token.split() else ""
            target = by_doc_id.get(head)
            if target is None:
                unresolved.append(
                    {
                        "token": token,
                        "reason": UNRESOLVED_NON_SPEC_SOURCE_REASON
                        if info["doc_id"] is None
                        else blocks_dependency_token_reason(token),
                    }
                )
                continue
            if target == path:
                unresolved.append(
                    {"token": token, "reason": UNRESOLVED_SELF_TOKEN_REASON}
                )
                continue
            resolved.append(
                {
                    "token": token,
                    "blocked_source": rel_source(project, target),
                    "blocked_block_id": info["preamble_id"],
                }
            )
            dep_edges.setdefault(target, set()).add(path)
        reports[path] = {
            "no_blocks_header": False,
            "doc_id": info["doc_id"],
            "blocks_tokens": tokens,
            "resolved": resolved,
            "unresolved_tokens": unresolved,
        }
    # Cycle refusal BEFORE any emission: canopy's graph is a DAG (probed); a future
    # upstream edit that closes a loop must fail here, not inside the corpus loader.
    # dep_edges goes BLOCKED -> BLOCKER (the depends-on direction the loader sees).
    state: dict[Path, str] = {}

    def visit(path: Path, chain: list[Path]) -> None:
        if path in state:
            if state[path] == "open":
                names = " -> ".join(p.name for p in chain[chain.index(path):] + [path])
                raise SystemExit(
                    f"{project}: Blocks-token graph is cyclic ({names}) — depends-on "
                    "edges would be refused by the loader's reference-cycle check"
                )
            return
        state[path] = "open"
        for blocker in sorted(dep_edges.get(path, ()), key=str):
            visit(blocker, chain + [path])
        state[path] = "done"

    for start in sorted(parsed, key=str):
        visit(start, [])
    # The emitted edges live on the BLOCKED file's preamble and point at each BLOCKER's
    # preamble — the invert of the canopy "Blocks: X" reading, so the corpus graph and
    # the loader's forward closure (depends-on) say what the source says.
    targets = {
        path: tuple(
            sorted((parsed[b]["preamble_id"] for b in dep_edges.get(path, ())), key=str)
        )
        for path in parsed
    }
    return targets, reports


def slug(text: str, upper: bool = True) -> str:
    """Heading/path slug: alphanumerics and single dashes only."""
    cleaned = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-")
    cleaned = re.sub(r"-{2,}", "-", cleaned)
    return cleaned.upper() if upper else cleaned


def anchor_slug(title: str) -> str:
    """GitHub-style anchor so the provenance comment round-trips to the source heading."""
    return slug(title, upper=False).lower()


def block_id(prefix: str, file_slug: str, heading_slug: str, ordinal: int) -> str:
    """Stable block id; see module docstring for the scheme and the shortening ladder."""
    file_slug = file_slug.rstrip("-") or "DOC"
    heading_slug = heading_slug.rstrip("-") or "SECTION"
    key = f"{prefix}-{file_slug}-{heading_slug}-S{ordinal:03d}"
    if len(key) <= MAX_ID:
        return key
    key = (
        f"{prefix}-{file_slug[:12].rstrip('-')}-{heading_slug[:16].rstrip('-')}"
        f"-S{ordinal:03d}"
    )
    if len(key) <= MAX_ID:
        return key
    key = key.rstrip("-")
    digest = hashlib.md5(key.encode("utf-8")).hexdigest()[:6].upper()
    return f"{key[: MAX_ID - 7].rstrip('-')}-{digest}"


def parse_sections(text: str) -> list[dict]:
    """Split markdown into sections: one block per ##/### heading plus the preamble.

    Every line of the source lands in exactly one section, so a full conversion is zero-loss
    by construction; the manifest still carries the skipped list so a future skip must name
    its reason (AC1).
    """
    lines = text.splitlines()
    headings: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if match:
            headings.append((idx, match.group(2)))
    if not headings:
        return [
            {
                "title": "(preamble)",
                "anchor": "preamble",
                "ordinal": 0,
                "body": clean_body(lines),
            }
        ]
    sections: list[dict] = []
    preamble_body = clean_body(lines[: headings[0][0]])
    if preamble_body.strip():
        sections.append(
            {
                "title": "(preamble)",
                "anchor": "preamble",
                "ordinal": 0,
                "body": preamble_body,
            }
        )
    for pos, (start, title) in enumerate(headings):
        end = headings[pos + 1][0] if pos + 1 < len(headings) else len(lines)
        sections.append(
            {
                "title": title,
                "anchor": anchor_slug(title),
                "ordinal": pos + 1,
                "body": clean_body(lines[start:end]),
            }
        )
    return sections


def clean_body(lines: list[str]) -> str:
    """Whitespace-only normalization: strip trailing space per line, trim edge blank lines."""
    trimmed = [line.rstrip() for line in lines]
    while trimmed and not trimmed[0]:
        trimmed.pop(0)
    while trimmed and not trimmed[-1]:
        trimmed.pop()
    return "\n".join(trimmed)


def source_files(project: str) -> list[Path]:
    config = PROJECTS[project]
    root = Path(config["source_root"])
    found: list[Path] = []
    for pattern in config["globs"]:
        found.extend(root.glob(pattern))
    excluded = set(config.get("exclude_paths", set()))

    def is_excluded(path: Path) -> bool:
        as_given = str(path)
        return any(
            as_given == excl or as_given.endswith("/" + excl) for excl in excluded
        )

    return sorted({path for path in found if path.is_file() and not is_excluded(path)})


def rel_source(project: str, path: Path) -> str:
    """Provenance path as written into comments/manifest: <source-root-relative>."""
    config = PROJECTS[project]
    root = Path(config["source_root"])
    label = {
        "code-factory": "code-factory/specs",
        "auger-docs": "docs",
        "coding-hermes-director": "coding-hermes-director",
        "hermes-canopy": "hermes-canopy/specs",
        "fixture": "fixture",
    }.get(project, project)
    return f"{label}/{path.relative_to(root).as_posix()}"


def normalized_digest(text: str) -> str:
    """SHA-256 of the whitespace-normalized block text (the verbatim contract's unit)."""
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()


def validate_manifest(manifest: dict) -> None:
    """Refuse a manifest whose bookkeeping cannot prove zero-loss conversion (AC1/AC2).

    Every document must carry a section count equal to its block count, every skipped
    section must name a non-empty reason — a skip without a reason is a silent vanish —
    and every block must carry a `text_sha256` digest of its source-span text (AUG-179):
    without it the shipped corpus has no host-independent integrity record.
    """
    for document in manifest["documents"]:
        for block in document["blocks"]:
            digest = str(block.get("text_sha256", ""))
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise SystemExit(
                    f"{document['source']}: block {block.get('id')} carries no valid "
                    '"text_sha256" source digest — regenerate the manifest with '
                    "scripts/ingest_markdown_specs.py (AUG-179)"
                )
        if document["section_count"] != document["block_count"]:
            raise SystemExit(
                f"{document['source']}: {document['section_count']} section(s) but "
                f"{document['block_count']} block(s) — an unconverted section must appear in "
                "the skipped list WITH a reason"
            )
        for skipped in document["skipped"]:
            if not str(skipped.get("reason", "")).strip():
                raise SystemExit(
                    f"{document['source']}: skipped section {skipped.get('title')!r} carries "
                    "no reason — a skip must say why (AC1)"
                )
    totals = manifest["totals"]
    if totals["sections"] != totals["blocks"]:
        raise SystemExit(
            f"totals disagree: {totals['sections']} section(s) vs {totals['blocks']} block(s) "
            f"with {totals['skipped']} skipped — the counts must reconcile"
        )


def file_content_digest(path: Path) -> str:
    """Whole-file content hash (the AUG-204 dedupe unit): `normalized_digest` of the text."""
    return normalized_digest(path.read_text(encoding="utf-8", errors="replace"))


def source_revision(source_root: str | Path) -> str | None:
    """Git HEAD of the worktree owning `source_root` (AUG-198), or None.

    Recorded in the manifest as `source_revision` when determinable so the verbatim
    host leg can bind the corpus to the exact upstream state it was converted from.
    A source root outside git (or a host without git) simply omits the field — the
    manifest keeps its pre-AUG-198 shape and the leg keeps its pre-AUG-198 strictness.
    """
    try:
        proc = subprocess.run(
            ["git", "-C", str(source_root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    rev = proc.stdout.strip()
    return rev or None


def convert_source_document(
    project: str,
    path: Path,
    file_slug: str,
    out_path: Path,
    document_label: str,
    depends_on: tuple[str, ...] = (),
) -> dict:
    """Convert ONE markdown source into one XML document; return its manifest record.

    Shared by the AUG-176 glob pipeline and the AUG-204 full-tree pipeline. `file_slug`
    is decided by the CALLING pipeline (stem slug for the pinned AUG-176 flat set;
    parent-path-aware slug for full-tree files that share stems across directories).
    `depends_on` (AUG-177, empty for every AUG-176 project) is emitted as a
    `depends-on` attribute on the file's PREAMBLE block only — one edge per Blocks
    header, so the document-level dependency graph stays the one the source wrote.
    """
    config = PROJECTS[project]
    prefix = config["prefix"]
    scope = config["scope"]
    rel = rel_source(project, path)
    text = path.read_text(encoding="utf-8", errors="replace")
    sections = parse_sections(text)
    blocks: list[dict] = []
    skipped: list[dict] = []
    parts: list[str] = []
    for section in sections:
        bid = block_id(
            prefix,
            file_slug,
            (slug(section["title"])[:30] or "SECTION").rstrip("-"),
            section["ordinal"],
        )
        source = f"{rel}#{section['anchor']}".replace("--", "__")
        parts.append(f"  <!-- source: {source} -->")
        body = saxutils.escape(section["body"])
        # The align scanner resolves `ch:trace` markers in diff text against THIS repo;
        # a converted source quoting its own marker must not trip it. The XML numeric
        # character reference parses back to the identical text (an xml-structure change,
        # not a prose change — the loader unescapes it).
        body = body.replace("ch:trace", "ch&#58;trace")
        attributes = ""
        if depends_on and section["ordinal"] == 0:
            attributes = f' depends-on="{" ".join(depends_on)}"'
        parts.append(
            f'  <section id="{bid}" kind="section" status="active" version="1.0.0"'
            f"{attributes}"
            f' applies-to="{scope}">'
        )
        parts.append(body)
        parts.append("  </section>")
        blocks.append(
            {
                "id": bid,
                "title": section["title"],
                "anchor": section["anchor"],
                "source": f"{rel}#{section['anchor']}",
                # Digest of the SOURCE span this block was emitted from, whitespace-
                # normalized exactly as the verbatim test normalizes both sides. It is
                # computed from the source text, never from the emitted XML (AUG-179).
                "text_sha256": normalized_digest(section["body"]),
            }
        )
    document_id = block_id(prefix, file_slug, "DOC", 0).rsplit("-", 1)[0] + "-CORPUS"
    doc = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f"<!-- Converted from {rel} by scripts/ingest_markdown_specs.py (AUG-176).",
        "     Verbatim prose; provenance in the per-block source comments. -->",
        f'<spec xmlns="urn:auger:spec:1" id="{document_id}" version="1.0.0" '
        'schema-version="1.0">',
        *parts,
        "</spec>",
    ]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(doc) + "\n", encoding="utf-8")
    return {
        "source": rel,
        "source_abs": str(path),
        "document": document_label,
        "document_id": document_id,
        "section_count": len(sections),
        "block_count": len(blocks),
        "blocks": blocks,
        "skipped": skipped,
    }


def full_tree_paths(project: str) -> dict:
    """Classify every canonical .md of the source tree (AUG-204 sub-scope rules 1-3).

    first-class: build-spec, contracts, review, sections, DESIGN.md — rendered as
    first-class XML documents. `handbook/`: content-hash deduped against the
    first-class pool. `audit/`: provenance records, no render. The classification must
    cover EVERY .md under the source root — an orphan path refuses the run, so a new
    source directory can never silently fall outside the accounting.
    """
    config = PROJECTS[project]
    ft = config["full_tree"]
    root = Path(config["source_root"])

    def glob_set(patterns: list[str]) -> list[Path]:
        found: list[Path] = []
        for pattern in patterns:
            found.extend(root.glob(pattern))
        return sorted({p for p in found if p.is_file() and p.suffix == ".md"})

    first_class = glob_set(ft["first_class_globs"])
    pinned = glob_set(ft["stem_slug_globs"])
    handbook = sorted(p for p in (root / ft["dedupe_dir"]).rglob("*.md") if p.is_file())
    audit = sorted(p for p in (root / ft["audit_dir"]).rglob("*.md") if p.is_file())
    all_md = {p for p in root.rglob("*.md") if p.is_file()}
    covered = set(first_class) | set(handbook) | set(audit)
    orphans = sorted(all_md - covered)
    if orphans:
        raise SystemExit(
            f"full-tree classification incomplete: {len(orphans)} canonical .md "
            f"path(s) outside every scope (first-class/handbook/audit), e.g. "
            f"{orphans[0].relative_to(root).as_posix()} — extend the {project} "
            "full_tree scopes before regenerating (AUG-204: zero unaccounted paths)"
        )
    stray = sorted(set(pinned) - set(first_class))
    if stray:
        raise SystemExit(
            f"stem_slug_globs outside first_class_globs: "
            f"{stray[0].relative_to(root).as_posix()}"
        )
    return {
        "first_class": first_class,
        "pinned": pinned,
        "handbook": handbook,
        "audit": audit,
    }


def dedupe_handbook(first_class: list[Path], handbook: list[Path]) -> dict:
    """Content-hash dedupe of the handbook against the first-class pool (AUG-204 AC2).

    The hash is `file_content_digest` — sha256 of the whitespace-normalized whole-file
    text, the same normalization unit the block verbatim contract uses. A handbook file
    matching a canonical first-class source is `duplicate-of-canonical`; among the
    rest, the FIRST path in sorted order carrying a content hash is the
    `handbook-unique` render, and every later equal-hash path is
    `duplicate-of-handbook` pointing at that render.
    """
    canonical_by_hash: dict[str, Path] = {}
    for path in first_class:
        canonical_by_hash.setdefault(file_content_digest(path), path)
    plan: dict[Path, dict] = {}
    first_by_hash: dict[str, Path] = {}
    for path in handbook:  # sorted order: the first occurrence owns the render
        digest = file_content_digest(path)
        canonical = canonical_by_hash.get(digest)
        if canonical is not None:
            plan[path] = {
                "class": "duplicate-of-canonical",
                "canonical_source": canonical,
                "sha256": digest,
            }
            continue
        owner = first_by_hash.get(digest)
        if owner is not None:
            plan[path] = {
                "class": "duplicate-of-handbook",
                "canonical_source": owner,
                "sha256": digest,
            }
        else:
            first_by_hash[digest] = path
            plan[path] = {"class": "handbook-unique", "sha256": digest}
    return plan


def render_placement(paths: list[Path], source_root: Path, pinned: set[Path]) -> dict:
    """Corpus-relative render path + file slug per source file (AUG-204).

    Pinned files (the AUG-176 distilled set) keep their stem-slug ids and flat corpus
    placement byte-stable; every other file mirrors its source path under the corpus
    root and takes a parent-path-aware slug, with an md5-digest ladder for paths that
    would truncate to the same 24-char slug. Deterministic for a given file set.
    """
    placement: dict = {}
    used_slugs: set[str] = set()
    used_rels: set[str] = set()
    ordered = sorted(pinned) + sorted(p for p in paths if p not in pinned)
    for path in ordered:
        rel = path.relative_to(source_root)
        if path in pinned or rel.parent == Path("."):
            candidate = slug(rel.stem)[:24] or "DOC"
            if candidate in used_slugs:
                raise SystemExit(f"flat stem slug collision: {rel.as_posix()}")
            out_rel = f"{rel.stem}.xml"
        else:
            candidate = slug(f"{rel.parent.as_posix()}-{rel.stem}")[:24] or "DOC"
            if candidate in used_slugs:
                digest = hashlib.md5(rel.as_posix().encode("utf-8")).hexdigest()
                candidate = f"{candidate[:17].rstrip('-')}-{digest[:6].upper()}"
            out_rel = rel.with_suffix(".xml").as_posix()
        if candidate in used_slugs or out_rel in used_rels:
            raise SystemExit(
                f"render placement collision for {rel.as_posix()}: "
                f"slug={candidate} out={out_rel}"
            )
        used_slugs.add(candidate)
        used_rels.add(out_rel)
        placement[path] = (out_rel, candidate)
    return placement


def convert_project_full_tree(project: str, out_root: Path) -> dict:
    """AUG-204: convert the FULL canonical tree by directory scope.

    Spec-bearing directories render first-class; handbook files are content-hash
    deduped against the first-class pool (duplicates point at the render holding their
    content; unique normative content renders once); audit files become
    provenance/attachment records. Every canonical .md path is accounted in
    `<out_root>/coverage-manifest.json`; `manifest.json` keeps its AUG-176 shape and
    now covers every rendered document. Ids/placement are deterministic: same inputs
    -> byte-identical output.
    """
    config = PROJECTS[project]
    ft = config["full_tree"]
    root = Path(config["source_root"])
    out_root.mkdir(parents=True, exist_ok=True)
    classified = full_tree_paths(project)
    plan = dedupe_handbook(classified["first_class"], classified["handbook"])
    unique_handbook = sorted(
        p for p, info in plan.items() if info["class"] == "handbook-unique"
    )
    render_paths = sorted(classified["first_class"]) + unique_handbook
    placement = render_placement(render_paths, root, set(classified["pinned"]))

    manifest: dict = {
        "project": project,
        "source_root": config["source_root"],
        "source_label": config["source_label"],
        "id_scheme": "<PREFIX>-<FILE-SLUG>-<HEADING-SLUG>-S<ordinal> (see "
        "scripts/ingest_markdown_specs.py module docstring)",
        "digest_scheme": "text_sha256 = sha256 of the block's whitespace-normalized "
        "source-span text (see scripts/ingest_markdown_specs.py module docstring)",
        "documents": [],
        "excluded": EXCLUSIONS.get(project, []),
        "totals": {"files": 0, "sections": 0, "blocks": 0, "skipped": 0},
    }
    revision = source_revision(config["source_root"])
    if revision:
        manifest["source_revision"] = revision  # AUG-198: the upstream state bound here
    documents = []
    document_ids: dict = {}
    block_ids: dict = {}
    for path in render_paths:
        out_rel, file_slug = placement[path]
        record = convert_source_document(
            project, path, file_slug, out_root / out_rel, out_rel
        )
        documents.append(record)
        document_id = record["document_id"]
        if document_id in document_ids:
            raise SystemExit(f"duplicate document id: {document_id}")
        document_ids[document_id] = record["source"]
        for block in record["blocks"]:
            if block["id"] in block_ids:
                raise SystemExit(
                    f"duplicate block id {block['id']}: {record['source']} vs "
                    f"{block_ids[block['id']]}"
                )
            block_ids[block["id"]] = record["source"]
    documents.sort(key=lambda d: d["source"])
    manifest["documents"] = documents
    manifest["totals"] = {
        "files": len(documents),
        "sections": sum(d["section_count"] for d in documents),
        "blocks": sum(d["block_count"] for d in documents),
        "skipped": 0,
    }

    blocks_by_path = {Path(d["source_abs"]): d["block_count"] for d in documents}
    entries: list[dict] = []
    for path in classified["first_class"]:
        out_rel, _file_slug = placement[path]
        entries.append(
            {
                "path": path.relative_to(root).as_posix(),
                "class": "first-class",
                "render": out_rel,
                "sha256": file_content_digest(path),
                "bytes": path.stat().st_size,
                "blocks": blocks_by_path[path],
            }
        )
    for path in classified["handbook"]:
        rel = path.relative_to(root).as_posix()
        info = plan[path]
        entry: dict = {
            "path": rel,
            "class": info["class"],
            "sha256": info["sha256"],
            "bytes": path.stat().st_size,
        }
        if info["class"] == "handbook-unique":
            entry["render"] = placement[path][0]
            entry["blocks"] = blocks_by_path[path]
        else:
            owner = info["canonical_source"]
            entry["canonical_source"] = owner.relative_to(root).as_posix()
            entry["canonical_render"] = placement[owner][0]
        entries.append(entry)
    for path in classified["audit"]:
        entries.append(
            {
                "path": path.relative_to(root).as_posix(),
                "class": "audit-provenance",
                "record": {
                    "sha256": file_content_digest(path),
                    "bytes": path.stat().st_size,
                    "note": ft["audit_note"],
                },
            }
        )
    entries.sort(key=lambda e: e["path"])
    per_class = {
        name: 0
        for name in (
            "first-class",
            "handbook-unique",
            "duplicate-of-canonical",
            "duplicate-of-handbook",
            "audit-provenance",
        )
    }
    for entry in entries:
        per_class[entry["class"]] += 1
    coverage = {
        "project": project,
        "source_root": config["source_root"],
        "generated_by": "scripts/ingest_markdown_specs.py (AUG-204 full-tree scope)",
        "canonical_md_total": len(entries),
        "class_vocabulary": {
            "first-class": "spec-bearing source (build-spec, contracts, review, "
            "sections, DESIGN.md) — rendered as its own XML document",
            "handbook-unique": "handbook file whose normalized content matches no "
            "canonical render — unique normative content, rendered ONCE",
            "duplicate-of-canonical": "handbook file whose normalized content equals a "
            "canonical first-class source — provenance pointers, NO render of its own",
            "duplicate-of-handbook": "handbook file whose normalized content equals "
            "another handbook file's render — pointer to that render, NO own render",
            "audit-provenance": "audit transcript — provenance/attachment record, "
            "no render",
        },
        "dedupe": {
            "method": "sha256 of the whitespace-normalized full text "
            "(' '.join(text.split())) of each canonical .md, compared against the "
            "first-class pool, then within handbook (first sorted path owns the "
            "render)",
            "canonical_pool": len(classified["first_class"]),
        },
        "entries": entries,
        "totals": {**per_class, "total": len(entries)},
    }
    if len(entries) != len(set(e["path"] for e in entries)):
        raise SystemExit("duplicate paths in the coverage manifest")
    (out_root / ft["coverage_manifest"]).write_text(
        json.dumps(coverage, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    # Regeneration hygiene (recursive form of the AUG-176 rule): an XML document that
    # no longer maps to a rendered source must not linger anywhere under the corpus
    # root — the loader indexes every *.xml under the root, so a stale document
    # silently re-enters the corpus the classification just dropped.
    expected = {d["document"] for d in documents} | {
        "manifest.json",
        ft["coverage_manifest"],
    }
    for stale in out_root.rglob("*.xml"):
        if stale.relative_to(out_root).as_posix() not in expected:
            stale.unlink()
    validate_manifest(manifest)
    (out_root / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def convert_project(project: str, out_root: Path) -> dict:
    """Convert every source file of `project` into one XML document per source file.

    A project configured with `full_tree` (AUG-204) goes through the full-tree
    pipeline; every other project keeps the AUG-176 glob pipeline unchanged.
    """
    config = PROJECTS[project]
    if config.get("full_tree"):
        return convert_project_full_tree(project, out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    manifest: dict = {
        "project": project,
        "source_root": config["source_root"],
        "source_label": config["source_label"],
        "id_scheme": "<PREFIX>-<FILE-SLUG>-<HEADING-SLUG>-S<ordinal> (see "
        "scripts/ingest_markdown_specs.py module docstring)",
        "digest_scheme": "text_sha256 = sha256 of the block's whitespace-normalized "
        "source-span text (see scripts/ingest_markdown_specs.py module docstring)",
        "documents": [],
        "excluded": EXCLUSIONS.get(project, []),
        "totals": {"files": 0, "sections": 0, "blocks": 0, "skipped": 0},
    }
    revision = source_revision(config["source_root"])
    if revision:
        manifest["source_revision"] = revision  # AUG-198: the upstream state bound here
    paths = source_files(project)
    depends_plan: dict[Path, tuple[str, ...]] = {}
    depends_report: dict[Path, dict] = {}
    if config.get("blocks_depends"):
        # AUG-177: plan the Blocks-header -> depends-on edges BEFORE emission so a
        # cyclic/ambiguous declared graph refuses loudly and no edge is emitted half-done.
        depends_plan, depends_report = blocks_dependency_targets(project, paths)
    for path in paths:
        file_slug = slug(Path(path).stem)[:24] or "DOC"
        out_path = out_root / (Path(path).stem + ".xml")
        record = convert_source_document(
            project,
            path,
            file_slug,
            out_path,
            out_path.name,
            depends_on=depends_plan.get(path, ()),
        )
        if config.get("blocks_depends"):
            record["blocks_depends"] = depends_report[path]
            record["blocks_depends"]["depends_on_targets"] = list(
                depends_plan.get(path, ())
            )
        manifest["documents"].append(record)
        manifest["totals"]["files"] += 1
        manifest["totals"]["sections"] += record["section_count"]
        manifest["totals"]["blocks"] += record["block_count"]
        manifest["totals"]["skipped"] += len(record["skipped"])
    if config.get("blocks_depends"):
        # AUG-177 bookkeeping, additive keys the corpus loader and validate_manifest
        # ignore: how many declare-level edges were actually emitted and how many Blocks
        # tokens stayed unmapped (each with a named reason in the documents' records).
        manifest["totals"]["depends_edges"] = sum(
            len(d["blocks_depends"]["depends_on_targets"])
            for d in manifest["documents"]
            if d.get("blocks_depends")
        )
        manifest["totals"]["unresolved_dep_tokens"] = sum(
            len(d["blocks_depends"]["unresolved_tokens"])
            for d in manifest["documents"]
            if d.get("blocks_depends")
        )
    # Regeneration hygiene: an XML document that no longer maps to a source (an excluded
    # file's output from an earlier run, say) must not linger in the corpus root — the
    # loader indexes every *.xml under the root, so a stale document silently re-enters
    # the corpus the exclusion list just removed.
    expected = {Path(d["document"]).name for d in manifest["documents"]} | {
        "manifest.json"
    }
    for stale in out_root.glob("*.xml"):
        if stale.name not in expected:
            stale.unlink()
    validate_manifest(manifest)
    (out_root / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", choices=sorted(PROJECTS))
    parser.add_argument(
        "--out",
        default=None,
        help="corpus root (default: corpora/<project> under this repo)",
    )
    args = parser.parse_args(argv)
    out_root = Path(args.out) if args.out else REPO_ROOT / "corpora" / args.project
    manifest = convert_project(args.project, out_root)
    totals = manifest["totals"]
    print(
        f"{args.project}: {totals['files']} file(s), {totals['sections']} section(s) -> "
        f"{totals['blocks']} block(s), {totals['skipped']} skipped -> {out_root}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
