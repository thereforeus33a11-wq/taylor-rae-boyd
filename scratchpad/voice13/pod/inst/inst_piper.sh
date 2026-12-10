#!/bin/sh
# Phone-voice tools for the 7B dry run and the phonemizer of the timing files (tools/voice/piper/setup.sh steps, trainer
# part only, no voice-design part). The repo is COPIED to /root/tl/piper1-gpl (same commit 46c3c71) so nothing is
# written to /workspace/taylor/piper1-gpl. Log: logs/inst_piper.log, ends with INSTALL-DONE.
set -eux
. /workspace/taylor/voice13/inst/env13.sh
export UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy
L=/root/tl; rm -rf $L/piper1-gpl; cp -a /workspace/taylor/piper1-gpl $L/piper1-gpl; cd $L/piper1-gpl; git log --oneline -1
[ -x $L/piper-env/bin/python ] || uv venv -q -p 3.11 $L/piper-env; PP=$L/piper-env/bin/python
uv pip install -q --python $PP torch==2.7.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu128
uv pip install -q --python $PP 'scikit-build<1' 'cmake>=3.18,<4' cython
printf 'scikit-build<1\ncmake>=3.18,<4\n' > $L/build-constraints.txt
uv pip install -q --python $PP --build-constraints $L/build-constraints.txt -e '.[train]' torch==2.7.1 onnx onnxruntime soundfile 'scikit-build<1' 'cmake>=3.18,<4'
( . $L/piper-env/bin/activate && ./build_monotonic_align.sh && python setup.py build_ext --inplace )
$PP -c "from piper import espeakbridge; print('espeakbridge ok')"
echo "1cf854279c5cd05edab8f749e9f17247adab05c73348edd74f75ab85f2b72c28  /workspace/taylor/piper-base/base.ckpt" | sha256sum -c
echo INSTALL-DONE
