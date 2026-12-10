"""Smoke test: Chatterbox 0.5B, Chatterbox-Turbo, ChatterboxVC. Always with OUR reference clip (never the built-in voice)."""
import traceback, torch
from smk import Res, REF, LINE, OUT, save_wav, timed, reset_peak, peak_gb, gpu_used_mb
r = Res('cbx')
torch.manual_seed(7)
try:
    from chatterbox.tts import ChatterboxTTS
    reset_peak()
    m, tl = timed(lambda: ChatterboxTTS.from_pretrained(device='cuda'))
    m.prepare_conditionals(REF, exaggeration=0.5)
    c = m.conds
    emb = {'t3.speaker_emb (VoiceEncoder)': tuple(c.t3.speaker_emb.shape),
           'gen': {k: tuple(v.shape) for k, v in c.gen.items() if hasattr(v, 'shape')}}
    for tag, ex, cfg in [('neutral', 0.5, 0.5), ('hot', 1.0, 0.3)]:
        w, dt = timed(lambda: m.generate(LINE, audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg, temperature=0.8))
        dur = save_wav(f'{OUT}/cbx_{tag}.wav', w, m.sr)
        r.add(f'base_{tag}', ok=True, load_s=tl, gen_s=dt, audio_s=dur, rtf=round(dt / dur, 3), sr=m.sr,
              exaggeration=ex, cfg_weight=cfg, peak_alloc_gb=peak_gb(), nvsmi_mb=gpu_used_mb(), out=f'{OUT}/cbx_{tag}.wav',
              call="ChatterboxTTS.from_pretrained(device='cuda').generate(text, audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg, temperature=0.8)",
              speaker_embedding=emb)
    del m
except Exception as e:
    traceback.print_exc(); r.add('base', ok=False, error=repr(e)[:500])
try:
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    reset_peak()
    try:
        mt, tl = timed(lambda: ChatterboxTurboTTS.from_pretrained(device='cuda')); how = 'from_pretrained'
    except Exception as e:
        r.note(f'turbo from_pretrained failed: {repr(e)[:200]}; using from_local(snapshot)')
        from huggingface_hub import snapshot_download
        mt, tl = timed(lambda: ChatterboxTurboTTS.from_local(snapshot_download('ResembleAI/chatterbox-turbo'), 'cuda')); how = 'from_local'
    text = "[laugh] Ha! Ya did not! In front of his mama? Oh, that's the best thing I heard all week."
    w, dt = timed(lambda: mt.generate(text, audio_prompt_path=REF))
    dur = save_wav(f'{OUT}/cbx_turbo.wav', w, mt.sr)
    r.add('turbo', ok=True, load=how, load_s=tl, gen_s=dt, audio_s=dur, rtf=round(dt / dur, 3), sr=mt.sr, text=text,
          peak_alloc_gb=peak_gb(), nvsmi_mb=gpu_used_mb(), out=f'{OUT}/cbx_turbo.wav',
          call="ChatterboxTurboTTS.from_pretrained(device='cuda').generate(text_with_tags, audio_prompt_path=REF)  # ref > 5 s")
    del mt
except Exception as e:
    traceback.print_exc(); r.add('turbo', ok=False, error=repr(e)[:500])
try:
    from chatterbox.vc import ChatterboxVC
    reset_peak()
    vc, tl = timed(lambda: ChatterboxVC.from_pretrained('cuda'))
    import os
    src = f'{OUT}/cbx_hot.wav' if os.path.exists(f'{OUT}/cbx_hot.wav') else REF
    # convert a line into the timbre of the reference clip (here: our clip into itself-ish, as an install check)
    w, dt = timed(lambda: vc.generate(audio=src, target_voice_path=REF))
    dur = save_wav(f'{OUT}/cbx_vc.wav', w, vc.sr)
    r.add('vc', ok=True, load_s=tl, gen_s=dt, audio_s=dur, rtf=round(dt / dur, 3), sr=vc.sr, source=src,
          peak_alloc_gb=peak_gb(), nvsmi_mb=gpu_used_mb(), out=f'{OUT}/cbx_vc.wav',
          call="ChatterboxVC.from_pretrained('cuda').generate(audio=source_wav, target_voice_path=target_wav)")
except Exception as e:
    traceback.print_exc(); r.add('vc', ok=False, error=repr(e)[:500])
try:
    import perth, librosa
    wm = perth.PerthImplicitWatermarker()
    for f in ['cbx_hot', 'cbx_turbo', 'cbx_vc']:
        try:
            a, sr = librosa.load(f'{OUT}/{f}.wav', sr=None)
            r.add(f'watermark_{f}', ok=True, value=float(wm.get_watermark(a, sample_rate=sr)))
        except Exception as e:
            r.add(f'watermark_{f}', ok=False, error=repr(e)[:200])
except Exception as e:
    r.note(f'perth check failed: {e!r}')
print('SMOKE-CBX-DONE', flush=True)
