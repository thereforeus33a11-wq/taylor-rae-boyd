"""RESERVE arm H1 (only if two or more primary installs fail): Higgs Audio v2 via transformers 5.20.2 (E1 recipe).
DRAFT, not yet run.  Usage: run.sh higgs render_higgs.py H1
Per line: system "Generate audio following instruction.", scene = drives[<drive>].higgs_scene, then the README's
zero-shot clone layout with OUR mood reference (refs/<drive>.wav + its exact words), then the line.
temperature 0.8, top_k 50, top_p 0.95, RAS 7/2; 3 takes; seed = arms.H1 + 10*line + take.
Licence: Boson Higgs Audio 2 Community Licence (conditional; see PLAN.md)."""
import sys, time
import numpy as np, torch
from transformers import AutoProcessor, HiggsAudioV2ForConditionalGeneration
from common_alive import DRIVE, DRIVES, arm_seed, seed_all, save, take_path, log_meta, todo, line_text, ref_wav, ref_txt

M = 'bosonai/higgs-audio-v2-generation-3B-base'
t0 = time.time()
proc = AutoProcessor.from_pretrained(M, device_map='cuda')
model = HiggsAudioV2ForConditionalGeneration.from_pretrained(M, device_map='cuda', dtype=torch.bfloat16).eval()
print('loaded', round(time.time() - t0), 's', flush=True)


def conv(scene, text, ref):
    return [{'role': 'system', 'content': [{'type': 'text', 'text': 'Generate audio following instruction.'}]},
            {'role': 'scene', 'content': [{'type': 'text', 'text': scene}]},
            {'role': 'user', 'content': [{'type': 'text', 'text': ref[1]}]},
            {'role': 'assistant', 'content': [{'type': 'audio', 'path': ref[0]}]},
            {'role': 'user', 'content': [{'type': 'text', 'text': text}]}]


arm = 'H1'
for i, k in todo(arm):
    d = DRIVE[i]; seed = arm_seed(arm, i, k); t1 = time.time()
    scene = DRIVES[d]['higgs_scene']; ref = (ref_wav(d), ref_txt(d))
    inp = proc.apply_chat_template(conv(scene, line_text(i), ref), add_generation_prompt=True, tokenize=True,
                                   return_dict=True, sampling_rate=24000, return_tensors='pt').to(model.device)
    seed_all(seed)
    with torch.inference_mode():
        out = model.generate(**inp, max_new_tokens=2048, do_sample=True, temperature=0.8, top_k=50, top_p=0.95,
                             ras_win_len=7, ras_win_max_num_repeat=2)
    w = proc.batch_decode(out)[0]
    w = (w.cpu().float().numpy() if isinstance(w, torch.Tensor) else np.asarray(w, dtype=np.float32)).reshape(-1)
    dur = save(take_path(arm, i, k), w, 24000)
    log_meta(arm, f'l{i}_t{k}', {'model': M, 'scene': scene, 'reference': ref[0], 'line': i, 'take': k, 'drive': d,
                                'text': line_text(i), 'seed': seed, 'temperature': 0.8, 'sr': 24000, 'dur': dur})
    print(arm, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), 's', flush=True)
print('H1 ARM-DONE', round(time.time() - t0), 's', flush=True)
