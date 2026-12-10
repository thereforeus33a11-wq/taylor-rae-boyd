"""AudioSet tagger (AST, measurement only) over each clip: 2 s windows, hop 0.5 s. Reports max laughter / music /
crowd-type probabilities per clip, to find her laughs and to catch music beds or laughter overlap.
Usage: run9.sh help -I tools/verify_ast.py <data dir> <manifest jsonl> <out json>"""
import json, sys
import numpy as np, soundfile as sf, torch, librosa
from transformers import ASTFeatureExtractor, ASTForAudioClassification
D, MIN, OUT = sys.argv[1:4]
name = 'MIT/ast-finetuned-audioset-10-10-0.4593'
fe = ASTFeatureExtractor.from_pretrained(name); m = ASTForAudioClassification.from_pretrained(name).cuda().eval()
lab = m.config.id2label
want = {k: [i for i, l in lab.items() if l in v] for k, v in {
    'laugh': ['Laughter', 'Giggle', 'Chuckle, chortle', 'Belly laugh', 'Snicker', 'Baby laughter'],
    'music': ['Music', 'Musical instrument', 'Background music', 'Theme music', 'Jingle (music)'],
    'male': ['Male speech, man speaking'], 'female': ['Female speech, woman speaking'],
    'conversation': ['Conversation'], 'speech': ['Speech'], 'breath': ['Breathing', 'Sigh'],
    'crowd': ['Crowd', 'Chatter', 'Hubbub, speech noise, speech babble']}.items()}
rows = [json.loads(l) for l in open(MIN)]
res = {}
for r in rows:
    x, sr = sf.read(f"{D}/{r['file']}", dtype='float32')
    x = librosa.resample(x, orig_sr=sr, target_sr=16000)
    L, H = 32000, 8000
    starts = list(range(0, max(1, len(x) - L + 1), H))
    feats = fe([x[s:s + L] for s in starts], sampling_rate=16000, return_tensors='pt')
    with torch.no_grad():
        p = torch.sigmoid(m(**{k: v.cuda() for k, v in feats.items()}).logits).cpu().numpy()
    out = {}
    for k, ids in want.items():
        v = p[:, ids].max(1)
        out[k + '_max'] = round(float(v.max()), 3); out[k + '_at_s'] = round(starts[int(v.argmax())] / 16000 + 1.0, 2)
    res[r['id']] = out
json.dump(res, open(OUT, 'w'), indent=0)
print('AST-DONE', len(res), flush=True)
