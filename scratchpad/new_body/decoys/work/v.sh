#!/bin/bash
# usage: v.sh gen|upscale args... ; runs vimg.py and copies its ledger row into new_body/spend.jsonl
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
out=$(python3 $S/venice_help/turnaround/tools/vimg.py "$@"); rc=$?
echo "$out"
echo "$out" | grep '^{"t"' >> $S/new_body/spend.jsonl
exit $rc
