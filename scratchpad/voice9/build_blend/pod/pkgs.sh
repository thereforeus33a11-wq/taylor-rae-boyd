for e in help cbx vox; do /root/tl/$e-env/bin/python -c "import importlib.util as u;print('$e',[m for m in ['pyarrow','fsspec','parselmouth','pyworld','faster_whisper','speechbrain','aiohttp','requests','soxr','pyloudnorm','librosa'] if u.find_spec(m)])"; done
curl -sI -m 10 https://huggingface.co/datasets/edinburghcstr/ami/resolve/main/ihm/train-00017-of-00042.parquet | head -3
