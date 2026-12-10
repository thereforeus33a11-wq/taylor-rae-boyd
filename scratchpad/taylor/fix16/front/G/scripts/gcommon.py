"""gcommon.py - shared paths for G (fix round 2 on F). No image model is used anywhere.
G re-runs F's pipeline in memory (F/scripts, unchanged) with a few patched steps, then
post-processes. It writes only in fix16/front/G and fix16/front/."""
import os
import sys

FS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/F/scripts'
if FS not in sys.path:
    sys.path.insert(0, FS)
from common import *  # noqa  (load, save, luma, mask, CROP, AXIS, V14B, V14C, FRONT, BDIR, WORK)

G = os.path.join(FRONT, 'G')
GW = os.path.join(G, 'work')
GL = os.path.join(G, 'look')
for _d in (GW, GL):
    os.makedirs(_d, exist_ok=True)
