"""Rank-quality probe: exact-content phrases vs nonsense on the live substrate."""
import auger

probes = (
    "we chose Director sets assignment completion conditions managers carry them to supervisors",
    "peer trust onboarding and scope vocabulary",
    "music theory piano chords beginner",
)
for q in probes:
    st, body, _ = auger.db(
        f"/api/memories?namespace=auger&prefix=/auger/P-CHD-SPEC-SYSTEM/"
        f"&q={auger.quote(q)}&limit=5"
    )
    print("query:", q[:60])
    for it in body.get("items", [])[:5]:
        tail = it.get("key", "").rsplit("/", 1)[-1]
        print(f"   score={round(it.get('score', 0), 4)!r:9} .../{tail}")
