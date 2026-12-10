"""Cut the decoded Taylor_A (44.1k and 16k) into lines and halves using struct.json boundaries.
Usage: python -I v_cut.py"""
import json, soundfile as sf
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice9/verify'
st=json.load(open(f'{V}/struct.json'))
for rate in ('44k','16k'):
    x,sr=sf.read(f'{V}/work/Taylor_A_{rate}.wav')
    L=st['lines']
    for l in L:
        sf.write(f"{V}/work/cuts/A_l{l['line']:02d}_{rate}.wav", x[int(l['start_s']*sr):int(l['end_s']*sr)], sr, subtype='PCM_16')
    sf.write(f'{V}/work/cuts/A_h1_{rate}.wav', x[int(L[0]['start_s']*sr):int(L[4]['end_s']*sr)], sr, subtype='PCM_16')
    sf.write(f'{V}/work/cuts/A_h2_{rate}.wav', x[int(L[5]['start_s']*sr):int(L[9]['end_s']*sr)], sr, subtype='PCM_16')
print('ok')
