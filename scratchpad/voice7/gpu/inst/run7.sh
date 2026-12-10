#!/bin/sh
# run7.sh <cbx|vox|ming|z3|help|higgs> <script.py|-c code> [args]: run Python in one of the voice7 venvs.
# Puts the pip CUDA libs (cuBLAS, cuDNN) on LD_LIBRARY_PATH for faster-whisper / ctranslate2.
. /workspace/taylor/voice7/inst/env7.sh
E=$1; shift
case $E in
  cbx) PY=/root/tl/cbx-env/bin/python ;;
  vox) PY=/root/tl/vox-env/bin/python ;;
  ming) PY=/root/tl/ming-env/bin/python ;;
  z3) PY=/root/tl/ZONOS3-Mini/.venv/bin/python ;;
  help) PY=/root/tl/help-env/bin/python ;;
  higgs) PY=/root/tl/higgs-env/bin/python ;;
  *) echo "unknown env $E"; exit 2 ;;
esac
NV=$($PY -c "import nvidia.cublas as a, nvidia.cudnn as b; print(a.__path__[0] + '/lib:' + b.__path__[0] + '/lib')" 2>/dev/null)
export LD_LIBRARY_PATH="${NV}${NV:+:}${LD_LIBRARY_PATH}"
cd /workspace/taylor/voice7/smoke && exec $PY "$@"
