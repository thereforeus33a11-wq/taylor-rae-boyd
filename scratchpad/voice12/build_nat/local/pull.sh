#!/bin/sh
# pull.sh : tar build_nat res/*.json + prep jsons + pack jsons on the pod, download, extract to local/pulled
P=$(cat /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/POD.txt)
L=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/build_nat/local
cd /home/user/kyoko-agent/taylor/voice_pod
python3 -I podio.py exec $P 'cd /workspace/taylor/voice12/build_nat && tar czf /workspace/taylor/voice12/build_nat/pull.tgz res $(ls p24/*/*/prep_*.json pack/*/pick.json 2>/dev/null) && ls -la pull.tgz' && \
python3 -I podio.py down $P /workspace/taylor/voice12/build_nat/pull.tgz $L/pull.tgz && mkdir -p $L/pulled && tar xzf $L/pull.tgz -C $L/pulled && ls $L/pulled/res
