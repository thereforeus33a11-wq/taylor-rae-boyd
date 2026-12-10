#!/bin/sh
# run.sh <vox|cbx|ming|z3|higgs|chk> <script.py> [args]: run a bake-off script in its own venv.
# Sets HF_HOME (env.sh), unbuffered output, and the pip CUDA libs faster-whisper needs on LD_LIBRARY_PATH.
. /workspace/taylor/env.sh
E=$1; shift
case $E in
  vox) PY=/root/tl/vox-env/bin/python ;;
  cbx) PY=/root/tl/cbx-env/bin/python ;;
  ming) PY=/root/tl/ming-env/bin/python ;;
  z3) PY=/root/tl/ZONOS3-Mini/.venv/bin/python ;;
  higgs) PY=/root/tl/higgs-env/bin/python ;;
  chk) PY=/root/tl/chk-env/bin/python ;;
  *) echo "unknown env $E"; exit 2 ;;
esac
NV=$($PY -c "import nvidia.cublas as a, nvidia.cudnn as b; print(a.__path__[0] + '/lib:' + b.__path__[0] + '/lib')" 2>/dev/null)
export LD_LIBRARY_PATH="${NV}${NV:+:}${LD_LIBRARY_PATH}" PYTHONUNBUFFERED=1 ALIVE=/workspace/taylor/alive
cd /workspace/taylor/alive/scripts && exec $PY "$@"
