"""voice12 copy of round-11 make_plan.py. Write a plan for judge12_venice.py from the unblind key (the judge script itself never reads the key).
Usage: python make_plan.py <tag> <seed> <voice> [voice ...]   (voice 'anchor_her' = her full clip; others = h1 and h2)"""
import json, sys
import os, sys
J = os.path.join(os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)'), 'voice12', 'judge')
key = json.load(open(f'{J}/unblind.json'))
tag, seed, want = sys.argv[1], int(sys.argv[2]), set(sys.argv[3:])
jobs = []
for c in sorted(key):
    v, part = key[c]['subject'].split('|')
    if v in want and (part in ('h1', 'h2') or v.startswith('anchor_')):
        jobs.append({'clip': c, 'wav': f'{J}/clips/{c}.wav'})
json.dump({'seed': seed, 'jobs': jobs}, open(f'{J}/plan_{tag}.json', 'w'), indent=1)
print(tag, len(jobs), 'clips ->', 3 * len(jobs), 'calls')
