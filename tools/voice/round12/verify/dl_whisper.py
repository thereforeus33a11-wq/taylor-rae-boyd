"""Download faster-whisper large-v3 (CTranslate2) into HF_HOME (an empty RAM dir). Prints the snapshot path."""
from huggingface_hub import snapshot_download
p = snapshot_download('Systran/faster-whisper-large-v3')
print('DL_OK', p, flush=True)
