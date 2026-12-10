"""AST music/laughter probabilities along the whole 16 kHz source (2 s windows, hop 1 s). Measurement only.
Usage: run9.sh help -I tools/ast_timeline.py <work dir> <out json>"""
import json, sys
import numpy as np, soundfile as sf, torch
from transformers import ASTFeatureExtractor, ASTForAudioClassification
W, OUT = sys.argv[1:3]
x, sr = sf.read(f'{W}/src16.wav', dtype='float32')
name = 'MIT/ast-finetuned-audioset-10-10-0.4593'
fe = ASTFeatureExtractor.from_pretrained(name); m = ASTForAudioClassification.from_pretrained(name).cuda().eval()
lab = m.config.id2label
groups = {'music': ['Music', 'Musical instrument', 'Background music', 'Theme music', 'Jingle (music)'],
          'laugh': ['Laughter', 'Giggle', 'Chuckle, chortle', 'Belly laugh', 'Snicker'], 'speech': ['Speech']}
ids = {k: [i for i, l in lab.items() if l in v] for k, v in groups.items()}
L, H = 2 * sr, sr
starts = list(range(0, len(x) - L, H)); out = {k: [] for k in groups}
for i in range(0, len(starts), 64):
    feats = fe([x[s:s + L] for s in starts[i:i + 64]], sampling_rate=sr, return_tensors='pt')
    with torch.no_grad():
        p = torch.sigmoid(m(**{k: v.cuda() for k, v in feats.items()}).logits).cpu().numpy()
    for k in groups:
        out[k] += [round(float(v), 3) for v in p[:, ids[k]].max(1)]
json.dump({'start_s': [s / sr for s in starts], 'win_s': 2.0, **out}, open(OUT, 'w'))
print('TIMELINE-DONE', len(starts), flush=True)
