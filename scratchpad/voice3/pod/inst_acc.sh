#!/bin/sh
set -e
export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
[ -d /root/tl/acc-env ] || uv venv -q -p 3.12 /root/tl/acc-env
uv pip install -q --python /root/tl/acc-env/bin/python praat-parselmouth numpy soundfile jiwer scipy
/root/tl/acc-env/bin/python -c "import parselmouth, jiwer; print('acc ok')"
echo INSTALL-DONE
