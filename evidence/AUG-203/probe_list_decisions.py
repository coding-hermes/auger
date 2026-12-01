"""List P-CHD-SPEC-SYSTEM decision contents so the aligned calibration subjects come from
the corpus itself (paraphrased, not copied)."""
import auger

st, body, _ = auger.db(
    "/api/memories?namespace=auger&prefix=/auger/P-CHD-SPEC-SYSTEM/&q=&limit=40"
)
for it in body.get("items", []):
    key = it.get("key", "")
    c = (it.get("content") or "")[:260].replace("\n", " ")
    print(f"{key}\n    {c}")
