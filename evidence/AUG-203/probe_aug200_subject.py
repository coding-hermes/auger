"""AC2 probe: the AUG-200 row's stamped subject through the documented command."""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PY = REPO / ".venv" / "bin" / "python"
AUGER = REPO / "auger.py"

SUBJECT = "task packet approval judge leg"

proc = subprocess.run(
    [
        str(PY),
        str(AUGER),
        "spec",
        "align-selection",
        "--row",
        "AUG-200",
        "--subject",
        SUBJECT,
        "--limit",
        "5",
    ],
    capture_output=True,
    text=True,
    cwd=str(REPO),
    timeout=180,
)
print("command: python3 auger.py spec align-selection --row AUG-200")
print(f"         --subject {SUBJECT!r} --limit 5")
print(f"exit: {proc.returncode}")
print("stdout:", proc.stdout.strip())
print("stderr:", proc.stderr.strip()[:200])
json.loads(proc.stdout)  # must be exactly one JSON line
sys.exit(0)
