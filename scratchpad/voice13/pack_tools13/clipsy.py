"""Supplementary judge clips under fresh random codes (round-13 pack youth screen of the unjudged gruff and blend deliveries). Usage: clipsx.py METER.jsonl SUBJECT=WAV [...]
Refuses any wav whose exact sha256 has no row in METER.jsonl (the local meter run) or reads p_child_max > 0.30 or age < 18.
Writes judge13/clips/<code>.wav, judge13/unblind_y.json (never read by the judge script) and judge13/plan_y.json."""
import json, sys, os, shutil, secrets, hashlib
D = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/screen13b'
os.makedirs(D + '/clips', exist_ok=True)
M = {}
for l in open(sys.argv[1]):
    if l.strip():
        j = json.loads(l); d = j.get('dnn') or {}; M[j['sha256']] = (d.get('dnn_p_child_max'), d.get('dnn_age_years'), j.get('exclude_candidate'))
key = {}
for a in sys.argv[2:]:
    subj, wav = a.split('=', 1)
    sha = hashlib.sha256(open(wav, 'rb').read()).hexdigest()
    pc, age, ex = M.get(sha, (None, None, None))
    if pc is None or pc > 0.30 or (age or 0) < 18 or ex:
        print('REFUSED', subj, pc, age, ex); continue
    c = 'y' + secrets.token_hex(3)
    shutil.copyfile(wav, f'{D}/clips/{c}.wav')
    key[c] = {'subject': subj, 'src': wav, 'sha256': sha, 'meter_p_child_max': pc, 'meter_age': age}
    print(c, 'registered')
json.dump(key, open(D + '/unblind_y.json', 'w'), indent=1)
jobs = [{'clip': c, 'wav': f'{D}/clips/{c}.wav'} for c in sorted(key)]
json.dump({'seed': 1306, 'jobs': jobs}, open(D + '/plan_y.json', 'w'), indent=1)
print(len(jobs), 'clips ->', 3 * len(jobs), 'calls')
