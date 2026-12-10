"""Smoke test: Ming-3.0-tts-0.5B (zero-shot clone of OUR clip, EMOTION task, inline tags). No built-in voice."""
import os, sys, time, traceback, inspect, torch
sys.path.insert(0, '/root/tl/Ming-3.0-tts')
from smk import Res, REF, REF_TEXT, LINE, OUT, timed, reset_peak, peak_gb, gpu_used_mb
r = Res('ming')
MP = open('/root/tl/ming_model_path').read().strip()
os.chdir('/root/tl/Ming-3.0-tts')
from ming_tts import MingTTS
reset_peak()
try:
    import pynini  # noqa: F401  (text normalisation; optional)
    TN = True
except ImportError:
    TN = False
r.note(f'text_normalization={TN} (pynini {"present" if TN else "missing"})')
m, tl = timed(lambda: MingTTS(MP, text_normalization=TN))
r.note(f'synthesize signature: {inspect.signature(m.synthesize)}')
r.note('attrs with spk/speaker/emb: ' + ', '.join(n for n in dir(m) if any(k in n.lower() for k in ('spk', 'speaker', 'emb', 'campplus'))))
# Ming clones badly from a long prompt: our 10.75 s clip + its full text gives 0.3 s of output (debug run: dbg_ming.py),
# a 4.6 s cut with its words works. So the TTS prompt is the first 4.6 s of our clip.
import soundfile as sf, numpy as np, torchaudio
w, sr0 = sf.read(REF)
w44 = torchaudio.functional.resample(torch.tensor(w, dtype=torch.float32), sr0, 44100).numpy()
CUT = f'{OUT}/ref44_cut.wav'; sf.write(CUT, w44[:int(4.6 * 44100)], 44100)
CUT_TEXT = "Heya. Yeah, that's yours right there. Napkins is already in the bag."
r.note('TTS prompt = first 4.6 s of our clip (44.1 kHz) + its words; a 10.75 s prompt returned 0.3 s of audio')
cases = {
    'tts_clone': (dict(task='TTS', language_id='English', text=LINE, prompt_wav_path=CUT, prompt_text=CUT_TEXT, use_spk_emb=True),
                  "MingTTS(model_path, text_normalization=TN).synthesize(task='TTS', language_id='English', text=line, prompt_wav_path=CUT_4_6s, prompt_text=CUT_TEXT, use_spk_emb=True, output_path=out)  # prompt <= ~5-8 s"),
    'tts_tags': (dict(task='TTS', language_id='English', text="[Laughter] Ha! Ya did not! In front of his mama? Oh, that's the best thing I heard all week.",
                      prompt_wav_path=CUT, prompt_text=CUT_TEXT, use_spk_emb=True),
                 "same as tts_clone with inline [Laughter] / [Sigh] / [Dissatisfaction-hnn] tags in text"),
    'emotion_angry': (dict(task='EMOTION', text="Oh, you have got to be kidding me. Again? I told that man twice!", controls={'emotion': '愤怒'}, prompt_wav_path=CUT, use_spk_emb=True),
                      "EMOTION with 愤怒 (angry)"),
    'emotion_happy': (dict(task='EMOTION', text=LINE, controls={'emotion': '高兴'}, prompt_wav_path=CUT, use_spk_emb=True),
                      "m.synthesize(task='EMOTION', text=line, controls={'emotion': '高兴'}, prompt_wav_path=REF, use_spk_emb=True, output_path=out)  # 高兴 happy, 愤怒 angry, 中性 neutral"),
}
for k, (kw, call) in cases.items():
    out = f'{OUT}/ming_{k}.wav'
    try:
        torch.manual_seed(7)
        _, dt = timed(lambda: m.synthesize(output_path=out, **kw))
        info = sf.info(out)
        r.add(k, ok=True, load_s=tl, gen_s=dt, audio_s=round(info.duration, 2), rtf=round(dt / info.duration, 3), sr=info.samplerate,
              peak_alloc_gb=peak_gb(), nvsmi_mb=gpu_used_mb(), out=out, call=call)
    except Exception as e:
        traceback.print_exc(); r.add(k, ok=False, error=repr(e)[:500])
print('SMOKE-MING-DONE', flush=True)
