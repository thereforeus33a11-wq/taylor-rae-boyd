import sys; sys.path.insert(0, '.')
from common import *
from s_cel import cel_stage
OUT = cel_stage(A)
save(OUT, 'work/cel_try.png')
