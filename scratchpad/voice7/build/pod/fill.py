"""Fill round for lines with fewer than 2 passing takes (mostly lively lines whose median F0 went above 260 Hz).
Usage: run7.sh <cbx|vox|ming> fill.py <cbx|vox|ming> fill.json     fill.json = {variant: {teacher: [lines]}}
Extra takes t3, t4, t5 use the variant's calmer SUNNY reference (same timbre recipe) instead of the drive's own reference:
  cbx:  t3, t4 drives[d].cbx; t5 drives['plain'].cbx (exaggeration 0.5, cfg 0.5); temperature 0.8
  vox:  t3, t4 ultimate clone on the sunny reference; t5 controllable clone with the drive's style note
  ming: t3 TTS with tags, greedy; t4 TTS with tags, temperature 0.6; t5 TTS plain text, temperature 0.6"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import *
T = sys.argv[1]; FILL = json.load(open(sys.argv[2]))
t0 = time.time()
if T == 'cbx':
    import torch
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device='cuda'); SR = m.sr
elif T == 'vox':
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False); SR = m.tts_model.sample_rate
else:
    import soundfile as sf
    sys.path.insert(0, '/root/tl/Ming-3.0-tts'); os.chdir('/root/tl/Ming-3.0-tts')
    from ming_tts import MingTTS
    m = MingTTS(open('/root/tl/ming_model_path').read().strip(), text_normalization=True)
print('loaded', round(time.time() - t0), flush=True)
for v, tl in FILL.items():
    ls = tl.get(T, [])
    if not ls: continue
    c = chosen()[v]; d = f'{TK}/{v}/{T}'
    ref, rtext, cut, ctext = vref(v, 'sunny')
    if T == 'cbx':
        m.prepare_conditionals(ref, exaggeration=0.5)
        if c.get('override_emb'):
            bl = torch.load(f"{R7}/{c['dir']}/blend.pt"); g = m.conds.gen['embedding']; s = m.conds.t3.speaker_emb
            m.conds.gen['embedding'] = bl['xvec'].reshape(1, -1).to(device=g.device, dtype=g.dtype)
            m.conds.t3.speaker_emb = bl['ve'].reshape(1, -1).to(device=s.device, dtype=s.dtype)
    for i in ls:
        drive = DRIVE[i]
        for k in (3, 4, 5):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = seed_of(v, T, i, k); seed_all(seed); t1 = time.time()
            base = {'line': i, 'take': k, 'drive': drive, 'fill': 'extra take on the variant SUNNY reference (calmer, inside the F0 screen)', 'seed': seed}
            if T == 'cbx':
                P = DRIVES[drive]['cbx'] if k < 5 else DRIVES['plain']['cbx']
                w = m.generate(LINES[i], exaggeration=P['exaggeration'], cfg_weight=P['cfg_weight'], temperature=0.8).squeeze(0).cpu().numpy()
                rec = {'teacher': 'Chatterbox 0.5B (ResembleAI/chatterbox, chatterbox-tts 0.1.7), MIT', 'text': LINES[i], 'reference': ref,
                       'reference_text': rtext, 'exaggeration': P['exaggeration'], 'cfg_weight': P['cfg_weight'], 'temperature': 0.8,
                       'setting': 'cbx' if k < 5 else 'plain', 'blend_vectors_override': bool(c.get('override_emb')), 'watermark': 'Perth (kept)'}
            elif T == 'vox':
                if k < 5:
                    text = LINES[i]; mode = 'ultimate clone'
                    w = m.generate(text=text, prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
                else:
                    text = f"({DRIVES[drive]['vox_note']}){LINES[i]}"; mode = 'controllable clone'
                    w = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
                rec = {'teacher': 'VoxCPM2 (openbmb/VoxCPM2, voxcpm 2.0.3), Apache-2.0', 'mode': mode, 'text': text, 'reference': ref,
                       'reference_text': rtext if k < 5 else None, 'cfg_value': 2.0, 'inference_timesteps': 10}
            else:
                text = L10['variants']['ming'][i] if k < 5 else LINES[i]
                kw = dict(task='TTS', language_id='English', text=text, prompt_wav_path=cut, prompt_text=ctext, use_spk_emb=True,
                          temperature=0.0 if k == 3 else 0.6)
                try:
                    m.synthesize(output_path=f'{d}/_tmp.wav', **kw); w, SR = sf.read(f'{d}/_tmp.wav')
                except Exception as e:
                    print(v, T, f'l{i}_t{k}', 'FAILED', repr(e)[:200], flush=True); continue
                rec = {'teacher': 'Ming-3.0-tts-0.5B (inclusionAI/Ming-3.0-tts-0.5B), MIT', **kw}
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {**rec, **base, 'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(v, T, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
print('FILL-DONE', flush=True)
