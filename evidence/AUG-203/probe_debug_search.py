"""Diagnostic probe: legs behind the hybrid ?q= search (DF-1013-03 diagnostics)."""
import json
import auger

for q in ("piano chords music theory beginner", "task packet approval judge leg"):
    st, body, _ = auger.db(
        f"/api/memories?namespace=auger&prefix=/auger/P-CHD-SPEC-SYSTEM/"
        f"&q={auger.quote(q)}&limit=5&debug=search"
    )
    print("query:", q, "status:", st)
    diag = {k: v for k, v in body.items() if k != "items"}
    print(json.dumps(diag, ensure_ascii=False)[:900])
    print()
