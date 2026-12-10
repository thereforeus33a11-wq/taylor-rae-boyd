#!/bin/sh
# run10.sh <cbx|vox|ming|z3|help|dl> <script.py|-c code> [args]: run Python in one of the venvs (cwd /workspace/taylor/voice10).
# Same venvs as round 9 (installed into /root/tl by /workspace/taylor/voice10/inst/inst_*.sh after every pod start).
. /workspace/taylor/voice10/inst/env10.sh
E=$1; shift
case $E in
  cbx) PY=/root/tl/cbx-env/bin/python ;;
  vox) PY=/root/tl/vox-env/bin/python ;;
  ming) PY=/root/tl/ming-env/bin/python ;;
  z3) PY=/root/tl/ZONOS3-Mini/.venv/bin/python ;;
  help) PY=/root/tl/help-env/bin/python ;;
  dl) PY=/root/tl/dl-env/bin/python ;;
  *) echo "unknown env $E"; exit 2 ;;
esac
NV=$($PY -c "import nvidia.cublas as a, nvidia.cudnn as b; print(a.__path__[0] + '/lib:' + b.__path__[0] + '/lib')" 2>/dev/null)
export LD_LIBRARY_PATH="${NV}${NV:+:}${LD_LIBRARY_PATH}"
cd /workspace/taylor/voice10 && exec $PY "$@"
