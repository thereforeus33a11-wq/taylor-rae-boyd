import sys, numpy as np
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools')
import deflib as dl
for kind in ('bare','clothed'):
    b=dl.load_rgb(T+f'/fix14/back/{kind}_v14.png'); fm=dl.figure_masks(b)
    print(kind)
    for y in range(1150,1252,4):
        s=''
        for x in range(640,1012,4):
            if fm['tan'][y,x]: s+='T'
            elif fm['skin'][y,x]: s+='.'
            else: s+=' '
        print(y,s)
