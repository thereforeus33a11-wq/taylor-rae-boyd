import torch, torchaudio, soundfile as sf, librosa, re, sys, json, os
os.environ.setdefault('TORCH_HOME', '/root/tl/torch_home')
b = torchaudio.pipelines.MMS_FA; m = b.get_model(with_star=False).cuda().eval(); tok = b.get_tokenizer(); al = b.get_aligner()
T = json.load(open(sys.argv[1])); x, sr = sf.read(T['audio']['path'], dtype='float32'); x16 = librosa.resample(x, orig_sr=sr, target_sr=16000)
words = [re.sub(r"[^a-z]", '', w.lower()) for w in T['text'].split()]; words = [w for w in words if w]
with torch.inference_mode(): em, _ = m(torch.from_numpy(x16)[None].cuda())
spans = al(em[0], tok(words)); r = x16.shape[0] / em.shape[1] / 16000
print([(w, round(s[0].start * r, 3), round(s[-1].end * r, 3)) for w, s in zip(words, spans)][:12])
