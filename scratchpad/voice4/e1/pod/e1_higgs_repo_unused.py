"""Higgs Audio v2 draws for E1. Usage: e1_higgs.py <cond,...|all> [seeds csv] ; smoke: e1_higgs.py smoke
Each draw: raw/higgs_<cond>_s<seed>.wav + .json (recipe). No reference audio anywhere (smart voice / text profile)."""
import sys, os, json, time
sys.path.insert(0, '/root/tl/higgs-audio/examples'); sys.path.insert(0, '/workspace/taylor/accent/e1')
import torch, soundfile as sf
from generation import HiggsAudioModelClient, _build_system_message_with_audio_prompt
from boson_multimodal.audio_processing.higgs_audio_tokenizer import load_higgs_audio_tokenizer
from boson_multimodal.data_types import Message
from common_e1 import *
M, T = 'bosonai/higgs-audio-v2-generation-3B-base', 'bosonai/higgs-audio-v2-tokenizer'
t0 = time.time()
tok = load_higgs_audio_tokenizer(T, device='cuda:0')
cl = HiggsAudioModelClient(model_path=M, audio_tokenizer=tok, device='cuda:0', device_id=0, max_new_tokens=2048,
                           use_static_kv_cache=int(os.environ.get('STATIC_KV', '1')))
print('loaded', round(time.time() - t0), 's', flush=True)


def messages(scene, desc):
    if desc:   # generation.py's --ref_audio profile:<name> path (description in the system message as SPEAKER0)
        return [_build_system_message_with_audio_prompt(
            'Generate audio following instruction.\n\n' f'<|scene_desc_start|>\n{scene}\n\nSPEAKER0: {desc}\n<|scene_desc_end|>')]
    return [Message(role='system', content=f'Generate audio following instruction.\n\n<|scene_desc_start|>\n{scene}\n<|scene_desc_end|>')]


def draw(cond, seed, text, out):
    scene, desc, temp = HIGGS[cond]
    t = time.time()
    wv, sr, _ = cl.generate(messages=messages(scene, desc), audio_ids=[], chunked_text=[text],
                            generation_chunk_buffer_size=None, temperature=temp, top_k=50, top_p=0.95,
                            ras_win_len=7, ras_win_max_num_repeat=2, seed=seed)
    sf.write(out + '.wav', wv, sr)
    rec = {'model': 'higgs-audio-v2-generation-3B-base', 'tokenizer': T, 'cond': cond, 'seed': seed, 'scene': scene,
           'speaker_desc': desc, 'temperature': temp, 'top_k': 50, 'top_p': 0.95, 'ras_win_len': 7,
           'ras_win_max_num_repeat': 2, 'max_new_tokens': 2048, 'text': text, 'sr': sr, 'dur': round(len(wv) / sr, 2),
           'gen_s': round(time.time() - t, 1), 'repo_commit': '05a145bb490501b534563bf51bf2f7aa2326b271',
           'reference_audio': None}
    json.dump(rec, open(out + '.json', 'w'), indent=1)
    print(os.path.basename(out), rec['dur'], 's audio in', rec['gen_s'], 's', flush=True)


if sys.argv[1] == 'smoke':
    os.makedirs(f'{E1}/smoke', exist_ok=True)
    draw('smart', 1, 'Well, I do not mind riding five miles in this heat.', f'{E1}/smoke/higgs_smoke')
else:
    conds = list(HIGGS) if sys.argv[1] == 'all' else sys.argv[1].split(',')
    seeds = [int(s) for s in sys.argv[2].split(',')] if len(sys.argv) > 2 else SEEDS
    os.makedirs(f'{E1}/raw', exist_ok=True)
    for c in conds:
        for s in seeds:
            o = f'{E1}/raw/higgs_{c}_s{s}'
            if not os.path.exists(o + '.wav'): draw(c, s, TEXT, o)
print('HIGGS-DONE', round(time.time() - t0), 's', flush=True)
