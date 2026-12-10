"""Chatterbox arms. DRAFT, not yet run.  Usage: run.sh cbx render_cbx.py C1,C1h,C2
  C1   Chatterbox 0.5B, audio_prompt = refs/<drive>.wav, exaggeration/cfg_weight from drives[<drive>].cbx
  C1h  the same, hotter table drives[<drive>].cbx_hot
  C2   Chatterbox-Turbo, audio_prompt = refs/<drive>.wav (> 5 s), text = variants.turbo (inline [laugh] [chuckle]
       [sigh] [groan] tags); Turbo ignores exaggeration/cfg_weight
NEVER call generate() without audio_prompt_path: the package's built-in conditioning is a recording of a person.
temperature 0.8; 3 takes per line; seed = arms[arm] + 10*line + take."""
import os, sys, time
from common_alive import R, DRIVE, DRIVES, arm_seed, seed_all, save, take_path, log_meta, todo, line_text, ref_wav

t0 = time.time()
models = {}


def model(kind):
    if kind not in models:
        if kind == 'turbo':
            from chatterbox.tts_turbo import ChatterboxTurboTTS
            try:
                models[kind] = ChatterboxTurboTTS.from_pretrained(device='cuda')
            except Exception as e:      # from_pretrained may ask for a hub token: load the downloaded snapshot instead
                print('turbo from_pretrained failed, using from_local:', str(e)[:200], flush=True)
                from huggingface_hub import snapshot_download
                models[kind] = ChatterboxTurboTTS.from_local(snapshot_download('ResembleAI/chatterbox-turbo'), 'cuda')
        else:
            from chatterbox.tts import ChatterboxTTS
            models[kind] = ChatterboxTTS.from_pretrained(device='cuda')
        print('loaded', kind, round(time.time() - t0), 's', flush=True)
    return models[kind]


for arm in sys.argv[1].split(','):
    for i, k in todo(arm):
        d = DRIVE[i]; ref = ref_wav(d); seed = arm_seed(arm, i, k); seed_all(seed); t1 = time.time()
        assert os.path.exists(ref), ref
        if arm in ('C1', 'C1h'):
            p = DRIVES[d]['cbx' if arm == 'C1' else 'cbx_hot']
            m = model('base'); text = line_text(i)
            w = m.generate(text, audio_prompt_path=ref, exaggeration=p['exaggeration'], cfg_weight=p['cfg_weight'], temperature=0.8)
            rec = {'model': 'ResembleAI/chatterbox (chatterbox-tts 0.1.7)', **p, 'temperature': 0.8}
        elif arm == 'C2':
            m = model('turbo'); text = line_text(i, 'turbo')
            w = m.generate(text, audio_prompt_path=ref)
            rec = {'model': 'ResembleAI/chatterbox-turbo'}
        else:
            raise SystemExit(f'unknown arm {arm}')
        w = w.squeeze(0).detach().cpu().numpy() if hasattr(w, 'detach') else w
        dur = save(take_path(arm, i, k), w, m.sr)
        rec.update(line=i, take=k, drive=d, text=text, audio_prompt=ref, seed=seed, sr=m.sr, dur=dur, watermark='Perth (kept)')
        log_meta(arm, f'l{i}_t{k}', rec)
        print(arm, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), 's', flush=True)
    print(arm, 'ARM-DONE', round(time.time() - t0), 's', flush=True)
print('CBX-DONE', flush=True)
