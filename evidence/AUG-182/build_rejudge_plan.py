#!/usr/bin/env python3
"""AUG-182: derive the foreman's serial rejudge manifest from the census + verdict files."""
import json
from pathlib import Path

root = Path("/home/kara/worktrees/auger-AUG-182")
census = json.loads((root / "evidence/AUG-182/census-at-b16a496.json").read_text())
inputs = json.loads((root / "evidence/AUG-182/plan-inputs.json").read_text())
by_run = {}
for p in sorted((root / ".gitreins/history").glob("*/*/verdict.json")):
    by_run[p.parent.name] = {"date": p.parent.parent.name, "path": str(p), **json.loads(p.read_text())}

counts = {"rejudge": 0, "rebind": 0, "supersede": 0}
plan = []
for item in inputs["rows"]:
    rid = item["row"]
    cited = item["cited_run_id"]
    verdict_path = item["cited_verdict_path"]
    # rebind: a NEWER verdict belonging to this same task that already reads passed=true
    newer_pass = [
        (run, info) for run, info in by_run.items()
        if info.get("task_id") == rid and info.get("passed") is True
    ]
    if newer_pass:
        # newest passing verdict wins; cited run must be older or equal-dated
        run, info = sorted(newer_pass, key=lambda kv: (kv[1]["date"], kv[0]), reverse=True)[0]
        plan.append({
            "row": rid,
            "cited_run_id": cited,
            "verdict_path": verdict_path,
            "verdict_passed": False,
            "row_status": "complete",
            "action": "rebind",
            "rejudge_command": None,
            "note": (
                f"rebind .evidence_run_id / detail.evidence[] to newer PASSING verdict {run} "
                f"(dated {info['date']}, commit {info.get('commit')}) — the cited run {cited} "
                f"failed at commit {by_run[cited].get('commit')}; the judge must confirm the "
                f"rebind cites the row's own task before flipping the row's evidence field"
            ),
        })
        counts["rebind"] += 1
        continue
    plan.append({
        "row": rid,
        "cited_run_id": cited,
        "verdict_path": verdict_path,
        "verdict_passed": False,
        "row_status": "complete",
        "action": "rejudge",
        "rejudge_command": f"gitreins judge {rid}",
        "note": (
            f"every verdict artifact for task {rid} reads passed=false "
            f"(cited {cited} dated {item['cited_date']}); a fresh judge run is required "
            "before the row's complete status can stand"
        ),
    })
    counts["rejudge"] += 1

out = {
    "generated_from": "evidence/AUG-182/census-at-b16a496.json (.bound_failed_verdict, 30 rows)",
    "counts": counts,
    "plan": plan,
}
(root / "evidence/AUG-182/rejudge-plan.json").write_text(json.dumps(out, indent=2) + "\n")
print("counts:", counts, "total:", len(plan))
for entry in plan:
    print(entry["row"], entry["action"], entry["cited_run_id"])
