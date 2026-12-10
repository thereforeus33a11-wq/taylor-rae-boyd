# s20 (bare): grey pixels left in the hair lock beside her right nape (the clothed image has cream hair there)
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s19')
m=box(958,415,976,456)&(sat(B)<16)&(lum(B)>150)&(sat(C)>20)&(lum(C)>200)
m=dil(m,1)&box(958,415,976,456)&(np.abs(C-B).max(2)>4)&(lum(C)>150)
B[m]=C[m]; print('px',int(m.sum()))
stage_save('s20',C,B)
