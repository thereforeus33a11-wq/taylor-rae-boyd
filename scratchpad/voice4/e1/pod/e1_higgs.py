"""Higgs Audio v2 draws for E1, through native transformers (>= 5.3; the HF weights moved to the transformers format in
2026, so the github repo's own loader no longer reads them). Usage: e1_higgs.py <cond,...|all> [seeds csv] ; e1_higgs.py smoke
Each draw: raw/higgs_<cond>_s<seed>.wav + .json (recipe). No reference audio anywhere (smart voice / text profile).
The conversation mirrors the repo's examples/generation.py: system "Generate audio following instruction.", a scene
(the CLI default "Audio is recorded from a quiet room." or the porch scene), and for the profile conditions
"SPEAKER0: <description>" inside the scene, exactly as --ref_audio profile:<name> builds it."""
import sys, os, json, time
sys.path.insert(0, '/workspace/taylor/accent/e1')
import torch, numpy as np, soundfile as sf, transformers
from transformers import AutoProcessor, HiggsAudioV2ForConditionalGeneration
from common_e1 import *
M = 'bosonai/higgs-audio-v2-generation-3B-base'
t0 = time.time()
proc = AutoProcessor.from_pretrained(M, device_map='cuda')
model = HiggsAudioV2ForConditionalGeneration.from_pretrained(M, device_map='cuda', dtype=torch.bfloat16).eval()
print('loaded', round(time.time() - t0), 's transformers', transformers.__version__, flush=True)


def conv(scene, desc, text, ref=None):
    sc = [{'type': 'text', 'text': scene}] + ([{'type': 'text', 'text': f'SPEAKER0: {desc}'}] if desc else [])
    c = [{'role': 'system', 'content': [{'type': 'text', 'text': 'Generate audio following instruction.'}]},
         {'role': 'scene', 'content': sc}]
    if ref:   # (our own generated wav, its exact text): the README's zero-shot clone layout
        c += [{'role': 'user', 'content': [{'type': 'text', 'text': ref[1]}]},
              {'role': 'assistant', 'content': [{'type': 'audio', 'path': ref[0]}]}]
    return c + [{'role': 'user', 'content': [{'type': 'text', 'text': text}]}]


def synth(c, seed, temp, max_new=2048):
    inp = proc.apply_chat_template(c, add_generation_prompt=True, tokenize=True, return_dict=True, sampling_rate=24000,
                                   return_tensors='pt').to(model.device)
    torch.manual_seed(seed); np.random.seed(seed)
    with torch.inference_mode():
        out = model.generate(**inp, max_new_tokens=max_new, do_sample=True, temperature=temp, top_k=50, top_p=0.95,
                             ras_win_len=7, ras_win_max_num_repeat=2)
    w = proc.batch_decode(out)[0]
    return (w.cpu().float().numpy() if isinstance(w, torch.Tensor) else np.asarray(w, dtype=np.float32)).reshape(-1), 24000


def draw(cond, seed, text, out):
    scene, desc, temp = HIGGS[cond]
    t = time.time()
    w, sr = synth(conv(scene, desc, text), seed, temp)
    sf.write(out + '.wav', w, sr)
    rec = {'model': M, 'runtime': f'transformers {transformers.__version__} HiggsAudioV2ForConditionalGeneration',
           'cond': cond, 'seed': seed, 'system': 'Generate audio following instruction.', 'scene': scene,
           'speaker_desc': desc, 'temperature': temp, 'top_k': 50, 'top_p': 0.95, 'ras_win_len': 7,
           'ras_win_max_num_repeat': 2, 'max_new_tokens': 2048, 'seeding': 'torch.manual_seed(seed) before generate',
           'text': text, 'sr': sr, 'dur': round(len(w) / sr, 2), 'gen_s': round(time.time() - t, 1), 'reference_audio': None}
    json.dump(rec, open(out + '.json', 'w'), indent=1)
    print(os.path.basename(out), rec['dur'], 's audio in', rec['gen_s'], 's', flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'smoke':
        os.makedirs(f'{E1}/smoke', exist_ok=True)
        HIGGS['smoke'] = (QUIET, None, 0.8)
        draw('smoke', 1, 'Well, I do not mind riding five miles in this heat.', f'{E1}/smoke/higgs_smoke')
    else:
        conds = list(HIGGS) if sys.argv[1] == 'all' else sys.argv[1].split(',')
        seeds = [int(s) for s in sys.argv[2].split(',')] if len(sys.argv) > 2 else SEEDS
        os.makedirs(f'{E1}/raw', exist_ok=True)
        for c in conds:
            for s in seeds:
                o = f'{E1}/raw/higgs_{c}_s{s}'
                if not os.path.exists(o + '.wav'): draw(c, s, TEXT, o)
    print('HIGGS-DONE', round(time.time() - t0), 's', flush=True)
