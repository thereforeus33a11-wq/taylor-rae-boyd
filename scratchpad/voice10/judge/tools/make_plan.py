"""Write a phase plan for judge_venice.py from the unblind key (the judge script itself never reads the key).
Usage: python make_plan.py A|B|C"""
import json, sys
J = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/judge'
key = json.load(open(f'{J}/unblind.json'))
TXT = json.load(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/lines10_him.json'))['judge_text']
ph = sys.argv[1]
jobs = []
for c in sorted(key):
    s = key[c]['subject']; v, part = s.split('|')
    anc = v.startswith('anchor_')
    w = f'{J}/clips/{c}.wav'
    if ph == 'A' and ((not anc and part in ('h1', 'h2')) or anc):
        jobs.append({'clip': c, 'wav': w, 'set': 'voice'})
    if ph == 'B' and ((not anc and part == 'full') or v in ('anchor_her', 'anchor_taylorA_r9')):
        jobs.append({'clip': c, 'wav': w, 'set': 'accent'})
    if ph == 'C' and not anc and part == 'full':
        jobs.append({'clip': c, 'wav': w, 'set': 'perf', 'texts': TXT})
json.dump({'seed': {'A': 51, 'B': 52, 'C': 53}[ph], 'jobs': jobs}, open(f'{J}/plan{ph}.json', 'w'), indent=1)
print(ph, len(jobs), 'clips ->', 3 * len(jobs), 'calls')
