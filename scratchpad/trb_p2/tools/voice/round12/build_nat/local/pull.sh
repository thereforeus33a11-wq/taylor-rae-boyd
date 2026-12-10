#!/bin/sh
# pull.sh : tar build_nat res/*.json + prep jsons + pack jsons on the pod, download, extract to local/pulled
# Env: TAYLOR_POD_FILE (current pod id), TAYLOR_WORK (local folder with voice12/build_nat/local)
P=$(cat "${TAYLOR_POD_FILE:?set TAYLOR_POD_FILE}")
L="${TAYLOR_WORK:?set TAYLOR_WORK}/voice12/build_nat/local"
cd "$(dirname "$0")/../../../pod"
python3 -I podio.py exec $P 'cd /workspace/taylor/voice12/build_nat && tar czf /workspace/taylor/voice12/build_nat/pull.tgz res $(ls p24/*/*/prep_*.json pack/*/pick.json 2>/dev/null) && ls -la pull.tgz' && \
python3 -I podio.py down $P /workspace/taylor/voice12/build_nat/pull.tgz $L/pull.tgz && mkdir -p $L/pulled && tar xzf $L/pull.tgz -C $L/pulled && ls $L/pulled/res
