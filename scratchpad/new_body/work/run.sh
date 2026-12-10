#!/bin/bash
# usage: run.sh MODEL OUT EXTRA NOTE
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
python3 $S/venice_help/turnaround/tools/vimg.py edit --model "$1" --prompt-file $S/new_body/work/prompt.txt --image $S/new_body/user_front_clothed_51489.png --out "$2" --extra "$3" --note "$4" | grep '^{' >> $S/new_body/spend.jsonl
tail -1 $S/new_body/spend.jsonl | cut -c1-400
