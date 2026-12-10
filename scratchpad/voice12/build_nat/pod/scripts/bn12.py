"""voice12 build_nat shared settings (pod side). BASE = round-11 MX6 (her 0.5 / p345 0.25 / p301 0.25 mix through the
voice-conversion engine, WORLD +4.5 st, formants x1.02: /workspace/taylor/voice11/build_mix/refs/t50_a145f102).
This round: speech engine 2 CONTROLLABLE clone = '(NOTE)' + his line, reference_wav = the drive's MX6 ref (no prompt
continuation, so no style note is ever spoken). Deliveries G / P / B (+ P2 = P with 'low' added, P register guard).
Ref sets: r0 = MX6 refs as stored; r6 = the same refs with a +6 dB zero-phase high shelf (3 -> 6 kHz raised cosine),
to fight the 4-8 kHz roll-off the conversion step leaves (PREP finding). Everything written under voice12/build_nat."""
import os, sys
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import V12, V11, V10, LINES, DRIVE, PERF_G, MX_RB, REFS, HER_WAVS, seed_all, save_take, log_meta, wait_gpu, ref_text
BN = f'{V12}/build_nat'
NOTES12 = {'G': 'low, rough, a little hoarse, unhurried',
           'P': 'smooth, honeyed, deliberate, a performed Southern drawl, playful',
           'P2': 'low, smooth and honeyed, a deliberate, performed Southern drawl',
           'B': 'low and a little rough, smooth and deliberate delivery'}
REFSETS = {'r0': f'{MX_RB}/t50_a145f102', 'r6': f'{BN}/refs/mx6_sh6'}
CONDS = ['G_r0', 'G_r6', 'B_r0', 'B_r6', 'P_r0', 'P_r6', 'P2_r0', 'P2_r6']
SHELF = {'gain_db': 6.0, 'f_lo': 3000.0, 'f_hi': 6000.0}
F0_WIN = (120.0, 165.0)


def cond_parts(c):
    n, r = c.split('_'); return n, r


def ref_for(c, i):
    n, r = cond_parts(c); rid = PERF_G[DRIVE[i]]
    return f'{REFSETS[r]}/{rid}.wav', rid


def seed12(c, i, k, screen=False):
    return (400000 if screen else 300000) + 1000 * CONDS.index(c) + 10 * i + k


def parse_lines(s):
    if '-' in s: a, b = map(int, s.split('-')); return list(range(a, b + 1))
    return [int(x) for x in s.split(',')]
