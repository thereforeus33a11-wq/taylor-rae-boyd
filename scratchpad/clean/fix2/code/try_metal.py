import sys, json; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from fix_metal import *
fin = rd(FIN.format('E2_MB')); m2 = rd(M2.format('E2_MB'))
NAV = items(['navel ring (T2)', 'navel ring bead (T2)', 'navel top ball (T2)'])
CUF = items(['cuff side spike L (A1)', 'cuff cone stud 1 (A1)', 'cuff dome (A1)', 'cuff cone stud 2 (A1)', 'cuff side spike R (A1)'])
nb = (880, 1040, 1010, 1172)
o, A, inf = fix_group(m2, fin, nb, NAV, 150, -1, est={'navel ring (T2)':'level','navel ring bead (T2)':'grad','navel top ball (T2)':'grad'}, refill=9, gain=False, protect=[(928,1060,964,1114)])
for i in inf: print(i)
p = m2.copy(); p[2*nb[1]:2*nb[3], 2*nb[0]:2*nb[2]] = o
cb = (290, 1140, 480, 1280)
o, A, inf = fix_group(p, fin, cb, CUF, 85, 1, est='level', refill=0)
for i in inf: print(i)
p[2*cb[1]:2*cb[3], 2*cb[0]:2*cb[2]] = o
wr(FX + '/work/try_metal_2x.png', p)
