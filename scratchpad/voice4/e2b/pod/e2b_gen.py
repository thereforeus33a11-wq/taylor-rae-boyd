"""E2b (DECISION.md section 5): move E2a's rewritten vowels onto b22's timbre with a Qwen3-TTS Base hybrid prompt.
Run with qpy.sh (qwen-env). Writes /workspace/taylor/accent/e2b/takes/<variant>_s<seed>_l<i>.wav (24 kHz) and takes.json.

Variants (all speak the 7 audition lines of lines.json, standard spelling, several seeds, one batch of 7 per seed):
  H_full  ref_code + ref_text from E2a's rewritten Kokoro clip rwA.wav (3 lines, 22 s), spk embedding from b22's L0
  H_l0    the same with rwA_l0.wav (the reference line only)
  H_l1    the same with rwA_l1.wav (the densest diagnostic line)
  C_b22   plain Base ICL from b22's L0 (code + embedding + text from b22): the control, and the same-speaker calibration
Hybrid item = VoiceClonePromptItem(ref_code=<Kokoro clip's codes>, ref_spk_embedding=<b22 L0's embedding>,
x_vector_only_mode=False, icl_mode=True, ref_text=<Kokoro clip's exact text>), as dataset.py / moodvoice.py build it.
Every take: Whisper large-v3 text + WER (wern.py), WavLM-SV (microsoft/wavlm-base-plus-sv) cosine to b22's L0 and to
the Kokoro clip. Calibration sims: b22's own Base clones (aud/A_qa_docs_std_k11_l1..6) and the other auditions' L0s."""
import json, os, sys, glob, time
import numpy as np, soundfile as sf, librosa, torch
import torch.nn.functional as F
sys.path.insert(0, '/workspace/taylor/accent')
from common import ACC, LINES
from wern import wer_of, wer_limit

E = f'{ACC}/e2b'; TK = f'{E}/takes'; os.makedirs(TK, exist_ok=True)
SEEDS = [int(s) for s in os.environ.get('SEEDS', '8100,8101,8102,8103').split(',')]
VARIANTS = os.environ.get('VARIANTS', 'H_full,H_l0,H_l1,C_b22').split(',')
B22 = f'{ACC}/mine/qwen/qa_docs_std_k11.wav'          # b22's L0 draw (same bytes as aud/A_qa_docs_std_k11_l0.wav)
REF = json.load(open(f'{E}/ref/rwA_ref.json'))
KOK = {'H_full': (f'{E}/ref/rwA.wav', REF['joined_text']),
       'H_l0': (f'{E}/ref/rwA_l0.wav', REF['lines'][0]['text']),
       'H_l1': (f'{E}/ref/rwA_l1.wav', REF['lines'][1]['text'])}


def load24(p):
    a, sr = sf.read(p, dtype='float32')
    a = a.mean(1) if a.ndim > 1 else a
    return librosa.resample(a, orig_sr=sr, target_sr=24000) if sr != 24000 else a


def to16(a, sr=24000):
    return librosa.resample(np.asarray(a, dtype=np.float32), orig_sr=sr, target_sr=16000)


def trim(a, sr, db=-40, pad=0.12):
    """moodvoice.trim: cut leading/trailing silence below db (relative to peak), keep pad seconds."""
    a = np.asarray(a, dtype=np.float32)
    if not len(a): return a
    fr = int(0.02 * sr); n = len(a) // fr
    if n < 2: return a
    e = 20 * np.log10(np.sqrt(np.mean(a[:n * fr].reshape(n, fr) ** 2, 1)) + 1e-9)
    on = np.where(e > e.max() + db)[0]
    if not len(on): return a
    s = max(0, on[0] * fr - int(pad * sr)); t = min(len(a), (on[-1] + 1) * fr + int(pad * sr))
    return a[s:t]


t0 = time.time()
from qwen_tts import Qwen3TTSModel
from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem
from faster_whisper import WhisperModel
from transformers import AutoFeatureExtractor, WavLMForXVector
tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
asr = WhisperModel("large-v3", device="cuda", compute_type="float16")
fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
sv = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').to('cuda').eval()
print('models loaded', round(time.time() - t0), 's', flush=True)


@torch.no_grad()
def embed(wavs16):
    out = []
    for w in wavs16:                                  # one at a time: no padding effects on the embedding
        inp = fe([np.asarray(w, dtype=np.float32)[:16000 * 20]], sampling_rate=16000, return_tensors='pt')
        e = sv(input_values=inp['input_values'].to('cuda')).embeddings
        out.append(F.normalize(e.float(), dim=-1).cpu()[0])
    return torch.stack(out)


def hear(a16):
    segs, _ = asr.transcribe(np.asarray(a16, dtype=np.float32), language='en', beam_size=5)
    return ' '.join(s.text.strip() for s in segs).strip()


b22 = load24(B22)
e_b22 = embed([to16(b22)])[0]
kok_full = load24(KOK['H_full'][0])
e_kok = embed([to16(kok_full)])[0]
canon_item = tts.create_voice_clone_prompt(ref_audio=(b22, 24000), ref_text=LINES[0])[0]

items = {}
for v in VARIANTS:
    if v == 'C_b22':
        items[v] = canon_item
    else:
        p, txt = KOK[v]
        it = tts.create_voice_clone_prompt(ref_audio=(load24(p), 24000), ref_text=txt)[0]
        items[v] = VoiceClonePromptItem(ref_code=it.ref_code, ref_spk_embedding=canon_item.ref_spk_embedding,
                                        x_vector_only_mode=False, icl_mode=True, ref_text=txt)
        print(v, 'ref', os.path.basename(p), f'{len(load24(p)) / 24000:.2f}s', 'codes', tuple(it.ref_code.shape), flush=True)

# calibration: same speaker (b22's own Base clones) and different designed voices (the other auditions' L0s)
calib = {'b22_own_clones': {}, 'other_auditions_l0': {}, 'kokoro_rwA_lines': {}}
for i in range(1, 7):
    p = f'{ACC}/aud/A_qa_docs_std_k11_l{i}.wav'
    calib['b22_own_clones'][os.path.basename(p)] = round(float(embed([to16(load24(p))])[0] @ e_b22), 4)
for p in sorted(glob.glob(f'{ACC}/aud/*_l0.wav')):
    if 'A_qa_docs_std_k11' in p: continue
    calib['other_auditions_l0'][os.path.basename(p)] = round(float(embed([to16(load24(p))])[0] @ e_b22), 4)
for p in [KOK['H_full'][0], KOK['H_l0'][0], KOK['H_l1'][0], f'{E}/ref/rwA_l2.wav']:
    calib['kokoro_rwA_lines'][os.path.basename(p)] = round(float(embed([to16(load24(p))])[0] @ e_b22), 4)
print('calib', json.dumps({k: (min(v.values()), max(v.values())) for k, v in calib.items()}), flush=True)

jp = f'{E}/takes.json'
res = json.load(open(jp)) if os.path.exists(jp) else {}
res['_calib'] = calib
maxw = max(len(l.split()) for l in LINES)
for v in VARIANTS:
    for sd in SEEDS:
        key0 = f'{v}_s{sd}_l0'
        if key0 in res and os.path.exists(f'{TK}/{key0}.wav'):
            print(v, sd, 'kept', flush=True); continue
        t1 = time.time()
        torch.manual_seed(sd)
        wavs, sr = tts.generate_voice_clone(text=list(LINES), language=['English'] * len(LINES),
                                            voice_clone_prompt=[items[v]] * len(LINES),
                                            max_new_tokens=int(13 * (0.95 * maxw + 4)))
        for i, w in enumerate(wavs):
            a = trim(librosa.resample(np.asarray(w, dtype=np.float32), orig_sr=sr, target_sr=24000) if sr != 24000 else w, 24000)
            k = f'{v}_s{sd}_l{i}'
            sf.write(f'{TK}/{k}.wav', a, 24000)
            a16 = to16(a); h = hear(a16); e = embed([a16])[0]
            res[k] = {'variant': v, 'seed': sd, 'line': i, 'dur': round(len(a) / 24000, 2), 'heard': h,
                      'wer': round(wer_of(LINES[i], h), 3), 'wer_ok': wer_of(LINES[i], h) <= wer_limit(LINES[i]),
                      'sim_b22': round(float(e @ e_b22), 4), 'sim_kokoro': round(float(e @ e_kok), 4)}
        json.dump(res, open(jp, 'w'), indent=1, ensure_ascii=False)
        r = [res[f'{v}_s{sd}_l{i}'] for i in range(len(LINES))]
        print(v, sd, round(time.time() - t1), 's | wer', [x['wer'] for x in r], '| sim_b22',
              [x['sim_b22'] for x in r], '| sim_kok', [x['sim_kokoro'] for x in r], flush=True)
print('E2B-GEN-DONE', round(time.time() - t0), 's', flush=True)
