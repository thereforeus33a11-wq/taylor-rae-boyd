"""Smoke: Chatterbox 0.5B TTS clone of OUR clip, Chatterbox-Turbo with a tag, and ChatterboxVC (TTS output -> target voice).
Usage: run11.sh cbx tools/smoke_cbx.py [vc_target.wav]  (default target: our clip)."""
import sys, traceback, torch, torchaudio as ta
sys.path.insert(0, '/workspace/taylor/voice11/tools')
from smk11 import REF, LINE, OUT, timed, save
TGT = sys.argv[1] if len(sys.argv) > 1 else REF
res = {'engine': 'cbx', 'vc_target': TGT, 'cases': {}}
from chatterbox.tts import ChatterboxTTS
m, tl = timed(lambda: ChatterboxTTS.from_pretrained(device='cuda')); res['load_tts_s'] = tl
src = f'{OUT}/cbx_tts.wav'
try:
    torch.manual_seed(7)
    w, dt = timed(lambda: m.generate(LINE, audio_prompt_path=REF, exaggeration=0.6, cfg_weight=0.4, temperature=0.8))
    ta.save(src, w.cpu(), m.sr); res['cases']['tts'] = {'ok': True, 'gen_s': dt, 'audio_s': round(w.shape[-1] / m.sr, 2), 'out': src}
except Exception as e:
    traceback.print_exc(); res['cases']['tts'] = {'ok': False, 'error': repr(e)[:400]}
del m; torch.cuda.empty_cache()
try:
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    mt, tl = timed(lambda: ChatterboxTurboTTS.from_pretrained(device='cuda'))
    torch.manual_seed(7)
    line_t = LINE.replace('one bit.', 'one bit. [chuckle]')
    w, dt = timed(lambda: mt.generate(line_t, audio_prompt_path=REF))
    out = f'{OUT}/cbx_turbo.wav'; ta.save(out, w.cpu(), mt.sr)
    res['cases']['turbo'] = {'ok': True, 'load_s': tl, 'gen_s': dt, 'audio_s': round(w.shape[-1] / mt.sr, 2), 'out': out, 'text': line_t}
    del mt; torch.cuda.empty_cache()
except Exception as e:
    traceback.print_exc(); res['cases']['turbo'] = {'ok': False, 'error': repr(e)[:400]}
try:
    from chatterbox.vc import ChatterboxVC
    vc, tl = timed(lambda: ChatterboxVC.from_pretrained('cuda'))
    w, dt = timed(lambda: vc.generate(audio=src, target_voice_path=TGT))
    out = f'{OUT}/cbx_vc.wav'; ta.save(out, w.cpu(), vc.sr)
    res['cases']['vc'] = {'ok': True, 'load_s': tl, 'gen_s': dt, 'audio_s': round(w.shape[-1] / vc.sr, 2), 'out': out, 'source': src, 'target': TGT}
except Exception as e:
    traceback.print_exc(); res['cases']['vc'] = {'ok': False, 'error': repr(e)[:400]}
res['peak_alloc_gb'] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
save('cbx', res); print('SMOKE-CBX-DONE', flush=True)
