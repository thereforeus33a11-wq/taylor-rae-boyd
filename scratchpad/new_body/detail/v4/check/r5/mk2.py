import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/check')
from crop import *
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/check/r5/'
crop(O+'i1_forearm_4x.png',480,600,1040,1160,4,[T5,T7a,T8a])
crop(O+'i2_ticks_6x.png',570,605,935,975,6,[T5,T7a,T8a]); crop(O+'i2_ticksR_6x.png',1312,1348,950,990,6,[T5,T7a,T8a])
crop(O+'i3_neck_3x.png',880,1020,515,570,3,[T5,T7a,T8a])
crop(O+'i5_face_1x.png',760,1180,180,520,1,[T7a,T8a,T8b],Image.LANCZOS)
crop(O+'i5_face_2x.png',840,1100,300,460,2,[T7a,T8a])
crop(O+'i47_eyeE2_8x.png',870,905,322,385,8,[T7b,T8b])
crop(O+'i8_flank_3x.png',1220,1310,1080,1170,3,[T5,T7a,T8a])
