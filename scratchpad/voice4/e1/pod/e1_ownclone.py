"""Stage B (b): lines 1-6 by the draw's own model, cloning from our own L0 draw (e1/l0/<id>.wav + its exact text L0).
Usage: higgs-env: e1_ownclone.py higgs <draw id> [...] ; dia2-env: e1_ownclone.py dia2 <draw id> [...]
Writes e1/stageb/takes/o_<id>_t<take>_l<i>.wav (2 takes per line, standard spelling). Seeds 7100 + 10 n + take."""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/accent/e1')
import torch, numpy as np, soundfile as sf
from common_e1 import *
LINES = LJ['lines']
O = f'{E1}/stageb/takes'; os.makedirs(O, exist_ok=True)
which, ids = sys.argv[1], sys.argv[2:]
t0 = time.time()
if which == 'higgs':
    sys.argv = ['x', 'none']
    import e1_higgs as H     # loads the model; its __main__ block does not run on import
    for n, did in enumerate(ids):
        rec = json.load(open(f'{E1}/raw/{did}.json'))
        for t in (0, 1):
            for i in range(1, 7):
                c = H.conv(rec['scene'], None, LINES[i], ref=(f'{E1}/l0/{did}.wav', L0))
                w, sr = H.synth(c, 7100 + 10 * n + t, 0.7)
                sf.write(f'{O}/o_{did}_t{t}_l{i}.wav', w, sr)
        print(did, 'higgs own clone done', round(time.time() - t0), 's', flush=True)
else:
    from dia2 import Dia2, GenerationConfig, SamplingConfig
    dia = Dia2.from_repo('nari-labs/Dia2-2B', device='cuda', dtype='bfloat16')
    for n, did in enumerate(ids):
        rec = json.load(open(f'{E1}/raw/{did}.json'))
        for t in (0, 1):
            for i in range(1, 7):
                torch.manual_seed(7100 + 10 * n + t)
                conf = GenerationConfig(cfg_scale=rec['cfg_scale'], audio=SamplingConfig(temperature=rec['audio_temperature'], top_k=50),
                                        text=SamplingConfig(temperature=0.6, top_k=50), use_cuda_graph=False)
                r = dia.generate(f'[S1] {LINES[i]}', config=conf, prefix_speaker_1=f'{E1}/l0/{did}.wav', include_prefix=False)
                sf.write(f'{O}/o_{did}_t{t}_l{i}.wav', r.waveform.detach().float().cpu().numpy().reshape(-1), r.sample_rate)
        print(did, 'dia2 own clone done', round(time.time() - t0), 's', flush=True)
print('OWNCLONE-DONE', flush=True)
