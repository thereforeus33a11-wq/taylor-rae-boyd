"""VoxCPM2 arms. DRAFT, not yet run.  Usage: run.sh vox render_vox.py V1,V2
  V1  controllable cloning: reference_wav = design/master.wav, text = "(<mood style note>)<line>"
  V2  ultimate cloning: prompt_wav = reference_wav = refs/<drive>.wav (the mood reference, our own audio),
      prompt_text = its exact words, text = the line (continues the reference's timbre, rhythm and emotion)
3 takes per line; seed = arms[arm] + 10*line + take. Out: takes/<arm>/l<i>_t<k>.wav + meta.json."""
import sys, time
from common_alive import (R, DRIVE, DRIVES, MASTER, arm_seed, seed_all, save, take_path, log_meta, todo, line_text,
                          ref_wav, ref_txt)
from voxcpm import VoxCPM

CFG, STEPS = 2.0, 10
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
for arm in sys.argv[1].split(','):
    for i, k in todo(arm):
        d = DRIVE[i]; seed = arm_seed(arm, i, k); seed_all(seed); t1 = time.time()
        if arm == 'V1':
            note = DRIVES[d]['vox_note']
            w = m.generate(text=f'({note}){line_text(i)}', reference_wav_path=MASTER, cfg_value=CFG, inference_timesteps=STEPS)
            rec = {'mode': 'controllable cloning', 'reference_wav': MASTER, 'style_note': note}
        elif arm == 'V2':
            ref = ref_wav(d)
            w = m.generate(text=line_text(i), prompt_wav_path=ref, prompt_text=ref_txt(d), reference_wav_path=ref,
                           cfg_value=CFG, inference_timesteps=STEPS)
            rec = {'mode': 'ultimate cloning', 'reference_wav': ref, 'prompt_text': ref_txt(d)}
        else:
            raise SystemExit(f'unknown arm {arm}')
        dur = save(take_path(arm, i, k), w, SR)
        rec.update(model='openbmb/VoxCPM2', line=i, take=k, drive=d, text=line_text(i), seed=seed, cfg=CFG, steps=STEPS, sr=SR, dur=dur)
        log_meta(arm, f'l{i}_t{k}', rec)
        print(arm, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), 's', flush=True)
    print(arm, 'ARM-DONE', round(time.time() - t0), 's', flush=True)
print('VOX-DONE', flush=True)
