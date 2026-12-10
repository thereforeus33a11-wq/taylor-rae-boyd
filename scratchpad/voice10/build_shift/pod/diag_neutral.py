"""diag_neutral.py: DIAGNOSTIC ONLY. Two content-neutral sentences (no pet names, no regional words) re-performed by VoxCPM2
(ultimate clone, same settings) from the shifted refs of each cfg, to separate the voice itself from the content and delivery
of his lines in the gender read. Usage: CFGS=p7f86,p8f83 run10.sh vox build_shift/pod/diag_neutral.py"""
import os, sys, time, subprocess
sys.path.insert(0, '/workspace/taylor/voice10/build_shift/pod')
from bs import *
SENTS = ['The train leaves the station at a quarter past nine every morning, and it is usually on time.',
         'We checked the weather report before we packed the car and drove out to the lake.']
REFS = ['v9r_019', 'v9r_014']
while int(subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()[0]) < 30000:
    print('GPU busy', flush=True); time.sleep(30)
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False); SR = m.tts_model.sample_rate
os.makedirs(f'{W}/diag', exist_ok=True)
for cfg in os.environ['CFGS'].split(','):
    for k, (t, rid) in enumerate(zip(SENTS, REFS)):
        ref = f'{RL}/{cfg}/{rid}.wav'; seed_all(777000 + 10 * LEVEL_ORDER.index(cfg) + k)
        w = m.generate(text=t, prompt_wav_path=ref, prompt_text=REFTXT[rid]['text'], reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
        print(cfg, k, save_take(f'{W}/diag/neutral_{cfg}_s{k}.wav', w, SR), flush=True)
print('NEUTRAL-DONE', flush=True)
