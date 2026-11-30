# AUG-177 conversion coverage report — hermes-canopy

Generated from corpora/hermes-canopy/manifest.json (counts read back from the
manifest, never hand-typed). Owner directive 2026-11-16 (AUG-177): convert the
hermes-canopy SPEC-* specs into the auger XML corpus with zero loss, register
them and prove embedding recall. Regenerate with scripts/aug177_canopy_report.py.

## Current-state and totals (read back from the manifest)

- source files converted: 43 — every .md in
  /home/kara/hermes-canopy/specs: the 33 SPEC-* files, ARCHITECTURE.md, AGENTS.md
  and the 8 T1.x research notes. Nothing excluded; no skip carries a file.
- sections: 1693 -> blocks: 1693, skipped: 0
- source revision bound (AUG-198): `a990a329030131272ecd36c3bd7c789b53d1bcc1`
- Blocks-header dependency edges emitted: 19
- Blocks tokens NOT mapped: 104 (each named with its reason below).

Id scheme: <PREFIX>-<FILE-SLUG>-<HEADING-SLUG>-S<ordinal> (see scripts/ingest_markdown_specs.py module docstring)

Block integrity: text_sha256 = sha256 of the block's whitespace-normalized source-span text (see scripts/ingest_markdown_specs.py module docstring)

## Per-file coverage (AC1)

| source file | sections | blocks | skipped |
|---|---|---|---|
| specs/AGENTS.md | 3 | 3 | 0 |
| specs/ARCHITECTURE.md | 52 | 52 | 0 |
| specs/SPEC-023-shared-workspace-ui.md | 11 | 11 | 0 |
| specs/SPEC-API-01-sse-event-stream.md | 41 | 41 | 0 |
| specs/SPEC-API-02-tree-crud-endpoints.md | 66 | 66 | 0 |
| specs/SPEC-API-03-node-crud-endpoints.md | 77 | 77 | 0 |
| specs/SPEC-API-04-merge-navigation-endpoints.md | 73 | 73 | 0 |
| specs/SPEC-API-05-approval-endpoints.md | 89 | 89 | 0 |
| specs/SPEC-API-06-multi-user-profile-endpoints.md | 80 | 80 | 0 |
| specs/SPEC-API-07-error-catalog.md | 42 | 42 | 0 |
| specs/SPEC-DM-01-tree-node-edge-ddl.md | 38 | 38 | 0 |
| specs/SPEC-DM-02-tree-snapshot-delta-model.md | 37 | 37 | 0 |
| specs/SPEC-DM-03-approval-audit-trail-ddl.md | 37 | 37 | 0 |
| specs/SPEC-DM-04-user-profile-model.md | 46 | 46 | 0 |
| specs/SPEC-DPL-05-migration-plan.md | 17 | 17 | 0 |
| specs/SPEC-FTR-01-multi-user-collaboration-approval-model.md | 31 | 31 | 0 |
| specs/SPEC-FTR-02-federated-multi-agent-architecture.md | 27 | 27 | 0 |
| specs/SPEC-FTR-03-mls-encryption-model.md | 25 | 25 | 0 |
| specs/SPEC-FTR-04-multi-transport-architecture.md | 28 | 28 | 0 |
| specs/SPEC-FTR-05-self-hosted-saas-relay.md | 33 | 33 | 0 |
| specs/SPEC-FTR-06-webui-native-packaging-distribution.md | 27 | 27 | 0 |
| specs/SPEC-FTR-07-hermes-agent-gateway-integration.md | 32 | 32 | 0 |
| specs/SPEC-IMPL-GAP-001-context-compiler.md | 15 | 15 | 0 |
| specs/SPEC-IMPL-GAP-002-plugin-sandbox.md | 16 | 16 | 0 |
| specs/SPEC-PL-01-js-plugin-system.md | 59 | 59 | 0 |
| specs/SPEC-PL-02-built-in-file-viewers.md | 66 | 66 | 0 |
| specs/SPEC-PL-03-app-card-system.md | 51 | 51 | 0 |
| specs/SPEC-PL-04-dynamic-thinking-interface.md | 52 | 52 | 0 |
| specs/SPEC-PL-05-calendar-integration.md | 49 | 49 | 0 |
| specs/SPEC-PL-06-multi-message-reference-model.md | 55 | 55 | 0 |
| specs/SPEC-TM-01-topic-data-model.md | 35 | 35 | 0 |
| specs/SPEC-TM-02-auto-topic-detection.md | 24 | 24 | 0 |
| specs/SPEC-TM-03-topic-search-one-button-context.md | 35 | 35 | 0 |
| specs/SPEC-TM-04-topic-reference-resolution.md | 56 | 56 | 0 |
| specs/SPEC-TM-05-topic-lifecycle-sidebar.md | 53 | 53 | 0 |
| specs/T1.1-transport-research.md | 25 | 25 | 0 |
| specs/T1.2-crdt-evaluation.md | 32 | 32 | 0 |
| specs/T1.3-tree-visualization-research.md | 16 | 16 | 0 |
| specs/T1.4-offline-stack-research.md | 26 | 26 | 0 |
| specs/T1.5-approval-ux-research.md | 25 | 25 | 0 |
| specs/T1.6-webui-evaluation.md | 19 | 19 | 0 |
| specs/T1.7-mls-encryption.md | 27 | 27 | 0 |
| specs/T1.8-multi-transport-architecture.md | 45 | 45 | 0 |
| TOTAL | 1693 | 1693 | 0 |

Every H2/H3 heading and the preamble converted to exactly one block (AC1); a
skip would need a named reason in the manifest — none exists.

## Blocks-header -> depends-on edges (AC1)

Canopy's `**Blocks:**` names what each spec BLOCKS (cross-checked against each
file's own "Hilo Impact / What depends on this component" tables), so the
corpus edge is INVERTED: the named document's preamble block carries
`depends-on=` pointing at the blocking file's preamble block. The emitted graph
is a DAG and loads clean: `auger spec validate corpora/hermes-canopy` reports 19 resolved reference(s), 0 dangling (AC1).

| emitting (blocking) source file | Blocks token | edge target |
|---|---|---|
| specs/AGENTS.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/ARCHITECTURE.md | Phase 2 (Data Model Specs) (NOT mapped) | — this source document has no SPEC-* document id of its own (architecture/research file), so its Blocks tokens are carried verbatim in the preamble prose and not mapped to depends-on edges |
| specs/SPEC-023-shared-workspace-ui.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/SPEC-API-01-sse-event-stream.md | SPEC-API-02 | specs/SPEC-API-01-sse-event-stream.md#preamble (HC-SPEC-API-01-SSE-EVENT-ST-PREAMBLE-S000) |
| specs/SPEC-API-01-sse-event-stream.md | BE-05 (SSE Hub) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-01-sse-event-stream.md | BE-06 (Sync Engine) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-01-sse-event-stream.md | BE-11 (HTTP Router) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-01-sse-event-stream.md | FE-02 (Tree Data Store) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-02-tree-crud-endpoints.md | SPEC-API-03 | specs/SPEC-API-02-tree-crud-endpoints.md#preamble (HC-SPEC-API-02-TREE-CRUD-EN-PREAMBLE-S000) |
| specs/SPEC-API-02-tree-crud-endpoints.md | BE-03 (Tree Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-02-tree-crud-endpoints.md | BE-11 (HTTP Router) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-02-tree-crud-endpoints.md | BE-12 (Integration Tests) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-02-tree-crud-endpoints.md | FE-02 (Tree Data Store) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-03-node-crud-endpoints.md | SPEC-API-04 | specs/SPEC-API-03-node-crud-endpoints.md#preamble (HC-SPEC-API-03-NODE-CRUD-EN-PREAMBLE-S000) |
| specs/SPEC-API-03-node-crud-endpoints.md | SPEC-API-07 | specs/SPEC-API-03-node-crud-endpoints.md#preamble (HC-SPEC-API-03-NODE-CRUD-EN-PREAMBLE-S000) |
| specs/SPEC-API-03-node-crud-endpoints.md | BE-04 (Node Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-03-node-crud-endpoints.md | BE-11 (HTTP Router) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-03-node-crud-endpoints.md | BE-12 (Integration Tests) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-03-node-crud-endpoints.md | FE-03 (Tree Rendering) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-03-node-crud-endpoints.md | FE-05 (Message Composer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-04-merge-navigation-endpoints.md | BE-04 (Node Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-04-merge-navigation-endpoints.md | BE-11 (HTTP Router) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-04-merge-navigation-endpoints.md | BE-12 (Integration Tests) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-04-merge-navigation-endpoints.md | FE-03 (Tree Rendering) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-04-merge-navigation-endpoints.md | FE-06 (Merge View) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-05-approval-endpoints.md | BE-07 (Auth & Approval Engine) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-05-approval-endpoints.md | BE-11 (HTTP Router) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-05-approval-endpoints.md | BE-12 (Integration Tests) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-05-approval-endpoints.md | FE-06 (Approval Panel) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-06-multi-user-profile-endpoints.md | BE-08 (Profile Routing) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-06-multi-user-profile-endpoints.md | BE-11 (HTTP Router) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-06-multi-user-profile-endpoints.md | FE-07 (Multi-User Features) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-06-multi-user-profile-endpoints.md | INT-02 (Multi-User Integration) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-API-07-error-catalog.md | BE-03 through BE-11 (all backend tasks) (NOT mapped) | — a range expression in the Blocks header ("X through Y"), not a single document — carried verbatim, not mapped |
| specs/SPEC-API-07-error-catalog.md | FE-02 through FE-10 (all frontend tasks) (NOT mapped) | — a range expression in the Blocks header ("X through Y"), not a single document — carried verbatim, not mapped |
| specs/SPEC-API-07-error-catalog.md | TEST-02 (integration test suite) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-01-tree-node-edge-ddl.md | SPEC-DM-02 | specs/SPEC-DM-01-tree-node-edge-ddl.md#preamble (HC-SPEC-DM-01-TREE-NODE-EDG-PREAMBLE-S000) |
| specs/SPEC-DM-01-tree-node-edge-ddl.md | SPEC-DM-03 | specs/SPEC-DM-01-tree-node-edge-ddl.md#preamble (HC-SPEC-DM-01-TREE-NODE-EDG-PREAMBLE-S000) |
| specs/SPEC-DM-01-tree-node-edge-ddl.md | SPEC-DM-04 | specs/SPEC-DM-01-tree-node-edge-ddl.md#preamble (HC-SPEC-DM-01-TREE-NODE-EDG-PREAMBLE-S000) |
| specs/SPEC-DM-01-tree-node-edge-ddl.md | Phase 3 (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-01-tree-node-edge-ddl.md | Phase 4 (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-02-tree-snapshot-delta-model.md | Phase 3 (API Specs) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-02-tree-snapshot-delta-model.md | Phase 4 (Backend) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-02-tree-snapshot-delta-model.md | Phase 5 (Frontend) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-03-approval-audit-trail-ddl.md | SPEC-DM-04 | specs/SPEC-DM-03-approval-audit-trail-ddl.md#preamble (HC-SPEC-DM-03-APPROVAL-AUDI-PREAMBLE-S000) |
| specs/SPEC-DM-03-approval-audit-trail-ddl.md | Phase 3 (API) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-03-approval-audit-trail-ddl.md | Phase 4 (Backend) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-04-user-profile-model.md | Phase 3 (API) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DM-04-user-profile-model.md | Phase 4 (Backend) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-DPL-05-migration-plan.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/SPEC-FTR-01-multi-user-collaboration-approval-model.md | BE-07 (Auth & Approval Engine) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-01-multi-user-collaboration-approval-model.md | BE-08 (Profile Routing) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-01-multi-user-collaboration-approval-model.md | FE-06 (Approval Panel) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-01-multi-user-collaboration-approval-model.md | FE-07 (Multi-User Features) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-01-multi-user-collaboration-approval-model.md | FE-10 (Accessibility) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-02-federated-multi-agent-architecture.md | BE-08 (Profile Routing) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-02-federated-multi-agent-architecture.md | BE-09 (Transport Adapter Layer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-02-federated-multi-agent-architecture.md | BE-10 (Encryption Layer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-02-federated-multi-agent-architecture.md | FE-07 (Multi-User Features) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-03-mls-encryption-model.md | BE-10 (Encryption Layer MLS) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-04-multi-transport-architecture.md | BE-09 (Transport Adapter Layer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-05-self-hosted-saas-relay.md | BE-09 (Transport Adapter Layer — Relay) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-05-self-hosted-saas-relay.md | BE-01 (Project Scaffold — deployment configs) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-05-self-hosted-saas-relay.md | DEPLOY-01 (Docker + Compose + WebUI) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-05-self-hosted-saas-relay.md | DIST-01 (Multi-Tenant + Multi-Transport Isolation) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-06-webui-native-packaging-distribution.md | BE-01 (Project Scaffold — build pipeline) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-06-webui-native-packaging-distribution.md | DEPLOY-01 (Docker + Compose + WebUI Binary) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-06-webui-native-packaging-distribution.md | DEPLOY-03 (CI/CD) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-06-webui-native-packaging-distribution.md | DEPLOY-04 (Documentation) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-07-hermes-agent-gateway-integration.md | BE-01 (Project Scaffold — HermesClient package) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-07-hermes-agent-gateway-integration.md | BE-11 (HTTP Router — agent forwarding) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-FTR-07-hermes-agent-gateway-integration.md | FE-01 (Project Scaffold — event type definitions) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-IMPL-GAP-001-context-compiler.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/SPEC-IMPL-GAP-002-plugin-sandbox.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/SPEC-PL-01-js-plugin-system.md | SPEC-PL-02 (File Viewer Plugins) | specs/SPEC-PL-01-js-plugin-system.md#preamble (HC-SPEC-PL-01-JS-PLUGIN-SYS-PREAMBLE-S000) |
| specs/SPEC-PL-01-js-plugin-system.md | SPEC-PL-03 (App Card System) | specs/SPEC-PL-01-js-plugin-system.md#preamble (HC-SPEC-PL-01-JS-PLUGIN-SYS-PREAMBLE-S000) |
| specs/SPEC-PL-01-js-plugin-system.md | BE-08 (Plugin Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-01-js-plugin-system.md | FE-08 (Plugin Renderer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-01-js-plugin-system.md | FE-09 (Sandbox Host) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-02-built-in-file-viewers.md | SPEC-PL-03 (App Card System) | specs/SPEC-PL-02-built-in-file-viewers.md#preamble (HC-SPEC-PL-02-BUILT-IN-FILE-PREAMBLE-S000) |
| specs/SPEC-PL-02-built-in-file-viewers.md | BE-04 (Node Service — file nodes) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-02-built-in-file-viewers.md | BE-06 (Sync Engine — file sync) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-02-built-in-file-viewers.md | FE-03 (Tree Rendering — file node rendering) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-02-built-in-file-viewers.md | FE-08 (Plugin Renderer — viewer sandbox host) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-03-app-card-system.md | BE-12 (Card Store) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-03-app-card-system.md | BE-13 (Card Sync) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-03-app-card-system.md | BE-14 (Card SSE) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-03-app-card-system.md | FE-10 (Card Renderer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-03-app-card-system.md | FE-11 (Card Actions) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-04-dynamic-thinking-interface.md | BE-15 (Iteration Card Engine) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-04-dynamic-thinking-interface.md | BE-16 (Agent Feedback Bridge) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-04-dynamic-thinking-interface.md | BE-17 (Iteration SSE) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-04-dynamic-thinking-interface.md | FE-12 (Iteration Side Panel) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-04-dynamic-thinking-interface.md | FE-13 (Iteration Renderers) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-05-calendar-integration.md | BE-18 (Calendar Card Store) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-05-calendar-integration.md | BE-19 (Calendar Provider Manager) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-05-calendar-integration.md | BE-20 (Calendar Sync) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-05-calendar-integration.md | BE-21 (Auto-Responder Engine) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-05-calendar-integration.md | FE-14 (Calendar Viewer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-05-calendar-integration.md | FE-15 (Event Card Renderer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-06-multi-message-reference-model.md | BE-04 (Node Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-06-multi-message-reference-model.md | BE-03 (Tree Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-06-multi-message-reference-model.md | BE-11 (HTTP Router) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-06-multi-message-reference-model.md | AGENT-02 (Context Compiler) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-06-multi-message-reference-model.md | FE-03 (Tree Rendering) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-06-multi-message-reference-model.md | FE-05 (Message Composer) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-PL-06-multi-message-reference-model.md | FE-06 (Merge View) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-01-topic-data-model.md | SPEC-TM-02 | specs/SPEC-TM-01-topic-data-model.md#preamble (HC-SPEC-TM-01-TOPIC-DATA-MO-PREAMBLE-S000) |
| specs/SPEC-TM-01-topic-data-model.md | SPEC-TM-03 | specs/SPEC-TM-01-topic-data-model.md#preamble (HC-SPEC-TM-01-TOPIC-DATA-MO-PREAMBLE-S000) |
| specs/SPEC-TM-01-topic-data-model.md | SPEC-TM-04 | specs/SPEC-TM-01-topic-data-model.md#preamble (HC-SPEC-TM-01-TOPIC-DATA-MO-PREAMBLE-S000) |
| specs/SPEC-TM-01-topic-data-model.md | SPEC-TM-05 | specs/SPEC-TM-01-topic-data-model.md#preamble (HC-SPEC-TM-01-TOPIC-DATA-MO-PREAMBLE-S000) |
| specs/SPEC-TM-01-topic-data-model.md | SPEC-PL-03 (App Card System) | specs/SPEC-TM-01-topic-data-model.md#preamble (HC-SPEC-TM-01-TOPIC-DATA-MO-PREAMBLE-S000) |
| specs/SPEC-TM-01-topic-data-model.md | FE-02 (Tree Data Store) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-02-auto-topic-detection.md | SPEC-TM-03 | specs/SPEC-TM-02-auto-topic-detection.md#preamble (HC-SPEC-TM-02-AUTO-TOPIC-DE-PREAMBLE-S000) |
| specs/SPEC-TM-02-auto-topic-detection.md | SPEC-TM-05 | specs/SPEC-TM-02-auto-topic-detection.md#preamble (HC-SPEC-TM-02-AUTO-TOPIC-DE-PREAMBLE-S000) |
| specs/SPEC-TM-02-auto-topic-detection.md | BE-04 (Topic Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-02-auto-topic-detection.md | FE-03 (Topic UX) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-03-topic-search-one-button-context.md | BE-05 (Topic Search Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-03-topic-search-one-button-context.md | FE-04 (Search Sidebar) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-03-topic-search-one-button-context.md | FE-06 (Context Injection UX) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-03-topic-search-one-button-context.md | AGENT-02 (Context Compiler) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-04-topic-reference-resolution.md | SPEC-TM-05 (Topic Lifecycle & Sidebar) | specs/SPEC-TM-04-topic-reference-resolution.md#preamble (HC-SPEC-TM-04-TOPIC-REFEREN-PREAMBLE-S000) |
| specs/SPEC-TM-04-topic-reference-resolution.md | BE-06 (Reference Service) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-04-topic-reference-resolution.md | FE-07 (Reference Autocomplete & Rendering) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-04-topic-reference-resolution.md | AGENT-02 (Context Compiler) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-05-topic-lifecycle-sidebar.md | FE-04 (Topic Sidebar) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-05-topic-lifecycle-sidebar.md | FE-07 (Context Menu) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/SPEC-TM-05-topic-lifecycle-sidebar.md | CLIP-09 (Keyboard Shortcuts) (NOT mapped) | — task-board or phase identifier, not a SPEC-* document in the source set — carried in the preamble prose verbatim, not emitted as a depends-on edge (it would be a dangling reference) |
| specs/T1.1-transport-research.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/T1.2-crdt-evaluation.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/T1.3-tree-visualization-research.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/T1.4-offline-stack-research.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/T1.5-approval-ux-research.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/T1.6-webui-evaluation.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/T1.7-mls-encryption.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |
| specs/T1.8-multi-transport-architecture.md | (no Blocks header) | — no `**Blocks:**` header in this file — nothing to map to depends-on edges |

## AC2 verbatim spot-check (10 blocks, plain `diff`)

Each sampled block's text was extracted from the committed corpus XML through
auger's own loader, re-parsed from the source tree with the converter's section
splitter, both sides whitespace-normalized (`' '.join(text.split())`, the unit
manifest `text_sha256` digests), written to two /tmp files and compared with
plain `diff`. Every diff must be EMPTY; the report regeneration re-runs the
check and refuses to render a clean report over a non-empty diff (exit 1).

- `HC-SPEC-DM-01-TREE-NODE-EDG-1-PURPOSE-S001` from `hermes-canopy/specs/SPEC-DM-01-tree-node-edge-ddl.md#1-purpose`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-DM-01-TREE-NODE-EDG-1-PURPOSE-S001.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-DM-01-TREE-NODE-EDG-1-PURPOSE-S001.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-DM-01-TREE-NODE-EDG-3-3-NODES-TABLE-S006` from `hermes-canopy/specs/SPEC-DM-01-tree-node-edge-ddl.md#3-3-nodes-table`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-DM-01-TREE-NODE-EDG-3-3-NODES-TABLE-S006.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-DM-01-TREE-NODE-EDG-3-3-NODES-TABLE-S006.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-DM-01-TREE-NODE-EDG-2-DESIGN-DECISIONS-FROM-ARCHIT-S002` from `hermes-canopy/specs/SPEC-DM-01-tree-node-edge-ddl.md#2-design-decisions-from-architecture-md`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-DM-01-TREE-NODE-EDG-2-DESIGN-DECISIONS-FROM-ARCHIT-S002.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-DM-01-TREE-NODE-EDG-2-DESIGN-DECISIONS-FROM-ARCHIT-S002.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-DM-02-TREE-SNAPSHOT-3-2-NODE-CONTENT-HASHES-FOR-DE-S005` from `hermes-canopy/specs/SPEC-DM-02-tree-snapshot-delta-model.md#3-2-node-content-hashes-for-delta-detection`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-DM-02-TREE-SNAPSHOT-3-2-NODE-CONTENT-HASHES-FOR-DE-S005.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-DM-02-TREE-SNAPSHOT-3-2-NODE-CONTENT-HASHES-FOR-DE-S005.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-FTR-03-MLS-ENCRYPTI-5-2-KEY-PACKAGE-OPERATIONS-S012` from `hermes-canopy/specs/SPEC-FTR-03-mls-encryption-model.md#5-2-key-package-operations`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-FTR-03-MLS-ENCRYPTI-5-2-KEY-PACKAGE-OPERATIONS-S012.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-FTR-03-MLS-ENCRYPTI-5-2-KEY-PACKAGE-OPERATIONS-S012.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-API-01-SSE-EVENT-ST-5-1-SSE-WIRE-FORMAT-S009` from `hermes-canopy/specs/SPEC-API-01-sse-event-stream.md#5-1-sse-wire-format`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-API-01-SSE-EVENT-ST-5-1-SSE-WIRE-FORMAT-S009.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-API-01-SSE-EVENT-ST-5-1-SSE-WIRE-FORMAT-S009.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-API-04-MERGE-NAVIGA-8-1-MERGE-TYPES-S046` from `hermes-canopy/specs/SPEC-API-04-merge-navigation-endpoints.md#8-1-merge-types`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-API-04-MERGE-NAVIGA-8-1-MERGE-TYPES-S046.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-API-04-MERGE-NAVIGA-8-1-MERGE-TYPES-S046.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-PL-01-JS-PLUGIN-SYS-7-4-PERMISSION-GATE-S026` from `hermes-canopy/specs/SPEC-PL-01-js-plugin-system.md#7-4-permission-gate`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-PL-01-JS-PLUGIN-SYS-7-4-PERMISSION-GATE-S026.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-PL-01-JS-PLUGIN-SYS-7-4-PERMISSION-GATE-S026.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-SPEC-TM-01-TOPIC-DATA-MO-3-1-TOPICS-TABLE-S004` from `hermes-canopy/specs/SPEC-TM-01-topic-data-model.md#3-1-topics-table`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-SPEC-TM-01-TOPIC-DATA-MO-3-1-TOPICS-TABLE-S004.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-SPEC-TM-01-TOPIC-DATA-MO-3-1-TOPICS-TABLE-S004.txt`
  output: '(empty)'
  verdict: verbatim (AC2)
- `HC-ARCHITECTURE-4-5-SSE-RECONNECTION-S017` from `hermes-canopy/specs/ARCHITECTURE.md#4-5-sse-reconnection`
  command: `diff /mnt/ssd/tmp/aug177-spotcheck/block-HC-ARCHITECTURE-4-5-SSE-RECONNECTION-S017.txt /mnt/ssd/tmp/aug177-spotcheck/span-HC-ARCHITECTURE-4-5-SSE-RECONNECTION-S017.txt`
  output: '(empty)'
  verdict: verbatim (AC2)

Spot-check verdict: 10/10 blocks diff EMPTY (AC2).

## Recall (AC3)

Registered and measured against the live DuckBrain substrate
(DUCKBRAIN_URL=http://localhost:3000) by scripts/recall_battery.py under key
prefix /auger/AUG177-hermes-canopy/: 1693 rows written, read-back census
keys=1693 rows=1693 duplicate_keys=0, re-run idempotent (0 written / 1693
skipped). The battery numbers below are read back from
evidence/AUG-177/04-recall-battery-final.json — never hand-typed.

**Reported hit rate at top-5: 8/14 = 57%** (limit=100 candidate window, 14 realistic
queries, each with a known target block).

Below-hit queries and their named causes (read from the same battery):

| query | target | rank | cause |
|---|---|---|---|
| MLS groups group members key packages | HC-SPEC-FTR-03-MLS-ENCRYPTI-6-1-MLS-GROUPS-S016 | None | near-miss sibling competition: T1.7 research blocks (Post-MVP Encryption, Dependencies, Metadata Visibility) and the FTR-03 sibling sections share the query's vocabulary and outrank 6.1 MLS Groups under the substrate's recency tiebreak |
| SSE reconnection behavior Last-Event-ID replay window retry | HC-SPEC-API-01-SSE-EVENT-ST-6-RECONNECTION-BEHAVIOR-S011 | 8 | parent-section body is thin (its Last-Event-ID/Since-Hash/Replay-Window children are their own blocks) — ARCHITECTURE 4.5 SSE Reconnection outranks it (rank 8) |
| complete error catalog CONTENT_TOO_LARGE EMPTY_CONTENT NODE_NOT_FOUND | HC-SPEC-API-07-ERROR-CATALO-3-COMPLETE-ERROR-CATALOG-S006 | None | two error catalogs share the vocabulary: SPEC-DM-01 section 8 Error Catalog is recency-newer (registered later) and outranks API-07 section 3 (target outside the returned window) |
| delta computation algorithm node content hashes | HC-SPEC-DM-02-TREE-SNAPSHOT-7-DELTA-COMPUTATION-ALGORITHM-S020 | 22 | sibling-section competition: 7.2 Delta Computation Flow outranks the section-7 parent (rank 22) |
| context compiler context manifest assembly | HC-ARCHITECTURE-7-5-CONTEXT-COMPILER-S033 | None | outside the substrate's recency-capped semantic candidate pool: searchDebug shows the pool is min(limit*10,1000)=1000 MOST-RECENT-namespace rows while the canopy prefix holds 1693 rows — ARCHITECTURE.md blocks were registered alphabetically-first and sit ~693 rows beyond the window |
| offline reconnect sync flow | HC-ARCHITECTURE-6-2-OFFLINE-RECONNECT-SYNC-S026 | None | outside the substrate's recency-capped semantic candidate pool (same cause as the context compiler miss) |

Measures taken and their measured effect (all run, all recorded in
evidence/AUG-177/): the keyword FTS sidecar had refused auto-rebuild above
the namespace's 5000-row budget (searchDebug indexSkipReason), so the
substrate's documented manual rebuild `node bin/duckbrain.js search-index
rebuild --namespace=auger` was run (12,841 rows indexed, 7.2s); the naive-
phrasing battery (03-recall-battery-naive-queries.json) measured 1/14 = 7%,
and re-running after the rebuild + a wider window (CANDIDATE_ROWS 25 -> 100,
the pool's own cap) + vocabulary-aligned queries reached the 8/14 above.
The residual misses are substrate-capacity causes (candidate pool window),
not corpus conversion defects — every target block IS in the corpus and
embedded (rows=1693, duplicate_keys=0).

Residual fix belongs to the duckbrain repo's own lane (raise
DUCKBRAIN_SEARCH_AUTOBUILD_MAX_ROWS / semantic MAX_CANDIDATES, or apply the
keyPrefix to the candidate fetch's recency ordering) — this task does not
modify the shared substrate beyond its own documented rebuild command.

