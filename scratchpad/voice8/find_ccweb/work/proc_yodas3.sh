until grep -q PROCDONE2 /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_ccweb/work/proc_yodas2.log; do sleep 5; done
for id in CnF5sQib3MA jhP20CQURac nWOQNTd6zXI QRidAPlXEb0 ZMPL5bIegB4 iMpmtDZsw8u 2hVAB0Kv9fE; do
  until grep -q "\"audio_id\": \"$id\"" /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_ccweb/dl/yodas/fetch_log.jsonl 2>/dev/null; do sleep 5; done
  [ -s /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_ccweb/dl/yodas/$id.flac ] || { echo "yt_$id missing"; continue; }
  /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/venv/bin/python -I /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_ccweb/tools/process_cand.py /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_ccweb/dl/yodas/$id.flac /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_ccweb/work/cuts2 yt_$id --sr 24000 > /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_ccweb/work/proc_yt_$id.log 2>&1; echo "yt_$id rc=$?"
done
echo PROCDONE3
