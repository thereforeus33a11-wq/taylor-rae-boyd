"""Whisper-small on each isolated probe word (a rough intelligibility check between symbol candidates)."""
import json, sys, subprocess, collections
import numpy as np
from faster_whisper import WhisperModel
d = sys.argv[1]
meta = json.load(open(f'{d}/meta.json'))
WORDS = {'tˈ_.': 'two', 'dˈ_.': 'do', 'jˈ_.': 'you', 'sˈ_n.': 'soon', 'fˈ_d.': 'food', 'mˈ_v.': 'move', 'θɹˈ_.': 'through',
         'ʃˈ_z.': 'shoes', 'nˈ_.': 'new|no|now', 'ɡˈ_.': 'go', 'slˈ_.': 'slow', 'dˈ_nt.': "don't", 'ɹˈ_d.': 'road|rode',
         'hˈ_m.': 'home', 'ˈ_.': 'oh'}
m = WhisperModel('small', device='cpu', compute_type='int8')
hits = collections.defaultdict(list)
for r in meta:
    if r['lex'] not in ('GOOSE', 'GOAT'): continue
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', r['wav'], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                       capture_output=True, check=True).stdout, dtype=np.float32)
    pcm = np.concatenate([np.zeros(4000, np.float32), pcm, np.zeros(4000, np.float32)])
    segs, _ = m.transcribe(pcm, language='en', beam_size=5)
    hyp = ' '.join(s.text.strip() for s in segs).strip().lower().strip('.!?,')
    want = WORDS[r['frame']].split('|')
    if r['frame'] == 'nˈ_.': want = ['new'] if r['lex'] == 'GOOSE' else ['no', 'know']
    ok = hyp in want or hyp.replace('2', 'two') in want
    hits[(r['lex'], r['sym'])].append((hyp, ok))
    r['hyp'] = hyp
for k, v in hits.items():
    print(k[0], k[1], f'{sum(o for _, o in v)}/{len(v)}', ' | '.join(h for h, _ in v))
json.dump(meta, open(f'{d}/asr.json', 'w'), ensure_ascii=False, indent=1)
