#!/bin/sh
# run12.sh <cbx|vox|help|dl> <script.py|-c code> [args]: run Python in one of the round 9-11 venvs (cwd /workspace/taylor/voice12).
# Same venvs and envs as run11.sh (installed into /root/tl by /workspace/taylor/voice12/inst/inst_*.sh after every pod start).
. /workspace/taylor/voice12/inst/env12.sh
E=$1; shift
case $E in
  cbx) PY=/root/tl/cbx-env/bin/python ;;
  vox) PY=/root/tl/vox-env/bin/python ;;
  help) PY=/root/tl/help-env/bin/python ;;
  dl) PY=/root/tl/dl-env/bin/python ;;
  *) echo "unknown env $E"; exit 2 ;;
esac
NV=$($PY -c "import nvidia.cublas as a, nvidia.cudnn as b; print(a.__path__[0] + '/lib:' + b.__path__[0] + '/lib')" 2>/dev/null)
export LD_LIBRARY_PATH="${NV}${NV:+:}${LD_LIBRARY_PATH}"
cd /workspace/taylor/voice12 && exec $PY "$@"
