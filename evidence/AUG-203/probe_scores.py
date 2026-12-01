"""Score-shape probe: what does items[].score actually look like across queries?"""
import auger

for q in (
    "piano chords music theory beginner",
    "task packet approval judge leg",
    "sourdough bread recipe gluten-free",
    "supervisor manager director workflow dispatch",
):
    st, body, _ = auger.db(
        f"/api/memories?namespace=auger&prefix=/auger/P-CHD-SPEC-SYSTEM/"
        f"&q={auger.quote(q)}&limit=8"
    )
    print("query:", q, "status:", st)
    for it in body.get("items", [])[:8]:
        key = it.get("key", "")
        tail = key.rsplit("/", 1)[-1]
        print(f"   score={it.get('score')!r:24} key=.../{tail}")
