"""Threshold probe: lexical cosine (auger._lexical_cosine) over the recall hits' own content.

The substrate's fused score is rank-derived (RRF, inverted across the hybrid and
semantic-only paths) — this probe measures whether the retrieval surface + auger's own
local cosine (AUG-063, code not model) separates the calibration classes.
"""
import auger

ALIGNED = (
    "task packet approval judge leg",
    "spec corpus ingestion task packets board rows",
    "supervisor manager director workflow dispatch",
    "question ask answer memory substrate decisions",
    "gitreins judge verdict evidence trace markers",
    "board row dispatch enrichment brief spec context",
)
MISALIGNED = (
    "sourdough bread recipe gluten-free",
    "weather forecast hurricanes in Florida",
    "gardening tips tomato fertilizer",
    "piano chords music theory beginner",
)


def tops(subject: str) -> list:
    st, body, _ = auger.db(
        f"/api/memories?namespace=auger&prefix=/auger/P-CHD-SPEC-SYSTEM/"
        f"&q={auger.quote(subject)}&limit=5"
    )
    return body.get("items", []) or []


for label, subjects in (("ALIGNED", ALIGNED), ("MISALIGNED", MISALIGNED)):
    for s in subjects:
        items = tops(s)
        coss = [auger._lexical_cosine(s, it.get("content", "")) for it in items]
        fused = [round(it.get("score", 0), 3) for it in items]
        best = max(coss) if coss else 0.0
        mean = (sum(coss) / len(coss)) if coss else 0.0
        top3 = (sum(sorted(coss, reverse=True)[:3]) / 3) if coss else 0.0
        print(
            f"{label:10} best={best:.4f} mean={mean:.4f} top3={top3:.4f}"
            f" fused={[f for f in fused[:3]]} :: {s}"
        )
