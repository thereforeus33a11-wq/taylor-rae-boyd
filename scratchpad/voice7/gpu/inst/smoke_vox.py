"""Smoke test: VoxCPM2 (controllable clone of OUR clip with a style note, ultimate clone, text-only design)."""
import traceback, inspect, torch
from smk import Res, REF, REF_TEXT, LINE, OUT, save_wav, timed, reset_peak, peak_gb, gpu_used_mb
r = Res('vox')
from voxcpm import VoxCPM
reset_peak()
m, tl = timed(lambda: VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False))
SR = m.tts_model.sample_rate
r.note(f'generate signature: {inspect.signature(m.generate)}')
r.note('tts_model methods with ref/prompt/spk: ' + ', '.join(n for n in dir(m.tts_model) if any(k in n.lower() for k in ('ref', 'prompt', 'spk', 'speaker', 'cache', 'encode'))))
cases = {
    'controllable': (dict(text='(delighted and laughing as she talks, big pitch swings, quick and loud)' + LINE, reference_wav_path=REF),
                     "m.generate(text='(<style note>)' + line, reference_wav_path=REF, cfg_value=2.0, inference_timesteps=10)"),
    'ultimate': (dict(text=LINE, prompt_wav_path=REF, prompt_text=REF_TEXT, reference_wav_path=REF),
                 "m.generate(text=line, prompt_wav_path=REF, prompt_text=REF_TEXT, reference_wav_path=REF, cfg_value=2.0, inference_timesteps=10)"),
    'design': (dict(text='(A 21-year-old woman from rural East Texas, lively, warm and teasing, mid pitch, full chest voice)' + LINE),
               "m.generate(text='(<voice description>)' + line, cfg_value=2.0, inference_timesteps=10)  # no reference"),
}
for k, (kw, call) in cases.items():
    try:
        torch.manual_seed(7)
        w, dt = timed(lambda: m.generate(cfg_value=2.0, inference_timesteps=10, **kw))
        dur = save_wav(f'{OUT}/vox_{k}.wav', w, SR)
        r.add(k, ok=True, load_s=tl, gen_s=dt, audio_s=dur, rtf=round(dt / dur, 3), sr=SR, peak_alloc_gb=peak_gb(),
              nvsmi_mb=gpu_used_mb(), out=f'{OUT}/vox_{k}.wav', call=call)
    except Exception as e:
        traceback.print_exc(); r.add(k, ok=False, error=repr(e)[:500])
print('SMOKE-VOX-DONE', flush=True)
