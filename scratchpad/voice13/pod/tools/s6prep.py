"""Stage 6 inputs: cands_pod.json (gate 1: files + partners per voice), phon_in.json (texts), align jobs (packed lines of every
voice, D's P bank picks before conversion, P_flat's lines), with 20 check lines (2 per voice for 10 voices)."""
import json, os, sys, glob, random
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
VARS = ['S0_P'] + [f'{c}_{d}' for c in ('C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7') for d in 'GPB']
PART = {'S0': ['P345', 'P301'], 'C1': ['P345', 'P294'], 'C2': ['P227', 'P294'], 'C3': ['P345', 'P294', 'P227'], 'C4': ['P345', 'P294', 'P227'],
        'C5': ['P345', 'P294', 'P227'], 'C6': ['P227', 'P294'], 'C7': ['P345', 'P294', 'P227']}
cands = {v: {'files': [f'{V13}/build/{v}/l{i}.wav' for i in range(10)], 'partners': PART[v.split('_')[0]]} for v in VARS if os.path.exists(f'{V13}/build/{v}/l9.wav')}
json.dump(cands, open(f'{V13}/res/cands_pod.json', 'w'), indent=1)
texts = {f'line{i}': LINES[i] for i in range(10)}; texts.update({f'neutral{i}': NEUTRAL[i] for i in range(10)})
texts.update({f'bank{b}': t for b, (_, t) in BANK13.items()})
json.dump(texts, open(f'{V13}/res/phon_in.json', 'w'), indent=1, ensure_ascii=False)
rng = random.Random(1313); chk = set()
for v in rng.sample(sorted(cands), min(10, len(cands))):
    for i in rng.sample(range(10), 2): chk.add((v, i))
jobs = []
for v in cands:
    for i in range(10):
        jobs.append({'wav': f'{V13}/build/{v}/l{i}.wav', 'file': f'l{i}.wav', 'key': f'neutral{i}' if v.startswith('S0') else f'line{i}',
                     'text': NEUTRAL[i] if v.startswith('S0') else LINES[i], 'out': f'{V13}/timing/{v}/l{i}.phon.json', 'check': (v, i) in chk})
P = json.load(open(f'{BANK}/D/picks.json'))['picks']
for b in BANK13:
    pk = P.get(f'P/bank/b{b:02d}', {}).get('pick')
    if pk: jobs.append({'wav': f'{V13}/{pk}', 'file': os.path.basename(pk), 'key': f'bank{b}', 'text': BANK13[b][1], 'out': f'{V13}/timing/D_P_bank/b{b:02d}.phon.json'})
for i in range(10):
    jobs.append({'wav': f'{V12}/build_gruff/P_flat/l{i}.wav', 'file': f'l{i}.wav', 'key': f'line{i}', 'text': LINES[i], 'out': f'{V13}/timing/P_flat/l{i}.phon.json'})
json.dump(jobs, open(f'{V13}/jobs/align.json', 'w'), indent=1, ensure_ascii=False)
print('cands', len(cands), 'align jobs', len(jobs), 'check lines', sum(j.get('check', False) for j in jobs))
