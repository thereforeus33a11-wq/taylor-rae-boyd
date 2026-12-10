"""Smoke test of the helper env: faster-whisper (large-v3, large-v3-turbo), speechbrain ECAPA, WavLM-SV, parselmouth,
pyworld, librosa/soundfile, espeak wav2vec2 phoneme CTC (+ phonemizer/espeak-ng for the expected phonemes)."""
import glob, os, time, traceback
import numpy as np, soundfile as sf, librosa, torch
from smk import Res, REF, REF_TEXT, OUT, timed, reset_peak, peak_gb, gpu_used_mb
r = Res('help')
a16, _ = librosa.load(REF, sr=16000)
others = [f for f in sorted(glob.glob(f'{OUT}/*.wav')) if not os.path.basename(f).startswith(('dbg_', 'ref44', 'world_'))]
r.note(f'compare clips: {others}')

def cos(a, b):
    a, b = np.asarray(a).reshape(-1), np.asarray(b).reshape(-1)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))

try:
    import jiwer
    from faster_whisper import WhisperModel
    from huggingface_hub import snapshot_download
    for tag, src in [('whisper_large_v3', 'large-v3'), ('whisper_turbo', snapshot_download('deepdml/faster-whisper-large-v3-turbo-ct2'))]:
        m, tl = timed(lambda: WhisperModel(src, device='cuda', compute_type='float16'))
        (segs, info), _ = timed(lambda: m.transcribe(REF, language='en', beam_size=5))
        t = time.time(); hyp = ' '.join(s.text.strip() for s in segs); dt = round(time.time() - t, 2)
        norm = lambda s: ''.join(c for c in s.lower() if c.isalnum() or c in " '").split()
        wer = jiwer.wer(' '.join(norm(REF_TEXT)), ' '.join(norm(hyp)))
        r.add(tag, ok=True, load_s=tl, transcribe_s=dt, wer=round(wer, 3), hyp=hyp, nvsmi_mb=gpu_used_mb(),
              call=f"WhisperModel({src!r}, device='cuda', compute_type='float16').transcribe(wav, language='en', beam_size=5)")
        del m
except Exception as e:
    traceback.print_exc(); r.add('whisper', ok=False, error=repr(e)[:500])
try:
    from speechbrain.inference.speaker import EncoderClassifier
    reset_peak()
    ec, tl = timed(lambda: EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb',
                                                       savedir='/root/tl/hf/sb_ecapa', run_opts={'device': 'cuda'}))
    def ecapa(path):
        w, _ = librosa.load(path, sr=16000)
        return ec.encode_batch(torch.tensor(w)[None].cuda()).squeeze().cpu().numpy()
    e0 = ecapa(REF)
    sims = {os.path.basename(f): round(cos(e0, ecapa(f)), 3) for f in others}
    r.add('ecapa', ok=True, load_s=tl, dim=int(e0.shape[-1]), cos_ref_vs=sims, peak_alloc_gb=peak_gb(),
          call="EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/root/tl/hf/sb_ecapa', run_opts={'device':'cuda'}).encode_batch(wav16k[None])")
except Exception as e:
    traceback.print_exc(); r.add('ecapa', ok=False, error=repr(e)[:500])
try:
    from transformers import AutoFeatureExtractor, WavLMForXVector
    fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
    sv = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').cuda().eval()
    def wavlm(path):
        w, _ = librosa.load(path, sr=16000)
        x = fe(w, sampling_rate=16000, return_tensors='pt').to('cuda')
        with torch.no_grad():
            return sv(**x).embeddings.squeeze().cpu().numpy()
    e0 = wavlm(REF)
    sims = {os.path.basename(f): round(cos(e0, wavlm(f)), 3) for f in others}
    r.add('wavlm_sv', ok=True, dim=int(e0.shape[-1]), cos_ref_vs=sims,
          call="WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv')(**AutoFeatureExtractor(...)(wav16k, sampling_rate=16000, return_tensors='pt')).embeddings")
except Exception as e:
    traceback.print_exc(); r.add('wavlm_sv', ok=False, error=repr(e)[:500])
try:
    import parselmouth
    snd = parselmouth.Sound(REF)
    f0 = snd.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=500).selected_array['frequency']
    f0 = f0[f0 > 0]
    r.add('parselmouth', ok=True, f0_median=round(float(np.median(f0)), 1), f0_p10_p90=[round(float(np.percentile(f0, 10)), 1), round(float(np.percentile(f0, 90)), 1)])
except Exception as e:
    traceback.print_exc(); r.add('parselmouth', ok=False, error=repr(e)[:500])
try:
    import pyworld as pw
    x, fs = sf.read(REF); x = np.ascontiguousarray(x, dtype=np.float64)
    f0, t = pw.harvest(x, fs); sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    # timbre-change capability check: +1 semitone pitch and a 5 % formant (envelope) stretch, then resynthesis
    alpha = 1.05; n = sp.shape[1]; idx = np.clip((np.arange(n) / alpha).astype(int), 0, n - 1)
    y = pw.synthesize(np.ascontiguousarray(f0 * 2 ** (1 / 12)), np.ascontiguousarray(sp[:, idx]), np.ascontiguousarray(ap), fs)
    sf.write(f'{OUT}/world_shift.wav', y.astype(np.float32), fs)
    r.add('pyworld', ok=True, fs=fs, frames=int(len(f0)), out=f'{OUT}/world_shift.wav', call='pw.harvest / pw.cheaptrick / pw.d4c / pw.synthesize')
except Exception as e:
    traceback.print_exc(); r.add('pyworld', ok=False, error=repr(e)[:500])
try:
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    P = 'facebook/wav2vec2-lv-60-espeak-cv-ft'
    proc = Wav2Vec2Processor.from_pretrained(P)
    mdl = Wav2Vec2ForCTC.from_pretrained(P).cuda().eval()
    x = proc(a16, sampling_rate=16000, return_tensors='pt').input_values.cuda()
    with torch.no_grad():
        ids = mdl(x).logits.argmax(-1)
    heard = proc.batch_decode(ids)[0]
    try:
        from phonemizer import phonemize
        expected = phonemize(REF_TEXT, language='en-us', backend='espeak', strip=True, preserve_punctuation=False, with_stress=False)
    except Exception as e:
        expected = f'phonemizer failed: {e!r}'
    r.add('w2v2_espeak', ok=True, heard=heard[:300], expected_espeak=expected[:300],
          call="Wav2Vec2ForCTC.from_pretrained('facebook/wav2vec2-lv-60-espeak-cv-ft'); Wav2Vec2Processor(...).batch_decode(logits.argmax(-1))")
except Exception as e:
    traceback.print_exc(); r.add('w2v2_espeak', ok=False, error=repr(e)[:500])
# every teacher output: does it say the line? (Whisper large-v3, WER against the intended words)
try:
    import jiwer
    from faster_whisper import WhisperModel
    from smk import LINE
    ANGRY = "Oh, you have got to be kidding me. Again? I told that man twice!"
    wm = WhisperModel('large-v3', device='cuda', compute_type='float16')
    norm = lambda s: ' '.join(''.join(c for c in s.lower() if c.isalnum() or c in " '").split())
    for f in others:
        exp = ANGRY if 'angry' in f else LINE
        a, _ = librosa.load(f, sr=16000)
        hyp = ' '.join(x.text.strip() for x in wm.transcribe(a, language='en', beam_size=5)[0])
        r.add('wer_' + os.path.basename(f)[:-4], ok=True, dur=round(len(a) / 16000, 2), wer=round(jiwer.wer(norm(exp), norm(hyp)), 3), hyp=hyp)
except Exception as e:
    traceback.print_exc(); r.add('wer_outputs', ok=False, error=repr(e)[:300])
print('SMOKE-HELP-DONE', flush=True)
