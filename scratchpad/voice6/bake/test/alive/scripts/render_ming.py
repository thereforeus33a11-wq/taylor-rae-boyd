"""Ming-3.0-tts-0.5b arms. DRAFT, not yet run.  Usage: run.sh ming render_ming.py M1,M2
  M1  task TTS (zero-shot clone): prompt_wav = refs/<drive>.wav, prompt_text = its words, use_spk_emb, text =
      variants.ming (inline [Laughter] [Sigh] [Dissatisfaction-hnn] tags), language_id English
  M2  task EMOTION with controls {"emotion": 高兴 (happy) | 愤怒 (angry)} on the bright and flare lines (3, 4, 7, 8),
      prompt_wav = the same mood reference; every other line is M1's take (copied), so M2 differs only where it can.
No built-in voice (US_Emma etc.) is ever used. 3 takes per line; seed = arms[arm] + 10*line + take, set with
torch.manual_seed before each call (if MingTTS seeds internally, the takes may repeat: the log says so)."""
import os, sys, time, shutil, inspect, hashlib
sys.path.insert(0, '/root/tl/Ming-3.0-tts')
from common_alive import R, DRIVE, DRIVES, arm_seed, seed_all, take_path, log_meta, todo, line_text, ref_wav, ref_txt
from ming_tts import MingTTS

os.chdir('/root/tl/Ming-3.0-tts')          # the package may read repo-relative files
MP = open('/root/tl/ming_model_path').read().strip() if os.path.exists('/root/tl/ming_model_path') else 'inclusionAI/Ming-3.0-tts-0.5b'
t0 = time.time()
m = MingTTS(MP)
print('loaded', round(time.time() - t0), 's; synthesize', inspect.signature(m.synthesize), flush=True)
EMO_LINES = [i for i, d in enumerate(DRIVE) if DRIVES[d].get('ming_emotion')]
seen = {}
for arm in sys.argv[1].split(','):
    for i, k in todo(arm):
        d = DRIVE[i]; ref = ref_wav(d); out = take_path(arm, i, k)
        if arm == 'M2' and i not in EMO_LINES:
            src = take_path('M1', i, k)
            if os.path.exists(src):
                shutil.copy(src, out); log_meta(arm, f'l{i}_t{k}', {'copied_from': f'M1 l{i}_t{k}'}); continue
        seed = arm_seed(arm, i, k); seed_all(seed); t1 = time.time()
        if arm == 'M2' and i in EMO_LINES:
            emo = DRIVES[d]['ming_emotion']; text = line_text(i)
            kw = dict(task='EMOTION', text=text, controls={'emotion': emo}, prompt_wav_path=ref, use_spk_emb=True, output_path=out)
        else:
            emo = None; text = line_text(i, 'ming')
            kw = dict(task='TTS', language_id='English', text=text, prompt_wav_path=ref, prompt_text=ref_txt(d),
                      use_spk_emb=True, output_path=out)
        try:
            m.synthesize(**kw)
        except TypeError as e:          # EMOTION may not take language_id/prompt_text; retry with the README's exact fields
            print('TypeError, retrying with the README fields:', e, flush=True)
            kw.pop('language_id', None); kw.pop('prompt_text', None); m.synthesize(**kw)
        h = hashlib.sha1(open(out, 'rb').read()).hexdigest()
        if h in seen: print(f'WARNING {arm} l{i}_t{k} identical to {seen[h]}: seeding has no effect', flush=True)
        seen[h] = f'{arm} l{i}_t{k}'
        import soundfile as sf
        info = sf.info(out)
        log_meta(arm, f'l{i}_t{k}', {'model': 'inclusionAI/Ming-3.0-tts-0.5b', 'task': kw['task'], 'emotion': emo,
                                    'line': i, 'take': k, 'drive': d, 'text': text, 'prompt_wav': ref, 'seed': seed,
                                    'sr': info.samplerate, 'dur': round(info.duration, 2)})
        print(arm, f'l{i}_t{k}', round(info.duration, 2), 's in', round(time.time() - t1, 1), 's', flush=True)
    print(arm, 'ARM-DONE', round(time.time() - t0), 's', flush=True)
print('MING-DONE', flush=True)
