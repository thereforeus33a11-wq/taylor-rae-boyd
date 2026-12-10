"""voice12 BUILD_GRUFF shared bits (pod side). Base = round-11 MX8 (her 0.5 / p345 0.25 / p301 0.25 mix through the
voice-conversion engine; refs t50_a130 = conversion output + WORLD +3.12 st, formants x1.00).
This stage renders his 10 lines with speech engine 2's CONTROLLABLE clone: text = '(NOTE)' + line, reference_wav = one
of our mixed references (never her raw clip, never prompt continuation, so the note is never spoken).
Reference sets:
  a130   = MX8's refs unchanged
  a130s6 = MX8's refs + zero-phase high shelf +6 dB (raised cosine 3->6 kHz): fights the conversion step's dull top end
  t50s6  = the conversion output WITHOUT the WORLD +3.12 st step (lighter processing) + the same shelf
Everything written goes under /workspace/taylor/voice12/build_gruff."""
import os, sys
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import *

G = f'{V12}/build_gruff'
REFSETS = {'a130': f'{MX_RB}/t50_a130', 'a130s6': f'{G}/refs/a130s6', 't50s6': f'{G}/refs/t50s6'}
NOTE = dict(NOTES)
NOTE.update({'GS': 'low, rough, a little hoarse, unhurried Southern drawl',
             'BS': 'low and a little rough, a smooth, deliberate Southern drawl',
             'PL': 'low, smooth, honeyed, deliberate, a performed Southern drawl, playful'})


def gref(rs, i):
    rid = PERF_G[DRIVE[i]]
    return f'{REFSETS[rs]}/{rid}.wav', rid


def gseed(vid, i, k):
    return 100000 + 1000 * (500 + sum(map(ord, vid)) % 97) + 10 * i + k
