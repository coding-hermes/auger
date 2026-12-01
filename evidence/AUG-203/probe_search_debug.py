"""searchDebug probe: leg timings and ranks behind two queries."""
import json
import auger

for q in ("piano chords music theory beginner", "task packet approval judge leg"):
    st, body, _ = auger.db(
        f"/api/memories?namespace=auger&prefix=/auger/P-CHD-SPEC-SYSTEM/"
        f"&q={auger.quote(q)}&limit=5&debug=search"
    )
    print("query:", q, "status:", st)
    items = body.get("items") or body.get("memories") or []
    dbg = body.get("searchDebug")
    print(json.dumps(dbg, ensure_ascii=False)[:1200] if dbg else "NO searchDebug")
    print()
