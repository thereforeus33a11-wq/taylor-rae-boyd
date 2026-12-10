"""Smoke: Ming-3.0-tts-0.5B zero-shot clone from the first 4.6 s of OUR clip (Ming needs a short prompt)."""
import os, sys, traceback, torch, soundfile as sf, torchaudio
sys.path.insert(0, '/workspace/taylor/voice10/tools'); sys.path.insert(0, '/root/tl/Ming-3.0-tts')
from smk10 import REF, LINE, OUT, timed, save
MP = open('/root/tl/ming_model_path').read().strip()
os.chdir('/root/tl/Ming-3.0-tts')
from ming_tts import MingTTS
try:
    import pynini  # noqa: F401
    TN = True
except ImportError:
    TN = False
res = {'engine': 'ming', 'text_normalization': TN, 'cases': {}}
m, tl = timed(lambda: MingTTS(MP, text_normalization=TN)); res['load_s'] = tl
w, sr0 = sf.read(REF)
w44 = torchaudio.functional.resample(torch.tensor(w, dtype=torch.float32), sr0, 44100).numpy()
CUT = f'{OUT}/ref44_cut.wav'; sf.write(CUT, w44[:int(4.6 * 44100)], 44100)
CUT_TEXT = "Heya. Yeah, that's yours right there. Napkins is already in the bag."
out = f'{OUT}/ming_tts.wav'
try:
    torch.manual_seed(7)
    _, dt = timed(lambda: m.synthesize(task='TTS', language_id='English', text=LINE, prompt_wav_path=CUT, prompt_text=CUT_TEXT,
                                       use_spk_emb=True, output_path=out))
    info = sf.info(out)
    res['cases']['tts'] = {'ok': True, 'gen_s': dt, 'audio_s': round(info.duration, 2), 'sr': info.samplerate, 'out': out}
except Exception as e:
    traceback.print_exc(); res['cases']['tts'] = {'ok': False, 'error': repr(e)[:400]}
save('ming', res); print('SMOKE-MING-DONE', flush=True)
