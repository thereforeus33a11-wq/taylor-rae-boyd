#!/bin/sh
# Small download venv (requests, pyarrow, soundfile, soxr, numpy, pyloudnorm, scipy): range-request fetches of licensed
# corpora (VCTK 0.92 zip members, GLOBE_V2 parquet row groups). Run on downloaded data with python -I only.
set -e
. /workspace/taylor/voice10/inst/env10.sh
export UV_CACHE_DIR=/root/tl/uvc-dl
PY=/root/tl/dl-env/bin/python
date
[ -d /root/tl/dl-env ] || uv venv -q -p 3.12 /root/tl/dl-env
uv pip install -q --python $PY requests pyarrow soundfile soxr numpy scipy pyloudnorm
$PY -c "import importlib.metadata as m; print({k: m.version(k) for k in ['requests','pyarrow','soundfile','soxr','numpy','pyloudnorm']})"
uv cache clean -q || true
date; echo INSTALL-DONE
