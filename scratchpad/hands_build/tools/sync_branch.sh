#!/bin/sh
# Push the current W (hands work tree) plus plan notes and requests to the repo's work/hands-s1 branch,
# so remote builders start from the latest merged state. Safe to run any time; serialized by a lock.
set -e
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
HB=$S/hands_build; W=$HB/work/app; WT=$S/trb_work
exec 9>$HB/tools/.sync.lock; flock 9
cd $WT
git fetch -q origin work/hands-s1 && git merge -q --ff-only FETCH_HEAD 2>/dev/null || true
rsync -a --exclude 'data/' --exclude 'venice_key.txt' --exclude '__pycache__/' --exclude 'testdata/' \
  --exclude 'node_modules/' --exclude '*.pyc' --exclude 'persona/archive/' --no-links $W/ $WT/app/
cp $HB/PLAN_slice1.md $HB/RECONCILE.md $HB/MAP_slice1.md $HB/PLAN_CHANGES.md _work/hands/
cp $HB/notes/*.md _work/hands/notes/ 2>/dev/null || true
cp $HB/requests/*.md _work/hands/requests/ 2>/dev/null || true
git add -A
if git diff --cached --quiet; then echo "sync: nothing new"; exit 0; fi
git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "Sync work tree: ${1:-latest merges}

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YBmGHAwimyhCBX5yfZUGbW"
for i in 1 2 3 4; do git push -q origin HEAD:work/hands-s1 && break || sleep $((i*3)); done
echo "sync: pushed $(git rev-parse --short HEAD)"
