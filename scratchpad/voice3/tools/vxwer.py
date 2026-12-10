"""Add per-line WERs for the VoxCPM2 auditions (Whisper large-v3 run on the pod) into unblind.json."""
import json, re, sys
V3 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice3'
sys.path.insert(0, f'{V3}/pod')
from wern import wer_of
exec(open(f'{V3}/pod/common.py').read().split('def texts')[0].replace(
    "LJ = json.load(open(f'{ACC}/lines.json'))", f"LJ = json.load(open('{V3}/pod/lines.json'))"))
asr = json.load(open(f'{V3}/bake/asr_vx/asr.json'))
unb = json.load(open(f'{V3}/unblind.json'))
for b, u in unb.items():
    if not u['audition'].startswith('B_vx'): continue
    tx = SAY if u['text_kind'] == 'say' else LINES
    w = [round(min(wer_of(LINES[i], asr[f"{u['audition']}_l{i}"]), wer_of(tx[i], asr[f"{u['audition']}_l{i}"])), 3)
         for i in range(7)]
    u['line_wers'] = w[1:] if 'restyle' not in u['audition'] else w
    if 'restyle' in u['audition']: u['l0_wer'] = w[0]
    print(b, u['audition'], w)
json.dump(unb, open(f'{V3}/unblind.json', 'w'), indent=1, ensure_ascii=False)
