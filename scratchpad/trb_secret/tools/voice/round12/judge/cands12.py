"""voice12 JUDGE: the candidate list (local per-line files the user would hear, and the same files on the pod).
partners = partner voices blended into the variant (gate 1 bounds apply to them too). delivery = claimed delivery (G/P/B) or anchor."""
import os, sys
S = os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')
W = '/workspace/taylor'
L01 = [f'l{i:02d}.wav' for i in range(1, 11)]
L0 = [f'l{i}.wav' for i in range(10)]
PP = ['p345', 'p301']
C = {}
for v, d in (('nGl', 'G'), ('nG', 'G'), ('nBf', 'B'), ('nP', 'P')):
    C[v] = dict(local=f'{S}/voice12/build_nat/{v}', pod=f'{W}/voice12/build_nat/pack/{v}', names=L0, partners=PP, delivery=d,
                origin='round 12 build_nat (MX6 base)')
for v, d in (('G_noflat', 'G'), ('G_flat', 'G'), ('B_flat', 'B'), ('P_flat', 'P')):
    C[v] = dict(local=f'{S}/voice12/build_gruff/{v}', pod=f'{W}/voice12/build_gruff/{v}', names=L0, partners=PP, delivery=d,
                origin='round 12 build_gruff (MX8 base)')
C['MX6'] = dict(local=f'{S}/voice11/build_mix/MX6', pod=f'{W}/voice11/build_mix/pack/MX6', names=L0, partners=PP, delivery='anchor',
                origin='round 11 MX6 (anchor, unchanged)')
C['r10_C'] = dict(local=f'{S}/voice10/build_shift/shift_post7f86', pod=f'{W}/voice10/build_shift/pack/shift_post7f86', names=L01, partners=[],
                  delivery='anchor', origin='round 10 C (anchor, unchanged)')
ANCHOR_HER = f'{S}/voice8/lineup/Voice_02.mp3'
ANCHOR_HER_POD = f'{W}/voice11/judge/anchor/Voice_02.mp3'
