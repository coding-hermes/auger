# AUG-203: align/misalign threshold calibration

## What was run

The selection-time verb, live, read-only: `python3 auger.py spec align-selection --row CAL-AUG203-<label> --subject "<subject>"` over six KNOWN-ALIGNED CHD subjects (paraphrases of real P-CHD-SPEC-SYSTEM decisions) and four DELIBERATELY-MISALIGNED subjects (unrelated domains, authored for this calibration). The raw machine-readable verdicts are in `calibration.json` (`runs[]`); the generator is `run_calibration.sh` / these probe scripts in this directory.

Retrieval tier during the run: **semantic** (the substrate's /health, AUG-092). Any other tier is verdict `unknown` (fail-closed), because the hit-ranking provenance outside this calibration was never measured.

## Finding that decided WHERE the threshold applies

The substrate's fused `score` under `?q=` is **rank-derived Reciprocal Rank Fusion**, not a similarity (DuckBrain `src/search/fusion.ts`, RETR-002): 0.5 = ranked first by one retriever, 1.0 = by both, and on a keyword-less query the semantic-only run emits a smooth 61/(60+rank) cascade whose top is 1.0 for ANY query. Measured on the live shared substrate, the misaligned subjects score AT or ABOVE the aligned class on it (sourdough 0.887/0.879, piano 1.0/0.984/0.968 vs aligned tops 0.5, all recorded in `calibration.json`). Comparing that number to any threshold would misclassify every nonsense subject as aligned - the exact incomparable-numbers trap AUG-092 exists for.

So the threshold is applied to the one similarity auger owns in code: `auger._lexical_cosine` (AUG-063), the term-frequency cosine between the row's subject text and each retrieved decision's OWN content, read off the same real `recall -p P-CHD-SPEC-SYSTEM` hits. Same query in, same verdict out; the substrate ranks, the verdict measures.

## The calibrated threshold: 0.07

| class | top-score range (lexical similarity) |
|---|---|
| aligned (6 subjects) | 0.2157 - 0.5112 |
| misaligned (4 subjects) | 0.0 - 0.0588 |

0.07 sits between the classes with margin on both sides: 0.0112 above the misaligned maximum and 3.1x below the aligned minimum. The real stamped spec_query subject of the AUG-200 row (`task packet approval judge leg`) measures 0.0938 against its top decision and classifies `align` under this threshold (recorded in the AC2 probe below).

## Classification result

All 10 recorded runs classified as their label (PASS).
