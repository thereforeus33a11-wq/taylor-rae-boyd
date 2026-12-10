"""Add judge clips under random codes. Usage: clips13.py SUBJECT=WAV [...]   (SUBJECT like 'C4_P|h1'). Copies to judge/clips/<code>.wav,
records the key in judge/unblind.json (the judge script never reads it). Refuses a wav without a local meter row <= 0.30 in judge/meter/*.jsonl."""
import json, sys, os, glob, shutil, secrets, hashlib
J = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/judge'
K = f'{J}/unblind.json'; key = json.load(open(K)) if os.path.exists(K) else {}
M = {}
for f in glob.glob(f'{J}/meter/*.jsonl'):
    for l in open(f):
        if l.strip():
            j = json.loads(l); d = j.get('dnn') or {}; M[j['sha256']] = (d.get('dnn_p_child_max'), d.get('dnn_age_years'))
for a in sys.argv[1:]:
    subj, wav = a.split('=', 1)
    if any(v['subject'] == subj for v in key.values()): print('exists', subj); continue
    sha = hashlib.sha256(open(wav, 'rb').read()).hexdigest()
    pc, age = M.get(sha, (None, None))
    if pc is None or pc > 0.30 or (age or 99) < 18: print('REFUSED (no meter row or flagged)', subj, pc, age); continue
    c = 'v' + secrets.token_hex(3)
    shutil.copyfile(wav, f'{J}/clips/{c}.wav'); key[c] = {'subject': subj, 'src': wav, 'sha256': sha, 'meter_p_child_max': pc, 'meter_age': age}
    print(c, subj)
json.dump(key, open(K, 'w'), indent=1)
