"""Probe the raw DuckBrain memory-search response shape for the AUG-203 calibration."""
import json
import auger

for q in ("piano chords music theory beginner", "task packet approval judge leg"):
    st, body, _ = auger.db(
        f"/api/memories?namespace=auger&prefix=/auger/P-CHD-SPEC-SYSTEM/"
        f"&q={auger.quote(q)}&limit=5"
    )
    print("query:", q, "status:", st)
    for it in body.get("items", [])[:5]:
        print("  ", json.dumps(it, ensure_ascii=False)[:300])
