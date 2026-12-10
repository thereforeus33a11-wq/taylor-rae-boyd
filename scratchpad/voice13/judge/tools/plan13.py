"""Plan for judge13_venice.py from the unblind key. Usage: plan13.py TAG SEED SUBJECT_PREFIX [...]  (matches subject 'X|part' with X in list)"""
import json, sys
J = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/judge'
key = json.load(open(f'{J}/unblind.json')); tag, seed, want = sys.argv[1], int(sys.argv[2]), set(sys.argv[3:])
jobs = [{'clip': c, 'wav': f'{J}/clips/{c}.wav'} for c in sorted(key) if key[c]['subject'].split('|')[0] in want]
json.dump({'seed': seed, 'jobs': jobs}, open(f'{J}/plan_{tag}.json', 'w'), indent=1); print(tag, len(jobs), 'clips ->', 3 * len(jobs), 'calls')
