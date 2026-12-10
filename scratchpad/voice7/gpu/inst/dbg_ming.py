"""Debug: why Ming TTS (clone with prompt_text) returns 0.3 s. Tries variations and prints durations."""
import os, sys, time
sys.path.insert(0, '/root/tl/Ming-3.0-tts'); sys.path.insert(0, '/workspace/taylor/voice7/inst')
from smk import REF, REF_TEXT, LINE, OUT
import soundfile as sf, numpy as np
os.chdir('/root/tl/Ming-3.0-tts')
from ming_tts import MingTTS
m = MingTTS(open('/root/tl/ming_model_path').read().strip())
# a 6 s cut of our clip at 44.1k as an alternative prompt
w, sr = sf.read(REF); import torch, torchaudio
w44 = torchaudio.functional.resample(torch.tensor(w, dtype=torch.float32), sr, 44100).numpy()
sf.write(f'{OUT}/ref44.wav', w44, 44100)
CUT_TEXT = "Heya. Yeah, that's yours right there. Napkins is already in the bag."
sf.write(f'{OUT}/ref44_cut.wav', w44[:int(4.6 * 44100)], 44100)
V = {
  'en_full': dict(language_id='English', prompt_wav_path=REF, prompt_text=REF_TEXT),
  'nolang': dict(prompt_wav_path=REF, prompt_text=REF_TEXT),
  'en_44k': dict(language_id='English', prompt_wav_path=f'{OUT}/ref44.wav', prompt_text=REF_TEXT),
  'en_cut': dict(language_id='English', prompt_wav_path=f'{OUT}/ref44_cut.wav', prompt_text=CUT_TEXT),
  'en_noprompt_text': dict(language_id='English', prompt_wav_path=REF),
  'en_full_temp': dict(language_id='English', prompt_wav_path=REF, prompt_text=REF_TEXT, temperature=0.7),
}
for k, kw in V.items():
    out = f'{OUT}/dbg_ming_{k}.wav'
    t = time.time()
    try:
        m.synthesize(task='TTS', text=LINE, use_spk_emb=True, output_path=out, **kw)
        print(k, round(sf.info(out).duration, 2), 's audio in', round(time.time() - t, 1), 's', flush=True)
    except Exception as e:
        print(k, 'ERR', repr(e)[:300], flush=True)
print('DBG-DONE')
