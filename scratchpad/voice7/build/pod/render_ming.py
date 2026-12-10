"""Ming-3.0-tts-0.5B (MIT) renders. Usage: run7.sh ming render_ming.py v1,v2 [LINES= TAKES=]
Prompt = a 4-8 s cut of the variant reference for the drive (+ its words); use_spk_emb=True.
take 0: TTS, text with Ming tags (lines10 variants.ming), greedy (temperature 0)
take 1: EMOTION task (高兴 happy for 'bright', 愤怒 angry for 'flare') on the plain line; other drives: TTS, temperature 0.6
take 2: TTS with tags, temperature 0.6."""
import os, sys, time, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import *
sys.path.insert(0, '/root/tl/Ming-3.0-tts'); os.chdir('/root/tl/Ming-3.0-tts')
from ming_tts import MingTTS
t0 = time.time()
m = MingTTS(open('/root/tl/ming_model_path').read().strip(), text_normalization=True)
print('loaded', round(time.time() - t0), 's', flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
EMO = {'bright': '高兴', 'flare': '愤怒'}
for v in sys.argv[1].split(','):
    d = f'{TK}/{v}/ming'; os.makedirs(d, exist_ok=True)
    for i in LN:
        drive = DRIVE[i]; _, _, cut, ctext = vref(v, drive)
        for k in range(NT):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = seed_of(v, 'ming', i, k); seed_all(seed); t1 = time.time(); tmp = f'{d}/_tmp.wav'
            if k == 1 and drive in EMO:
                kw = dict(task='EMOTION', text=LINES[i], controls={'emotion': EMO[drive]}, prompt_wav_path=cut, use_spk_emb=True, temperature=0.0)
            else:
                kw = dict(task='TTS', language_id='English', text=L10['variants']['ming'][i] if k != 1 else LINES[i], prompt_wav_path=cut,
                          prompt_text=ctext, use_spk_emb=True, temperature=0.0 if k == 0 else 0.6)
            try:
                m.synthesize(output_path=tmp, **kw)
                w, sr = sf.read(tmp)
            except Exception as e:
                print(v, 'ming', f'l{i}_t{k}', 'FAILED', repr(e)[:300], flush=True); continue
            dur, peak = save_take(out, w, sr)
            log_meta(d, f'l{i}_t{k}', {'teacher': 'Ming-3.0-tts-0.5B (inclusionAI/Ming-3.0-tts-0.5B), MIT', 'line': i, 'take': k,
                     'drive': drive, **{a: b for a, b in kw.items()}, 'seed': seed, 'sr': sr, 'dur': dur, 'peak_raw': peak})
            print(v, 'ming', f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(v, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('MING-DONE', flush=True)
