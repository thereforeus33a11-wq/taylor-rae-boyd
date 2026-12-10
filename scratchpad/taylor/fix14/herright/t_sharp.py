import sys; sys.path.insert(0,'tools')
from sharpen import *
B=load('w/s1_B.png')
R=boxmask([(630,980,760,1300)])
o=resharpen(B,R)
save(o,'w/t_sharp.png')
