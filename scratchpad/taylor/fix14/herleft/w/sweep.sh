#!/bin/bash
# usage: sweep.sh clothed bare outdir
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft
mkdir -p "$3"
for r in $(seq 0 11); do y0=$((20+200*r)); y1=$((y0+200)); [ $y1 -gt 2496 ] && y1=2496
  python3 tools/pairz.py "$3/t_${r}_0.png" 636 $y0 875 $y1 3 "$1" "$2"
  python3 tools/pairz.py "$3/t_${r}_1.png" 875 $y0 1114 $y1 3 "$1" "$2"
done
echo done
