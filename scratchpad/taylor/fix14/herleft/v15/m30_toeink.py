"""master step 30: restore the near-foot toe outline weight after the m13 smoothing (bare only; clothed toes unchanged vs v14a)"""
from common import *
from m29_handink import grow_ink
b=load('w/m29_b.png')
save(grow_ink(b,box(652,2340,780,2394),target_half=1.9,gmax=0.75),'w/m30_b.png')
