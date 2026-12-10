"""Smoke test: ZONOS3-Mini through its plain-PyTorch reference generator, in-process (the CUDA server cannot run on
Blackwell sm_120: FlashAttention-3 has no sm_120 kernels and FlashInfer prefill rejects head_dim 32).
OUR clip as the voice; never a default voice. Run from /root/tl/ZONOS3-Mini with the z3 venv."""
import base64, json, os, sys, time, traceback
import numpy as np, torch
sys.path.insert(0, '/workspace/taylor/voice7/inst')
from smk import Res, REF, LINE, OUT, reset_peak, peak_gb, gpu_used_mb
os.chdir('/root/tl/ZONOS3-Mini')
r = Res('z3')
from zonos3.reference.lm import Zonos3LM
from zonos3.reference.synth import ReferenceAssets, synthesize
from zonos3.utils import release
from zonos3.models.text_extra import TextExtraRows
dev, dt = torch.device('cuda'), torch.bfloat16
reset_peak(); t = time.time()
lm = Zonos3LM.load(release.RELEASE_LM, device=dev, dtype=dt)
assets = ReferenceAssets.load(steer_bundle='assets/steering/studio_bundle_mect60k_x10.json', accent_adapters=None, laci_heads={})
assets.grow(lm)
lm.append_text_rows(TextExtraRows.load(release.RELEASE_TEXT_ROWS))
load_s = round(time.time() - t, 1)
r.note(f'loaded {release.RELEASE_LM} in {load_s} s (bf16)')
b64 = base64.b64encode(open(REF, 'rb').read()).decode()
CALL = ("lm = Zonos3LM.load(release.RELEASE_LM, device, torch.bfloat16); assets = ReferenceAssets.load(steer_bundle="
        "'assets/steering/studio_bundle_mect60k_x10.json', accent_adapters=None, laci_heads={}); assets.grow(lm); "
        "lm.append_text_rows(TextExtraRows.load(release.RELEASE_TEXT_ROWS)); res = synthesize(lm, request, assets=assets, "
        "device=device, dtype=torch.bfloat16)  # res.pcm float 44.1 kHz")
cases = [
    ('ref_plain', {'speaker_audio_base64': b64, 'seed': 7}),
    ('ref_plain_warm', {'speaker_audio_base64': b64, 'seed': 8}),
    ('ref_controls', {'speaker_audio_base64': b64, 'seed': 7,
                      'controls': {'emotions.happy': 2.5, 'mood.arousal': 2.0, 'expressive.expressive': 4.0, 'delivery.conversational': 2.0}}),
    ('emb_controls', {'speaker_audio_base64': b64, 'speaker_mode': 'embedding', 'seed': 7, 'controls_cfg_scale': 1.5,
                      'controls': {'emotions.happy': 2.5, 'mood.arousal': 2.0, 'pitch.pitch_range': 1.0}}),
]
import soundfile as sf
for tag, extra in cases:
    req = {'text': LINE, 'language': 'en_us', **extra}
    try:
        torch.cuda.synchronize(); t = time.time()
        res = synthesize(lm, req, assets=assets, device=dev, dtype=dt)
        torch.cuda.synchronize(); g = round(time.time() - t, 2)
        pcm = np.asarray(res.pcm, dtype=np.float32).reshape(-1)
        out = f'{OUT}/z3_{tag}.wav'; sf.write(out, pcm, 44100)
        dur = round(len(pcm) / 44100, 2)
        r.add(tag, ok=True, load_s=load_s, gen_s=g, audio_s=dur, rtf=round(g / max(dur, 1e-3), 3), sr=44100, seed=res.seed,
              peak_alloc_gb=peak_gb(), nvsmi_mb=gpu_used_mb(), out=out, call=CALL,
              request={k: (v if k != 'speaker_audio_base64' else '<REF wav b64>') for k, v in req.items()})
    except Exception as e:
        traceback.print_exc(); r.add(tag, ok=False, error=repr(e)[:500])
# speaker embedding access (192-d) for blending later
try:
    from zonos3.reference import synth as S
    import inspect
    r.note('synth helpers: ' + ', '.join(n for n in dir(S) if 'speaker' in n.lower() or 'embed' in n.lower() or n == 'slerp'))
    enc = [n for n in dir(lm) if 'speaker' in n.lower() or 'embed' in n.lower()]
    r.note('lm attrs with speaker/embed: ' + ', '.join(enc))
except Exception as e:
    r.note(f'embedding introspection failed: {e!r}')
print('SMOKE-Z3-DONE', flush=True)
