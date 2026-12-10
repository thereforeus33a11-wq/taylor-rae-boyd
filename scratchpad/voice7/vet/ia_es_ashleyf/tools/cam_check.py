import sys, subprocess, numpy as np, sherpa_onnx
wav, model = sys.argv[1:3]; SR = 16000
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,dtype=np.float32).copy()
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=model, num_threads=4))
def emb(seg):
    s = ext.create_stream(); s.accept_waveform(SR, seg); s.input_finished(); e = np.array(ext.compute(s)); return e/(np.linalg.norm(e)+1e-9)
E = np.stack([emb(x[int(t*SR):int((t+3)*SR)]) for t in np.arange(0, len(x)/SR-3+1e-6, 1.0)]); w = emb(x)
S = E @ E.T; iu = np.triu_indices(len(E), 1)
print('CAM++ windows', len(E), 'sim to whole min %.3f median %.3f' % ((E@w).min(), np.median(E@w)), 'pairwise min %.3f p5 %.3f median %.3f' % (S[iu].min(), np.percentile(S[iu],5), np.median(S[iu])))
