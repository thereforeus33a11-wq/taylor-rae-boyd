#!/bin/sh
# meter_files.sh OUT.jsonl file...: youth meter (voice8, CPU) on each file; one JSON line per file.
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
OUT=$1; shift
$S/voice7/find_acting/venv/bin/python -I $S/voice8/meter/youth_meter.py "$@" > $OUT 2> $OUT.err
echo METER-DONE $OUT $(wc -l < $OUT)
