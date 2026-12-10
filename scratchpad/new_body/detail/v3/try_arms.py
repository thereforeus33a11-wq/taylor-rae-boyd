import sys; sys.path.insert(0, '.')
from common import *
from s_cel import cel_stage
from s_arms import *
log = {}
O = cel_stage(A)
O = dash_stage(O, log); O = crook_stage(O, log); O = neck_stage(O, log); O = crease_stage(O, log); O = arm_freckles(O, log); O = flush_lift(O, log)
print(log)
save(O, 'work/arms_try.png')
