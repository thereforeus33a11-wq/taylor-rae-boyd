"""Dia2-2B draws for E1. Usage: e1_dia2.py <cond,...|all> [seeds csv] ; smoke: e1_dia2.py smoke
No audio prefix anywhere (text only). 'ctx' has a generated second speaker ask one question first; that part is cut
off at the first L0 word's timestamp."""
import sys, os, json, time, re
sys.path.insert(0, '/workspace/taylor/accent/e1')
import torch, numpy as np, soundfile as sf
from dia2 import Dia2, GenerationConfig, SamplingConfig
from common_e1 import *
t0 = time.time()
dia = Dia2.from_repo('nari-labs/Dia2-2B', device='cuda', dtype='bfloat16')
print('loaded', round(time.time() - t0), 's', flush=True)
FIRST = re.sub(r'\W', '', L0.split()[0]).lower()          # "heya"


def draw(cond, seed, script, cfg, temp, out):
    torch.manual_seed(seed); np.random.seed(seed)
    t = time.time()
    conf = GenerationConfig(cfg_scale=cfg, audio=SamplingConfig(temperature=temp, top_k=50),
                            text=SamplingConfig(temperature=0.6, top_k=50), use_cuda_graph=False)
    r = dia.generate(script, config=conf, verbose=False)
    w = r.waveform.detach().float().cpu().numpy().reshape(-1); sr = r.sample_rate
    cut = None
    if script.startswith('[S2]'):
        ts = [(re.sub(r'\W', '', str(wd)).lower(), float(s)) for wd, s in r.timestamps]
        hit = [s for wd, s in ts if wd == FIRST or wd.endswith(FIRST)]
        cut = max(0.0, hit[0] - 0.12) if hit else None
        if cut is None:
            print(os.path.basename(out), 'no L0 start found; dropped', ts[:12], flush=True); return
        w = w[int(cut * sr):]
    sf.write(out + '.wav', w, sr)
    rec = {'model': 'Dia2-2B', 'cond': cond, 'seed': seed, 'script': script, 'cfg_scale': cfg, 'audio_temperature': temp,
           'audio_top_k': 50, 'text_temperature': 0.6, 'text_top_k': 50, 'cuda_graph': False, 'text': TEXT, 'sr': sr,
           'dur': round(len(w) / sr, 2), 'cut_s': cut, 'gen_s': round(time.time() - t, 1),
           'repo_commit': '8687268f4ed3ed20704638fd353b51491de3b476', 'reference_audio': None,
           'timestamps': [(str(a), float(b)) for a, b in r.timestamps]}
    json.dump(rec, open(out + '.json', 'w'), indent=1)
    print(os.path.basename(out), rec['dur'], 's audio in', rec['gen_s'], 's', flush=True)


if sys.argv[1] == 'smoke':
    os.makedirs(f'{E1}/smoke', exist_ok=True)
    draw('plain', 1, '[S1] Well, I do not mind riding five miles in this heat.', 2.0, 0.8, f'{E1}/smoke/dia2_smoke')
else:
    conds = list(DIA) if sys.argv[1] == 'all' else sys.argv[1].split(',')
    seeds = [int(s) for s in sys.argv[2].split(',')] if len(sys.argv) > 2 else SEEDS
    os.makedirs(f'{E1}/raw', exist_ok=True)
    for c in conds:
        for s in seeds:
            o = f'{E1}/raw/dia2_{c}_s{s}'
            if not os.path.exists(o + '.wav'): draw(c, s, *DIA[c], o)
print('DIA2-DONE', round(time.time() - t0), 's', flush=True)
