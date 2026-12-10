"""Stage B (a): lines 1-6 by Qwen3-TTS-12Hz-1.7B-Base ICL from our own L0 draw (the dataset path, as qwen_clone.py).
Usage (qwen-env via qpy.sh): e1_qclone.py <draw id> [...]. Reference = e1/l0/<id>.wav, ref_text = L0 (exact text).
Writes e1/stageb/takes/q_<id>_t<take>_l<i>.wav (2 takes per line, standard spelling). Seeds 7000 + n."""
import json, os, sys, time, torch, numpy as np, soundfile as sf, librosa
sys.path.insert(0, '/workspace/taylor/accent'); sys.path.insert(0, '/workspace/taylor/accent/e1')
from common import LINES
from common_e1 import E1, L0
from qwen_tts import Qwen3TTSModel
O = f'{E1}/stageb/takes'; os.makedirs(O, exist_ok=True)
t0 = time.time()
tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
for n, did in enumerate(sys.argv[1:]):
    ref, rsr = sf.read(f'{E1}/l0/{did}.wav', dtype='float32')
    if ref.ndim > 1: ref = ref.mean(1)
    ref24 = librosa.resample(ref, orig_sr=rsr, target_sr=24000) if rsr != 24000 else ref
    item = tts.create_voice_clone_prompt(ref_audio=(ref24, 24000), ref_text=L0)[0]
    batch = [LINES[i] for i in range(1, 7)] * 2
    torch.manual_seed(7000 + n)
    wavs, sr = tts.generate_voice_clone(text=batch, language=['English'] * 12, voice_clone_prompt=[item] * 12)
    for t in (0, 1):
        for i in range(1, 7):
            sf.write(f'{O}/q_{did}_t{t}_l{i}.wav', np.asarray(wavs[(i - 1) + 6 * t], dtype=np.float32), sr)
    print(did, 'qwen clone done', round(time.time() - t0), 's', flush=True)
print('QCLONE-DONE', flush=True)
