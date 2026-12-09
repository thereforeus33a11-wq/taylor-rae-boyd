"""voice12 JUDGE: assemble JUDGE.json from summary.json (+ spend, method, pod, picks text in picks12.json). Neutral names only."""
import json, re, datetime, os
import os, sys
S = os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')
J = f'{S}/voice12/judge'
sm = json.load(open(f'{J}/summary.json'))
extra = json.load(open(f'{J}/picks12.json'))
spend = sum(json.loads(l)['usd'] for l in open(f'{J}/venice_out.json.spend.log') if l.strip())
ncalls = sum(1 for l in open(f'{J}/venice_out.json.spend.log') if l.strip())
d = {'stage': 'voice12 JUDGE (blind, round-11 method)',
     'written_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
     'verdict': extra['verdict'], 'picks': extra['picks'], 'eligible': sm['eligible'],
     'ranked_new_variants': sm['ranked_all_new'], 'ranked_with_anchors': sm['ranked_with_anchors'],
     'per_judge_pattern': extra.get('per_judge_pattern'),
     'rules': sm['rules'], 'voices': {}, 'anchor_her_clip': sm['anchors']['her']}
for v, x in sm['voices'].items():
    x = dict(x)
    x['listen'] = extra['listen'].get(v)
    d['voices'][v] = x
d['method'] = extra['method']
d['spend'] = {'venice_this_stage_usd': round(spend, 4), 'calls_billed': ncalls, 'cap_this_stage_usd': 2.4,
              'balance_before_usd': extra['balance_before'], 'balance_after_usd': extra['balance_after'],
              'round12_builders_usd': extra['builders_usd'], 'round12_total_usd': round(spend + extra['builders_usd'], 4), 'round_cap_usd': 3.0}
d['pod'] = extra['pod']
txt = json.dumps(d, indent=1)
for a, b in (('gemini-3-5-flash', 'judge 1'), ('gemini-4-neon', 'judge 2'), ('gemini-3-1-pro-preview', 'judge 3'),
             ('ecapa', 'idcheck1'), ('wavlm', 'idcheck2'), ('ECAPA', 'ID check 1'), ('WavLM', 'ID check 2'),
             ('Whisper large-v3', 'speech recogniser'), ('Whisper', 'speech recogniser')):
    txt = txt.replace(a, b)
assert not re.search(r'gemini|ecapa|wavlm|whisper|speechbrain|wav2vec|audeering|chatterbox|voxcpm|seed-vc|openvoice|zonos', txt, re.I), \
    re.search(r'gemini|ecapa|wavlm|whisper|speechbrain|wav2vec|audeering|chatterbox|voxcpm|seed-vc|openvoice|zonos', txt, re.I).group(0)
open(f'{J}/JUDGE.json', 'w').write(txt)
print('JUDGE.json', len(txt), 'spend', round(spend, 4), 'calls', ncalls)
