import numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from fixes_c import reline_over
PTS_LJ=[(686.5,725),(686.5,740),(686.2,760),(682,780),(676,800),(671,820),(667,840),(662,860),(654.5,880),(645,900),(634.5,920),(620,940),(605.5,960),(594,980),(582.5,1000),(576.5,1010)]
def left_junction(C,O):
    pts=[(x+0.5,y+0.5) for x,y in PTS_LJ]
    return reline_over(C,O,pts,1,(540,700,720,1030),deep=(12,22))
