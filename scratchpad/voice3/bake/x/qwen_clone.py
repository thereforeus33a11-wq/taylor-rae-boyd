"""Lines 1-6 of each picked draw by Qwen3-TTS Base ICL clone (design-then-clone: one voice per audition).
Usage: qwen_clone.py <prefix> <mine dir> [<prefix> <mine dir> ...]
The reference is the picked L0 draw itself (PSOLA-shifted copy when msel.py shifted it), ref_text = the exact text it
was spoken from; lines 1-6 use the same text kind (std or say). 2 takes per line: take 0 unless its WER fails and
take 1 is better. Writes aud/<prefix>_<did>.wav + _l<i>.wav (24 kHz) and aud/meta_<mine dirs>.json (the first A run wrote aud/meta.json)."""
import json, os, sys, time, torch, numpy as np, soundfile as sf, librosa
sys.path.insert(0, '/workspace/taylor/accent')
from common import ACC, LINES, texts, write_audition
from wern import wer_of, wer_limit
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
O = f'{ACC}/aud'; os.makedirs(O, exist_ok=True)
jobs = []
for pre, d in zip(sys.argv[1::2], sys.argv[2::2]):
    for p in json.load(open(f'{d}/picks.json')):
        jobs.append((f'{pre}_{p["did"]}', p))
t0 = time.time()
tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
asr = WhisperModel("large-v3", device="cuda", compute_type="float16")
mp = f'{O}/meta_' + '_'.join(os.path.basename(d.rstrip('/')) for d in sys.argv[2::2]) + '.json'   # own file: other jobs write aud/meta.json
meta = json.load(open(mp)) if os.path.exists(mp) else {}


def heard(a, sr):
    a16 = librosa.resample(np.asarray(a, dtype=np.float32), orig_sr=sr, target_sr=16000)
    segs, _ = asr.transcribe(a16, language='en', beam_size=5)
    return ' '.join(s.text.strip() for s in segs)


for n, (aid, p) in enumerate(jobs):
    if aid in meta and os.path.exists(f'{O}/{aid}.wav'):
        print(aid, 'kept', flush=True); continue
    t1 = time.time()
    ref, rsr = sf.read(p['wav'], dtype='float32')
    if ref.ndim > 1: ref = ref.mean(1)
    ref24 = librosa.resample(ref, orig_sr=rsr, target_sr=24000) if rsr != 24000 else ref
    item = tts.create_voice_clone_prompt(ref_audio=(ref24, 24000), ref_text=p['text'])[0]
    tx = texts(p['text_kind'])
    batch = [tx[i] for i in range(1, 7)] * 2
    torch.manual_seed(7000 + n)
    wavs, sr = tts.generate_voice_clone(text=batch, language=['English'] * 12, voice_clone_prompt=[item] * 12)
    out, info = [ref24], []
    for i in range(1, 7):
        cands = []
        for t in (0, 1):
            w = wavs[(i - 1) + 6 * t]; h = heard(w, sr)
            cands.append((min(wer_of(LINES[i], h), wer_of(tx[i], h)), h, w))
        lim = wer_limit(LINES[i])
        k = 0 if cands[0][0] <= lim or cands[0][0] <= cands[1][0] else 1
        out.append(cands[k][2]); info.append({'line': i, 'take': k, 'wer': round(cands[k][0], 3), 'heard': cands[k][1]})
    write_audition(O, aid, out, sr)
    meta[aid] = {'ref': p, 'clone': 'qwen3-tts-base-1.7b ICL', 'lines_info': info, 'sr': sr}
    json.dump(meta, open(mp, 'w'), indent=1, ensure_ascii=False)
    print(aid, 'done', round(time.time() - t1), 's, WERs', [x['wer'] for x in info], flush=True)
print('CLONE-DONE', round(time.time() - t0), 's', flush=True)
