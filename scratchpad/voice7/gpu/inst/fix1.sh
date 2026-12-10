#!/bin/sh
# One-off repairs applied to the running pod (already folded into inst_help.sh / inst_ming.sh for re-runs).
. /workspace/taylor/voice7/inst/env7.sh
export UV_CACHE_DIR=/root/tl/uvc-fix
uv pip install -q --python /root/tl/help-env/bin/python 'av<16' && /root/tl/help-env/bin/python -c "import av; print('av', av.__version__)"
uv pip install -q --python /root/tl/ming-env/bin/python pynini==2.1.6 && /root/tl/ming-env/bin/python -c "import pynini; print('pynini ok')" || echo 'PYNINI FAILED'
uv cache clean -q || true
echo FIX1-DONE
