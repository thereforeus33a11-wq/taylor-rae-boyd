"""Local: blind self-screen plan. One clip per variant (lines 1-5 half, 24 kHz), copied under a random code; two judge
models per clip (the two cheaper ones). The key (code -> variant) goes to key.json, which the judge script never reads."""
import json, os, random, shutil, sys
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/build_gruff'
D = f'{B}/selfscreen'
ids = sys.argv[1:]
rng = random.Random(1208)
os.makedirs(f'{D}/clips', exist_ok=True)
key, jobs = {}, []
for v in ids:
    code = 'clip_' + ''.join(rng.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(5))
    dst = f'{D}/clips/{code}.wav'
    shutil.copyfile(f'{B}/{v}/half_1to5.wav', dst)
    key[code] = v
    jobs.append({'clip': code, 'wav': dst, 'models': ['gemini-3-5-flash', 'gemini-3-1-pro-preview']})
rng.shuffle(jobs)
json.dump({'seed': 1208, 'jobs': jobs}, open(f'{D}/plan.json', 'w'), indent=1)
json.dump(key, open(f'{D}/key.json', 'w'), indent=1)
print(len(jobs), 'jobs')
