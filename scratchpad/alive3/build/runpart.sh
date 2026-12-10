#!/bin/sh
# Runs tests/run.sh from a given section on (the dummy key written and removed in a trap): sh runpart.sh life|alive|body|e2e|e2eA
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live
K="$L/venice_key.txt"
trap 'rm -f "$K"' EXIT INT TERM
if [ -e "$K" ]; then echo "key file already there; refusing"; exit 2; fi
printf 'dummy' > "$K"
B=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/build
# the same script, cut to start at the section asked for
awk -v from="$1" 'BEGIN{p=1; started=0} /^echo "== unit: mind/{if(from!="mind"){p=0}} /^echo "== unit: life/{if(from=="life")p=1} /^echo "== unit: alive \(the owner/{if(from=="alive")p=1} /^echo "== unit: body/{if(from=="body")p=1} /^echo "== e2e \(Chromium/{if(from=="e2e")p=1} /^echo "== e2e, part A/{if(from=="e2eA")p=1} {if(p)print}' "$L/tests/run.sh" | sed "s|^cd \"\$(dirname \"\$0\")/..\"|cd \"$L\"|" > "$B/run_from.sh"
cd "$L" && TAYLOR_LIVE2=$B/live2 TZ=America/Chicago sh "$B/run_from.sh"
rc=$?
rm -f "$K"
[ -e "$K" ] && echo "WARNING key still present" || echo "key file removed"
exit $rc
