"""Mood reference clips in HER timbre: VoxCPM2 controllable cloning of design/master.wav with one style note per
mood. DRAFT, not yet run.  Usage: run.sh vox refs_vox.py [N]   (N draws per drive, default 4)
Out: refs/<drive>_k<k>.wav + refs/meta.json. screen.py refs then picks one per drive -> refs/<drive>.wav.
Seeds: 6400 + 10*drive_index + k (drive_index in drive_order: sunny tease bright flare firm sleepy soft).
Every clip is our own generated audio: reference_wav = the master, which was designed from text."""
import json, os, sys, time
from common_alive import R, L10, DRIVES, REF_TEXT, DRIVE_ORDER, MASTER, seed_all, save
from voxcpm import VoxCPM

N = int(sys.argv[1]) if len(sys.argv) > 1 else 4
CFG, STEPS = 2.0, 10
O = f'{R}/refs'; os.makedirs(O, exist_ok=True)
assert os.path.exists(MASTER), 'pick the master first (screen.py pick <draw>)'
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
mp = f'{O}/meta.json'
meta = json.load(open(mp)) if os.path.exists(mp) else {}
for di, drive in enumerate(DRIVE_ORDER):
    note = DRIVES[drive]['vox_note']
    for k in range(N):
        rid = f'{drive}_k{k}'
        if rid in meta and os.path.exists(f'{O}/{rid}.wav'): continue
        seed = L10['seeds']['refs'] + 10 * di + k; seed_all(seed); t1 = time.time()
        w = m.generate(text=f'({note}){REF_TEXT[drive]}', reference_wav_path=MASTER, cfg_value=CFG, inference_timesteps=STEPS)
        dur = save(f'{O}/{rid}.wav', w, SR)
        meta[rid] = {'model': 'openbmb/VoxCPM2', 'mode': 'controllable cloning of design/master.wav + style note',
                     'drive': drive, 'style_note': note, 'text': REF_TEXT[drive], 'seed': seed, 'cfg': CFG,
                     'steps': STEPS, 'sr': SR, 'dur': dur}
        json.dump(meta, open(mp, 'w'), indent=1, ensure_ascii=False)
        print(rid, dur, 's in', round(time.time() - t1, 1), 's', flush=True)
print('REFS-DONE', round(time.time() - t0), 's', flush=True)
