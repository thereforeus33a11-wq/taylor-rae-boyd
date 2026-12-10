#!/bin/bash
# Rebuild the proxy, anchors, tables and overlays (about 2 minutes, CPU only).
# Env: TAYLOR_REFS (his reference views, turnaround/), TAYLOR_PROXY_WORK (outputs), optional PROXY_VIEWS (see common.py).
set -e
: "${TAYLOR_PROXY_WORK:?set TAYLOR_PROXY_WORK to the proxy output folder}"
W="$TAYLOR_PROXY_WORK/work"; mkdir -p "$W"
rm -f "$W"/depth_*.npy  # (cache of the default run; reruns with PROXY_VIEWS keep their own cache under rerun_<hash>/work)
cd "$(dirname "$0")"
python3 register.py > /dev/null
python3 hull.py
python3 render.py
python3 turntable.py > /dev/null
python3 anchors.py > "$W/anchors_run.log"
python3 final_anchors.py > "$W/final_run.log"
python3 overlays.py > /dev/null
python3 nipple_test.py > "$W/nipple_run.log"
python3 mesh_and_measures.py > "$W/mesh_run.log"
echo done
