"""B. VoxCPM2 (voxcpm 2.0.3). Usage: vox.py mine | vox.py aud
mine: voice design, '(description)' + L0, 2 descriptions x {std, say} x N draws -> mine/vox/<did>.wav + meta.json.
aud:  for each picks.json draw, lines 1-6 by VoxCPM2's own 'ultimate cloning' (prompt_wav + prompt_text + reference_wav =
      the L0 draw), so one voice per audition; plus the re-style route: all 7 lines by controllable cloning
      (reference_wav = a Qwen-designed L0 draw, our own synthetic audio) with a parenthesised accent style note."""
import json, os, sys, time, torch, numpy as np, soundfile as sf
sys.path.insert(0, '/workspace/taylor/accent')
from common import ACC, texts, write_audition
from voxcpm import VoxCPM
DESC = {
 'v_drawl': "A woman in her mid-twenties with a thick Southern drawl from rural East Texas, low-mid pitch, warm alto voice, relaxed and confident",
 'v_texas': "Female, mid-twenties, strong Texas accent, low-mid pitch, warm, unhurried, amused and confident",
}
STYLE = "thick East Texas Southern drawl, unhurried, low and warm, confident and amused"
RESTYLE = [('qa_short_std_k00', 'std'), ('qa_med_say_k12', 'say')]   # Qwen VD draws (picked by msel.py) as timbre refs
N = int(os.environ.get('N', 6)); CFG = 2.0; STEPS = 10
O = f'{ACC}/mine/vox'; A = f'{ACC}/aud'; os.makedirs(O, exist_ok=True); os.makedirs(A, exist_ok=True)
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's, sr', SR, flush=True)
if sys.argv[1] == 'mine':
    meta = {}
    for di, (v, d) in enumerate(DESC.items()):
        for kind in ('std', 'say'):
            t = texts(kind)[0]; t1 = time.time()
            for k in range(N):
                seed = 3000 + 100 * di + 10 * (kind == 'say') + k
                torch.manual_seed(seed); np.random.seed(seed)
                w = m.generate(text=f'({d}){t}', cfg_value=CFG, inference_timesteps=STEPS)
                did = f'vx_{v}_{kind}_k{k:02d}'
                sf.write(f'{O}/{did}.wav', np.asarray(w, dtype=np.float32), SR)
                meta[did] = {'model': 'voxcpm2', 'variant': v, 'instruct': d, 'text_kind': kind, 'text': t,
                             'std': texts('std')[0], 'seed': seed, 'sr': SR, 'cfg': CFG, 'steps': STEPS}
            json.dump(meta, open(f'{O}/meta.json', 'w'), indent=1)
            print(v, kind, N, 'draws', round(time.time() - t1), 's', flush=True)
    print('MINE-DONE', round(time.time() - t0), 's', flush=True)
else:
    mp = f'{A}/meta.json'

    def done(aid, p):   # resume: same reference draw (and file) already rendered
        meta = json.load(open(mp)) if os.path.exists(mp) else {}
        return aid in meta and os.path.exists(f'{A}/{aid}.wav') and (p is None or meta[aid]['ref'].get('wav') == p['wav'])
    for n, p in enumerate(json.load(open(f'{O}/picks.json'))):
        aid = f'B_{p["did"]}'; tx = texts(p['text_kind']); t1 = time.time()
        if done(aid, p): print(aid, 'kept', flush=True); continue
        out = [sf.read(p['wav'], dtype='float32')[0]]
        for i in range(1, 7):
            torch.manual_seed(4000 + 10 * n + i)
            out.append(m.generate(text=tx[i], prompt_wav_path=p['wav'], prompt_text=p['text'],
                                  reference_wav_path=p['wav'], cfg_value=CFG, inference_timesteps=STEPS))
        write_audition(A, aid, out, SR)
        meta = json.load(open(mp)) if os.path.exists(mp) else {}
        meta[aid] = {'ref': p, 'clone': 'voxcpm2 ultimate cloning (prompt_wav+prompt_text+reference_wav = L0 draw)', 'sr': SR}
        json.dump(meta, open(mp, 'w'), indent=1, ensure_ascii=False)
        print(aid, round(time.time() - t1), 's', flush=True)
    for n, (qid, kind) in enumerate(RESTYLE):
        ref = f'{ACC}/mine/qwen/{qid}.wav'; tx = texts(kind); aid = f'B_vxrestyle_{qid}'; t1 = time.time(); out = []
        if done(aid, None): print(aid, 'kept', flush=True); continue
        for i in range(7):
            torch.manual_seed(5000 + 10 * n + i)
            out.append(m.generate(text=f'({STYLE}){tx[i]}', reference_wav_path=ref, cfg_value=CFG, inference_timesteps=STEPS))
        write_audition(A, aid, out, SR)
        meta = json.load(open(mp)) if os.path.exists(mp) else {}
        meta[aid] = {'ref': {'model': 'voxcpm2', 'variant': 'restyle', 'instruct': STYLE, 'text_kind': kind,
                             'timbre_ref': qid, 'timbre_ref_wav': ref, 'cfg': CFG, 'steps': STEPS},
                     'clone': 'voxcpm2 controllable cloning (reference_wav = Qwen VD draw) + style note', 'sr': SR}
        json.dump(meta, open(mp, 'w'), indent=1, ensure_ascii=False)
        print(aid, round(time.time() - t1), 's', flush=True)
    print('AUD-DONE', round(time.time() - t0), 's', flush=True)
