import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/tools')
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality/tools')
import numpy as np, qgate as Q
from sheet import SRC
REG={'whole_head':(590,75,1025,470),'face':(682,207,919,433),'crown_visor':(640,75,960,235),'hairL':(585,235,700,440),'hairR':(900,235,1028,440),'eyes':(695,236,905,306),'chin_neck':(735,380,865,470)}
keys=sys.argv[1].split(',')
print('frac of ink edges with 10-90 width <0.9 px (aliased) / >2.0 px (soft), %')
print(f"{'region':12s}"+''.join(f'{k:>16s}' for k in keys))
for r,b in REG.items():
    row=[]
    for k in keys:
        w,l,n=Q.ink_edges(Q.load_rgb(SRC[k]),box=b,exclude_wedge=False)
        row.append(f'{100*np.mean(w<0.9):5.1f}/{100*np.mean(w>2.0):5.1f} n{len(w):4d}')
    print(f'{r:12s}'+''.join(f'{s:>16s}' for s in row))
