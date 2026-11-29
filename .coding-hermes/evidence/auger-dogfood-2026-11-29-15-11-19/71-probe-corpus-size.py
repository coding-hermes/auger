import sys
sys.path.insert(0, "/home/kara/auger")
import auger
from pathlib import Path
for proj in ("auger-docs", "code-factory", "coding-hermes-director"):
    root, docs, blocks = auger.load_spec_corpus(Path("/home/kara/auger/corpora") / proj)
    active = [b for b in blocks if b.get("status") == "active"]
    chars = sum(len(b.get("text", "")) for b in active)
    print(f"{proj}: docs={len(docs)} blocks={len(blocks)} active={len(active)} chars={chars}")
