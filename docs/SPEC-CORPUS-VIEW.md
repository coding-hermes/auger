<!--
  GENERATED FILE — do not edit by hand. `specs/*.xml` is the source; this view is rendered from it
  by `auger spec render specs --out docs` (or `python3 scripts/gen_spec_view.py`) and pinned word
  for word by `tests/test_spec_render.py` and `tests/test_spec_corpus_view.py`.
  Change the XML, then regenerate: `auger spec render specs --out docs`
-->

# Authored spec corpus — generated view

`specs/` is the authored source (AUG-136). This view is rendered from it through auger's own corpus
loader (`auger.load_spec_corpus` — the loader every other `spec` verb uses too), so what follows is
what the CLI reads, including the prose of every block and every typed edge.
`SPEC-CORPUS-VIEW.html` is the same corpus rendered as the second view; neither view is
authoritative — the XML is. The narrative about the corpus lives in [SPEC-CORPUS.md](SPEC-CORPUS.md);
these files hold no hand-written claim.

## Measured size

- documents: 4
- blocks: 23
- references: 22
- schema version: 1.0
- paths: relative to the corpus root

## `spec-approval.xml`

document id: `AUGER-SPEC-APPROVAL` · version 1.0.0

### SPEC-APPROVAL-BIND · requirement · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-BIND`
- applies-to: `auger.spec.approval`
- verification: `test`
- verifies: `SPEC-APPROVAL-V1` `SPEC-APPROVAL-V2` `SPEC-APPROVAL-V3`

The approval leg binds an approved task packet to canonical board rows: a writer path runs `auger spec task-packet`, records the plan decision with `auger spec plan-approve --digest`, stamps packet id, packet digest, the generated trace marker and the ledger path onto the canonical loop row through `boardctl update --note` — never a hand-serialized JSONL edit — exports the approval-bound bind row through `auger spec task-export`, and then `auger spec judge-packet` accepts that row, because the bytes worker and judge read are the bytes that were approved. The checker that gates the recorded rows resolves the exporter's spec-root-relative provenance (`file.xml#ID`, the source the corpus loader itself stamps) before refusing it, so the write path's own output is committable.

### SPEC-APPROVAL-V1 · verification · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-V1`
- applies-to: `auger.spec.approval`
- method: `test`

Drives the writer (scripts/bind_row_approval.py) against a throwaway corpus, board and ledger, and asserts the whole bind arc: the ledger decision is recorded and read back, the canonical row's note carries packet id, digest, the trace marker, the ledger path and the judge-packet path (with criteria and identity untouched), the bind row carries the approved packet byte for byte, judge-packet exits 0 with a packet path on stdout, the tasks.jsonl physical diff is one touched line plus one appended line, and a second run is idempotent.

### SPEC-APPROVAL-V2 · verification · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-V2`
- applies-to: `auger.spec.approval`
- method: `test`

Change one block after approval: `spec judge-packet` exits 2 with `stale-plan-digest`, naming the approved digest and the current one. A new ledger decision for the tampered digest is recorded and the handoff STILL refuses (`board-row-not-approved-packet`, naming the row id) — a row digest cannot be silently refreshed; the loop recovers only through a third decision bound to the restored bytes.

### SPEC-APPROVAL-V3 · verification · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-V3`
- applies-to: `auger.spec.approval`
- method: `test`

The staged-diff checker resolves a recorded row's `spec=approval.xml#ID` value against the spec root the exporter loaded (the anchor must still land in that document), and still refuses a value that exists under neither the repository root nor the spec root — the exporter's own bytes are committable, fabricated ones are not.

### SPEC-APPROVAL-DISPATCH · requirement · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-DISPATCH`
- verification: `inspection`

A later wave owns the scheduler-dispatch surface; the approval leg writes no dispatch and starts no judge.

### SPEC-APPROVAL-AC1 · acceptance · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-AC1`
- applies-to: `auger.spec.approval`
- verification: `test`
- verifies: `SPEC-APPROVAL-BIND`

a writer path that for a spec-bearing row runs auger spec task-packet SPECSROOT --task TASKID, records the approval via auger spec plan-approve --plan PLANID --digest DIGEST --approver NAME --ledger DIR, and writes packet id, digest, trace and ledger path onto the canonical board row with boardctl update (style-preserving one-line physical diff).

### SPEC-APPROVAL-AC2 · acceptance · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-AC2`
- applies-to: `auger.spec.approval`
- verification: `test`
- verifies: `SPEC-APPROVAL-BIND`

after the write, auger spec judge-packet --plan PLANID --row ROWID --board .coding-hermes/board succeeds (exit 0, packet path on stdout) against the real board, proving the row carries what judge intake requires.

### SPEC-APPROVAL-AC3 · acceptance · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-AC3`
- applies-to: `auger.spec.approval`
- verification: `test`
- verifies: `SPEC-APPROVAL-BIND`

tamper evidence proven: change one block in the spec corpus after approval and judge-packet refuses with a typed refusal naming the offending ids; the row digest cannot be silently refreshed - a new ledger decision is required.

### SPEC-APPROVAL-AC4 · acceptance · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-AC4`
- applies-to: `auger.spec.approval`
- verification: `test`
- verifies: `SPEC-APPROVAL-BIND`

proven end-to-end on one real row in this repo with the row id, packet digest and ledger record named in the evidence.

### SPEC-APPROVAL-AC5 · acceptance · active · v1.0.0

- source: `spec-approval.xml#SPEC-APPROVAL-AC5`
- applies-to: `auger.spec.approval`
- verification: `test`
- verifies: `SPEC-APPROVAL-BIND`

no full-file re-serialization of tasks.jsonl (one removed plus one added physical line for the touched row); boardctl validate error count stays at the pre-write baseline of 0.

### AUG-201-APPROVAL · task · active · v1.0.0

- source: `spec-approval.xml#AUG-201-APPROVAL`
- applies-to: `auger.spec.approval`
- verification: `test`
- in-scope: `SPEC-APPROVAL-BIND`
- out-of-scope: `SPEC-APPROVAL-DISPATCH`
- acceptance: `SPEC-APPROVAL-AC1` `SPEC-APPROVAL-AC2` `SPEC-APPROVAL-AC3` `SPEC-APPROVAL-AC4` `SPEC-APPROVAL-AC5`

Bind the approved AUG-201 task packet, its plan digest and its ledger record to the canonical board row, so worker and judge read the same bytes.

## `spec-graph.xml`

document id: `AUGER-SPEC-GRAPH` · version 1.0.0

### SPEC-GRAPH-CORPUS · requirement · active · v1.0.0

- source: `spec-graph.xml#SPEC-GRAPH-CORPUS`
- applies-to: `auger.spec.load auger.spec.validate auger.spec.check`
- verification: `test`
- verifies: `SPEC-GRAPH-CORPUS-V1` `SPEC-GRAPH-CORPUS-V2`

`auger spec validate` and `auger spec check` read one corpus through one loader: every `*.xml` file below the spec root is indexed, each document's root element is `<spec>` in the `urn:auger:spec:1` namespace carrying `schema-version="1.0"`, `id` and `version`, and a document declaring a DOCTYPE or ENTITY is refused (`external-entity-forbidden`). Because both verbs hand the same documents to the same obligation pass, one corpus earns one verdict and one diagnostic, and a document the published XSD rejects is refused (`schema-invalid`) even where the code's own rules would have accepted it.

### SPEC-GRAPH-CORPUS-V1 · verification · active · v1.0.0

- source: `spec-graph.xml#SPEC-GRAPH-CORPUS-V1`
- applies-to: `auger.spec.load auger.spec.validate auger.spec.check`
- method: `test`

Drives `spec validate` and `spec check` as subprocesses over every fixture corpus root and asserts the same exit code, the same diagnostic (byte-identical stderr on refusal) and the same verdict on acceptance.

### SPEC-GRAPH-CORPUS-V2 · verification · active · v1.0.0

- source: `spec-graph.xml#SPEC-GRAPH-CORPUS-V2`
- applies-to: `auger.spec.load auger.spec.validate auger.spec.check`
- method: `test`

A well-formed document whose only defect is an attribute the grammar does not declare is refused by both verbs with `schema-invalid`, naming the document and the attribute — the backstop the code's own rules leave open.

## `spec-verbs.xml`

document id: `AUGER-SPEC-VERBS` · version 1.0.0

### SPEC-VERBS-SELECTION · requirement · active · v1.0.0

- source: `spec-verbs.xml#SPEC-VERBS-SELECTION`
- applies-to: `auger.spec.select`
- verification: `test`
- verifies: `SPEC-VERBS-SELECTION-V1`

`auger spec list` and `auger spec assemble` select blocks by `--id`, `--kind`, `--applies-to`, `--status` and `--version`, ANDing criteria across flags and ORing repeated values within one flag. An assembly contains the matched blocks plus their explicit closure — forward `depends-on` and inverse `verifies`, so a requirement pulls the criteria and verifications that name it — and `--no-deps` emits the matched set alone.

### SPEC-VERBS-SELECTION-AC1 · acceptance · active · v1.0.0

- source: `spec-verbs.xml#SPEC-VERBS-SELECTION-AC1`
- applies-to: `auger.spec.select`
- verification: `test`
- verifies: `SPEC-VERBS-SELECTION`

`auger spec assemble <root> --out <file>` with no selector exits 2, prints `spec error (empty-selector)` on stderr, prints nothing on stdout, and creates no file: assembly is never a silent whole-corpus dump.

### SPEC-VERBS-SELECTION-V1 · verification · active · v1.0.0

- source: `spec-verbs.xml#SPEC-VERBS-SELECTION-V1`
- applies-to: `auger.spec.select`
- method: `test`

Assembles one requirement from a two-file fixture corpus and asserts the emitted ids are the requirement, its acceptance criterion and its `depends-on` target, in provenance order, with the edge that pulled each dependency and `refs=`-only blocks never expanded.

### SPEC-VERBS-SELECTION-V2 · verification · active · v1.0.0

- source: `spec-verbs.xml#SPEC-VERBS-SELECTION-V2`
- applies-to: `auger.spec.select`
- method: `test`

Runs `spec assemble` with no selector and an `--out` target, asserting exit 2, empty stdout, the `empty-selector` error class, and that the target was never created.

## `verification.xml`

document id: `AUGER-SPEC-OBLIGATIONS` · version 1.0.0

### SPEC-OBL-CONSUMER · requirement · active · v1.0.0

- source: `verification.xml#SPEC-OBL-CONSUMER`
- applies-to: `auger.spec.obligation`
- verification: `test`
- verifies: `SPEC-OBL-CONSUMER-V1` `SPEC-OBL-CONSUMER-V2`

A test obligation's `path` and `selector` are repository-relative and resolve inside the repository that CONSUMES the corpus: a consumer repository's own git-tracked test file is accepted by `spec validate` and `spec check`, and `spec bundle` returns that `path` and `selector` verbatim with the registered runner's argv vector. `--repo-root DIR` names the consuming repository when the corpus lives outside it. With no resolvable root the run refuses (`unresolvable-repo-root`) rather than grading the obligation against Auger's own checkout.

### SPEC-OBL-CONSUMER-V1 · verification · active · v1.0.0

- source: `verification.xml#SPEC-OBL-CONSUMER-V1`
- applies-to: `auger.spec.obligation`
- method: `test`
- rollback: `tracked-test`

Builds a fresh consumer repository with its own tracked `tests/test_marker.py`, validates and checks the corpus that names it, and asserts the bundle carries `path="tests/test_marker.py"` and `selector="test_marker"` with no Auger path in the resolved fields. Rolling this behaviour back is exercised by the same tracked test (`rollback="tracked-test"`, AUG-143).

### SPEC-OBL-CONSUMER-V2 · verification · active · v1.0.0

- source: `verification.xml#SPEC-OBL-CONSUMER-V2`
- applies-to: `auger.spec.obligation`
- method: `test`

Points a corpus outside any work tree at `tests/test_xml_specs.py`, which exists and is tracked in Auger's own checkout, and asserts the run refuses with `unresolvable-repo-root` and names `--repo-root` as the fix.

### SPEC-OBL-RUNNER · requirement · active · v1.0.0

- source: `verification.xml#SPEC-OBL-RUNNER`
- applies-to: `auger.spec.obligation`
- verification: `test`
- verifies: `SPEC-OBL-RUNNER-V1`

A `<verification>` or `<test>` block that points at a test carries `runner`, `path` and `selector` together. `runner` is an identifier in Auger's registry — today only `pytest` — serialized to the argv vector `<current Python> -m pytest`; anything else, including a shell string such as `bash -c`, is refused (`invalid-test-ref`), so XML never executes a command.

### SPEC-OBL-RUNNER-V1 · verification · active · v1.0.0

- source: `verification.xml#SPEC-OBL-RUNNER-V1`
- applies-to: `auger.spec.obligation`
- method: `test`
- rollback: `unsupported`

Asserts a resolved obligation's runner is the argv list `[sys.executable, "-m", "pytest"]`, then writes a `<test runner="bash -c">` obligation and asserts validation refuses it with `invalid-test-ref`. Nothing is written to a repository on this path, so there is no rollback to exercise — declared, not left to a reader's guess (`rollback="unsupported"`, AUG-143).

## Reference index

| from | edge | to |
| --- | --- | --- |
| `SPEC-APPROVAL-BIND` | `verifies` | `SPEC-APPROVAL-V1` |
| `SPEC-APPROVAL-BIND` | `verifies` | `SPEC-APPROVAL-V2` |
| `SPEC-APPROVAL-BIND` | `verifies` | `SPEC-APPROVAL-V3` |
| `SPEC-APPROVAL-AC1` | `verifies` | `SPEC-APPROVAL-BIND` |
| `SPEC-APPROVAL-AC2` | `verifies` | `SPEC-APPROVAL-BIND` |
| `SPEC-APPROVAL-AC3` | `verifies` | `SPEC-APPROVAL-BIND` |
| `SPEC-APPROVAL-AC4` | `verifies` | `SPEC-APPROVAL-BIND` |
| `SPEC-APPROVAL-AC5` | `verifies` | `SPEC-APPROVAL-BIND` |
| `AUG-201-APPROVAL` | `in-scope` | `SPEC-APPROVAL-BIND` |
| `AUG-201-APPROVAL` | `out-of-scope` | `SPEC-APPROVAL-DISPATCH` |
| `AUG-201-APPROVAL` | `acceptance` | `SPEC-APPROVAL-AC1` |
| `AUG-201-APPROVAL` | `acceptance` | `SPEC-APPROVAL-AC2` |
| `AUG-201-APPROVAL` | `acceptance` | `SPEC-APPROVAL-AC3` |
| `AUG-201-APPROVAL` | `acceptance` | `SPEC-APPROVAL-AC4` |
| `AUG-201-APPROVAL` | `acceptance` | `SPEC-APPROVAL-AC5` |
| `SPEC-GRAPH-CORPUS` | `verifies` | `SPEC-GRAPH-CORPUS-V1` |
| `SPEC-GRAPH-CORPUS` | `verifies` | `SPEC-GRAPH-CORPUS-V2` |
| `SPEC-VERBS-SELECTION` | `verifies` | `SPEC-VERBS-SELECTION-V1` |
| `SPEC-VERBS-SELECTION-AC1` | `verifies` | `SPEC-VERBS-SELECTION` |
| `SPEC-OBL-CONSUMER` | `verifies` | `SPEC-OBL-CONSUMER-V1` |
| `SPEC-OBL-CONSUMER` | `verifies` | `SPEC-OBL-CONSUMER-V2` |
| `SPEC-OBL-RUNNER` | `verifies` | `SPEC-OBL-RUNNER-V1` |
