"""voice11 JUDGE: the candidate list (local per-line files the user would hear, and the same files on the pod).
partners = partner voices blended into the variant (gate 1 bounds apply to them too)."""
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
W = '/workspace/taylor'
L01 = [f'l{i:02d}.wav' for i in range(1, 11)]
L0 = [f'l{i}.wav' for i in range(10)]
C = {}
C['r10_A'] = dict(local=f'{S}/voice10/build_blend/blend_vox50f', pod=f'{W}/voice10/build_blend/pack/Vum50f5lo', names=L0, partners=['p345'],
                  origin='round 10 A (baseline): her performance re-voiced, identity half her / half p345, formants +5%')
C['r10_C'] = dict(local=f'{S}/voice10/build_shift/shift_post7f86', pod=f'{W}/voice10/build_shift/pack/shift_post7f86', names=L01, partners=[],
                  origin='round 10 C (baseline): her voice alone, -7 st, formants -14%')
for v in ('lhC2_q3f97', 'lhC3_q3f97', 'lhC_q3f94'):
    C[v] = dict(local=f'{S}/voice11/build_lowher/{v}', pod=f'{W}/voice11/build_lowher/pack/{v}', names=L01, partners=[], origin='round 11 lowher (kept)')
for v in ('lhC_q2f94', 'lhC4_q3f97'):
    C[v] = dict(local=f'{S}/voice11/build_lowher/dropped/{v}', pod=f'{W}/voice11/build_lowher/pack/{v}', names=L01, partners=[],
                origin='round 11 lowher (measured-pass, dropped by builder screen)')
C['lhC2_q2f97'] = dict(local=f'{S}/voice11/judge/cands/lhC2_q2f97', pod=f'{W}/voice11/build_lowher/pack/lhC2_q2f97', names=L01, partners=[],
                       origin='round 11 lowher (measured-pass, dropped: two lines above 165 Hz; pod only, downloaded)')
for v in ('MX6', 'MX7', 'MX8'):
    C[v] = dict(local=f'{S}/voice11/build_mix/{v}', pod=f'{W}/voice11/build_mix/pack/{v}', names=L0, partners=['p345', 'p301'], origin='round 11 mix (kept)')
for v in ('MX2', 'MX3'):
    C[v] = dict(local=f'{S}/voice11/build_mix/cand/pack/{v}', pod=f'{W}/voice11/build_mix/pack/{v}', names=L0, partners=['p345', 'p301'],
                origin='round 11 mix (measured-pass, not kept by builder)')
ANCHOR_HER = f'{S}/voice8/lineup/Voice_02.mp3'
