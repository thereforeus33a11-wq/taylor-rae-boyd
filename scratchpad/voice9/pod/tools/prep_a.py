"""Stage A (GPU, help venv): decode the source, transcribe with word timestamps, ECAPA window embeddings, F0, frame RMS.
Usage: run9.sh help tools/prep_a.py <src.mp3> <workdir>
Writes: <work>/src16.wav, <work>/src24.wav (float32), asr.json, ecapa_win.npz, f0.npz, rms.npz"""
import json, os, subprocess, sys, time
import numpy as np, soundfile as sf, torch

src, W = sys.argv[1], sys.argv[2]
os.makedirs(W, exist_ok=True)
t0 = time.time()
w16, w24 = f'{W}/src16.wav', f'{W}/src24.wav'
if not os.path.exists(w16):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_f32le', w16], check=True)
if not os.path.exists(w24):
    r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', src, '-ac', '1', '-af', 'aresample=resampler=soxr:precision=28',
                        '-ar', '24000', '-c:a', 'pcm_f32le', w24])
    if r.returncode != 0:
        subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', src, '-ac', '1', '-ar', '24000', '-c:a', 'pcm_f32le', w24], check=True)
x16, sr = sf.read(w16, dtype='float32')
print('decoded', len(x16) / sr, 's', round(time.time() - t0, 1), flush=True)
info = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,sample_rate,channels,bit_rate', '-of', 'json', src],
                      capture_output=True, text=True).stdout
json.dump(json.loads(info), open(f'{W}/src_probe.json', 'w'))

# --- ASR with word timestamps
if not os.path.exists(f'{W}/asr.json'):
    from faster_whisper import WhisperModel
    m = WhisperModel('large-v3', device='cuda', compute_type='float16')
    segs, inf = m.transcribe(w16, language='en', beam_size=5, word_timestamps=True, condition_on_previous_text=False,
                             vad_filter=False, temperature=[0.0, 0.2, 0.4])
    out = []
    for s in segs:
        out.append({'id': s.id, 'start': s.start, 'end': s.end, 'text': s.text, 'avg_logprob': s.avg_logprob,
                    'no_speech_prob': s.no_speech_prob, 'compression_ratio': s.compression_ratio,
                    'words': [[w.start, w.end, w.word, w.probability] for w in (s.words or [])]})
    json.dump({'duration': inf.duration, 'segments': out}, open(f'{W}/asr.json', 'w'))
    del m; torch.cuda.empty_cache()
    print('asr', len(out), 'segments', round(time.time() - t0, 1), flush=True)

# --- ECAPA sliding windows (1.5 s, hop 0.25 s)
if not os.path.exists(f'{W}/ecapa_win.npz'):
    from speechbrain.inference.speaker import EncoderClassifier
    enc = EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/root/tl/hf/sb_ecapa', run_opts={'device': 'cuda'})
    L, H = int(1.5 * sr), int(0.25 * sr)
    starts = np.arange(0, len(x16) - L, H)
    embs = []
    xt = torch.from_numpy(x16)
    for i in range(0, len(starts), 256):
        b = torch.stack([xt[s:s + L] for s in starts[i:i + 256]]).cuda()
        with torch.no_grad():
            e = enc.encode_batch(b).squeeze(1).float().cpu().numpy()
        embs.append(e)
    E = np.concatenate(embs)
    np.savez(f'{W}/ecapa_win.npz', start=starts / sr, dur=1.5, emb=E)
    print('ecapa windows', E.shape, round(time.time() - t0, 1), flush=True)

# --- F0 (Praat, 10 ms) + harmonicity, frame RMS (10 ms)
if not os.path.exists(f'{W}/f0.npz'):
    import parselmouth
    snd = parselmouth.Sound(x16.astype(np.float64), sampling_frequency=sr)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=600)
    f0 = p.selected_array['frequency']; t = p.xs()
    hn = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=70)
    np.savez(f'{W}/f0.npz', t=t, f0=f0, hnr_t=hn.xs(), hnr=hn.values[0])
    print('f0 done', round(time.time() - t0, 1), flush=True)
if not os.path.exists(f'{W}/rms.npz'):
    hop = int(0.01 * sr); n = len(x16) // hop
    fr = x16[:n * hop].reshape(n, hop)
    rms = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    np.savez(f'{W}/rms.npz', t=(np.arange(n) + 0.5) * 0.01, db=rms)
print('STAGE-A-DONE', round(time.time() - t0, 1), flush=True)
