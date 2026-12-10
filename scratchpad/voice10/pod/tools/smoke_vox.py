"""Smoke: VoxCPM2 controllable clone + ultimate clone of OUR clip, one short line each."""
import sys, traceback, torch, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from smk10 import REF, REF_TEXT, LINE, OUT, timed, save
from voxcpm import VoxCPM
m, tl = timed(lambda: VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False))
SR = m.tts_model.sample_rate
res = {'engine': 'vox', 'load_s': tl, 'sr': SR, 'cases': {}}
for k, kw in {'controllable': dict(text='(relaxed, amused, teasing)' + LINE, reference_wav_path=REF),
              'ultimate': dict(text=LINE, prompt_wav_path=REF, prompt_text=REF_TEXT, reference_wav_path=REF)}.items():
    try:
        torch.manual_seed(7)
        w, dt = timed(lambda: m.generate(cfg_value=2.0, inference_timesteps=10, **kw))
        out = f'{OUT}/vox_{k}.wav'; sf.write(out, w, SR)
        res['cases'][k] = {'ok': True, 'gen_s': dt, 'audio_s': round(len(w) / SR, 2), 'out': out,
                           'peak_alloc_gb': round(torch.cuda.max_memory_allocated() / 1e9, 2)}
    except Exception as e:
        traceback.print_exc(); res['cases'][k] = {'ok': False, 'error': repr(e)[:400]}
save('vox', res); print('SMOKE-VOX-DONE', flush=True)
