#!/bin/sh
# Count unique judge clips measured by the youth meter (local + pod runs). Prints the count.
J=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice11/judge
P=/home/user/kyoko-agent/taylor/voice_pod/podio.py
python3 -I $P exec 8qzmd1xtpmuebs 'cat /workspace/taylor/voice11/judge/meter/meter_pod*.jsonl' 25 > $J/meter/pod_all.jsonl 2>/dev/null
cat $J/meter/meter.jsonl $J/meter/pod_all.jsonl | grep -o 'clip_[A-Z0-9]*\.wav' | sort -u | wc -l
