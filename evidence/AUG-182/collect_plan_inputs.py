#!/usr/bin/env python3
"""AUG-182 helper: join the census JSON with .gitreins verdict files into plan inputs."""
import json
from pathlib import Path

root = Path("/home/kara/worktrees/auger-AUG-182")
census = json.loads((root / "evidence/AUG-182/census-at-b16a496.json").read_text())
by_run = {}
for p in sorted((root / ".gitreins/history").glob("*/*/verdict.json")):
    data = json.loads(p.read_text())
    by_run[p.parent.name] = {"date": p.parent.parent.name, "path": p, "data": data}

dec = {d["row"]: d for d in census["decisions"]}
rows = []
for rid in census["bound_failed_verdict"]:
    d = dec[rid]
    run = d["run_id"]
    v = by_run.get(run)
    own = sorted(
        ((r, info["date"], info["data"].get("passed")) for r, info in by_run.items()
         if info["data"].get("task_id") == rid),
        key=lambda t: (t[1], t[0]),
    )
    rows.append({
        "row": rid,
        "cited_run_id": run,
        "cited_verdict_path": str(v["path"]) if v else None,
        "cited_date": v["date"] if v else None,
        "cited_passed": v["data"].get("passed") if v else None,
        "dec_state": d["state"],
        "dec_code": d["code"],
        "own_task_verdicts": [list(t) for t in own],
    })
out = root / "evidence/AUG-182/plan-inputs.json"
out.write_text(json.dumps({"count": len(rows), "rows": rows}, indent=2) + "\n")
print("wrote", out, "count", len(rows))
for r in rows:
    print(r["row"], r["cited_run_id"], r["cited_date"], "passed=", r["cited_passed"],
          "| own:", r["own_task_verdicts"])
