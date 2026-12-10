"""Synthetic third blend component (vox venv; run with -I): VoxCPM2 voice design from a text description only
(no reference audio, so no real person's recording is used). For each candidate (description x seed):
  1. design clip: '(description)' + design text, no reference  -> des/<cand>/ref.wav
  2. 10 more clips of that designed voice: VoxCPM2 ultimate clone of ref.wav on neutral sentences -> des/<cand>/d_NN.wav
The candidate furthest from every real person (her, FEE060, stranger set) is picked later with sv9.py.
Usage: run9.sh vox -I design9.py"""
import os, sys, time, json
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import *
print('gpu free', wait_gpu(), flush=True)
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
DESC = {
 'e1': 'A 21-year-old woman from rural East Texas, chatting with a friend. Mid pitch, full, clear and bright young voice, warm chest tone, '
       'never breathy, raspy, squeaky, childish or old. Lively and relaxed, a smile in her voice, natural Southern US accent.',
 'e2': 'Young woman, about twenty-one, small-town Texan, outdoorsy and confident. Medium pitch, round, firm and clear voice with a bright '
       'forward edge, not breathy, not girlish, not old. Easy and expressive, natural Southern drawl.',
}
DTEXT = "Heya! Got five drops left, then I'm headed for somethin' cold. Take a left at the feed store, it's the blue house with the dog. Can't miss it, hon."
NEUTRAL = ["The bus was late again this morning, so I walked the long way past the river and the old mill.",
           "We painted the porch on Saturday, and by Sunday the whole yard smelled like fresh paint and cut grass.",
           "If you need the ladder, it's in the shed behind the truck, right next to the fishing poles.",
           "She told me the market opens at seven, but nobody shows up before eight anyhow.",
           "I fixed the chain twice this week, and the second time it held all the way across town.",
           "There's a little diner off the highway that makes the best peach pie you ever had.",
           "My cousin drove up from the coast with a cooler full of shrimp and a radio that only plays one station.",
           "We waited out the storm under the bridge, laughing about how wet the dog got.",
           "Turn the fan on high and leave the window cracked, it cools down real nice after dark.",
           "Tomorrow I'm sleeping in, and nobody's gonna talk me out of it."]
out = f'{B}/des'; os.makedirs(out, exist_ok=True)
log = {}
for dk, desc in DESC.items():
    for s in (9101, 9102, 9103):
        cand = f'{dk}_{s}'; d = f'{out}/{cand}'; os.makedirs(d, exist_ok=True)
        seed_all(s)
        w = m.generate(text=f'({desc}){DTEXT}', cfg_value=2.0, inference_timesteps=10)
        save_take(f'{d}/ref.wav', w, SR)
        for j, t in enumerate(NEUTRAL):
            seed_all(s * 100 + j)
            w = m.generate(text=t, prompt_wav_path=f'{d}/ref.wav', prompt_text=DTEXT, reference_wav_path=f'{d}/ref.wav', cfg_value=2.0, inference_timesteps=10)
            save_take(f'{d}/d_{j:02d}.wav', w, SR)
        log[cand] = {'description': desc, 'design_text': DTEXT, 'seed': s, 'clone_seeds': f'{s}*100+j', 'neutral_texts': NEUTRAL,
                     'engine': 'VoxCPM2 (voxcpm 2.0.3), Apache-2.0, voice design (no reference audio) then ultimate clone of the design clip'}
        print('designed', cand, flush=True)
json.dump(log, open(f'{out}/design_meta.json', 'w'), indent=1)
print('DESIGN-DONE', flush=True)
