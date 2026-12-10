#!/bin/bash
# Rebuild the proxy, anchors, tables and overlays (about 2 minutes, CPU only). NOT CANON study tooling.
set -e
cd "$(dirname "$0")"
rm -f depth_*.npy  # (cache of the default run; reruns with PROXY_VIEWS keep their own cache under rerun_<hash>/work)
python3 register.py > /dev/null
python3 hull.py
python3 render.py
python3 turntable.py > /dev/null
python3 anchors.py > anchors_run.log
python3 final_anchors.py > final_run.log
python3 overlays.py > /dev/null
python3 nipple_test.py > nipple_run.log
python3 mesh_and_measures.py > mesh_run.log
echo done
