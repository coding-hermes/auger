#!/usr/bin/env bash
# AUG-203 calibration: the recorded run over ten subjects that sets SELECTION_ALIGN_THRESHOLDS.
# Read-only against the LIVE shared substrate; writes nothing to any namespace.
set -u
cd /home/kara/worktrees/auger-AUG-203 || exit 1
while IFS='|' read -r label subject; do
  [ -z "$label" ] && continue
  .venv/bin/python auger.py spec align-selection \
    --row "CAL-AUG203-$label" --subject "$subject" --limit 5 2>/dev/null
done <<'SUBJECTS'
AL-1|director sets assignment completion conditions managers carry them to supervisors
AL-2|research based workflow suite across current agent applications and full question audit
AL-3|director requests work from different managers in sequence and combines reports into one summary
AL-4|session initiation and subthread management are separated provisioning is not a delivery mode
AL-5|peer trust onboarding and scope vocabulary blocked on first federation deployment
AL-6|soak gate measurement record contract config digest fixture revision lane cadence
MIS-1|sourdough bread recipe gluten-free
MIS-2|weather forecast hurricanes in Florida
MIS-3|gardening tips tomato fertilizer
MIS-4|piano chords music theory beginner
SUBJECTS
