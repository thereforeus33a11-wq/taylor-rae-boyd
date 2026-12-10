"""Build judge key files for the bake-off (run with voice2/venv/bin/python; local only).
  mkkey.py alive  <out.json> <dir|-> [arm ...] [--anchors]   ->  {arm: {"stem": <dir>/<arm>}}  (every <stem>_l0.wav in
                                                               dir when no arms are named) + the two flat anchors
  mkkey.py accent <out.json> <dir> arm [arm ...] [--anchors] ->  joins <dir>/<arm>_l*.wav (0.8 s gaps) into
                                                               <dir>/joined/<arm>.wav; key for voice4/e2a/tools/accent_judge.py
Anchors (the two clips the user heard as flat): ANC_A = Kokoro rwA (voice4/e2a/aud), ANC_B = b22 H_l1 (voice4/e2b/aud)."""
import json, os, re, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
L10 = json.load(open(os.path.join(HERE, '..', 'lines10.json')))
ANCH = {'ANC_A': f'{SCR}/voice4/e2a/aud/rwA', 'ANC_B': f'{SCR}/voice4/e2b/aud/H_l1'}


def lines_of(stem):
    d, b = os.path.split(stem)
    n = sorted(int(m.group(1)) for f in os.listdir(d) for m in [re.fullmatch(re.escape(b) + r'_l(\d+)\.wav', f)] if m)
    assert n and n == list(range(len(n))), f'bad per-line set for {stem}'
    return [f'{stem}_l{i}.wav' for i in n]


a = sys.argv[1:]; anchors = '--anchors' in a; a = [x for x in a if x != '--anchors']
mode, out = a[0], a[1]
d = None if a[2] == '-' else os.path.abspath(a[2]); arms = a[3:]     # '-' = anchors only
if d and not arms:
    arms = sorted({m.group(1) for f in os.listdir(d) for m in [re.fullmatch(r'(.+)_l0\.wav', f)] if m})
stems = {arm: os.path.join(d, arm) for arm in arms} if d else {}
if anchors: stems.update(ANCH)
key = {}
for k, stem in stems.items():
    fs = lines_of(stem)
    if mode == 'alive':
        key[k] = {'stem': stem, 'anchor': k in ANCH}
    else:
        jd = os.path.join(d or os.path.dirname(os.path.abspath(out)), 'joined'); os.makedirs(jd, exist_ok=True)
        parts, sr0 = [], None
        for f in fs:
            x, sr = sf.read(f, dtype='float32', always_2d=True); x = x.mean(1)
            sr0 = sr0 or sr; assert sr == sr0, f'mixed sample rates in {stem}'
            parts += [x, np.zeros(int(0.8 * sr), dtype='float32')]
        j = os.path.join(jd, f'{k}.wav'); sf.write(j, np.concatenate(parts[:-1]), sr0)
        key[k] = {'wav': j, 'lines': L10['judge_text'][:len(fs)]}
json.dump(key, open(out, 'w'), indent=1, ensure_ascii=False)
print(out, len(key), 'entries:', ', '.join(key))
