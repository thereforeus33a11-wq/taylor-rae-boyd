import sys; sys.path.insert(0, '.')
from common import *
from s_belly import belly_stage, restore_tattoos
log = {}
O = belly_stage(A, log)
O = restore_tattoos(O, A)
prot = metal | objects | outline
O[prot] = A[prot]
save(O, 'work/belly_try.png')
