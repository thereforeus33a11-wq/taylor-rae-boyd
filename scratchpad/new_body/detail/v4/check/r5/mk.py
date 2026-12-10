import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/check')
from crop import *
R4a=L('detail/v4/r5/prev/T8_E1_round4.png')
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/check/r5/'
I=[T5,T7a,R4a,T8a]
crop(O+'arms_1x.png',100,1850,800,1480,1,[T7a,T8a],Image.LANCZOS)
crop(O+'elbL_2x.png',500,650,860,1010,2,I)
crop(O+'elbR_2x.png',1260,1410,860,1010,2,I)
crop(O+'handL_2x.png',120,350,1260,1450,2,I)
crop(O+'handR_2x.png',1570,1800,1260,1420,2,I)
crop(O+'elbR_4x.png',1290,1380,885,990,4,[T5,R4a,T8a])
crop(O+'elbL_4x.png',520,610,880,985,4,[T5,R4a,T8a])
crop(O+'knuR_4x.png',1595,1740,1285,1345,4,[R4a,T8a])
crop(O+'knuL_4x.png',190,320,1280,1350,4,[R4a,T8a])
crop(O+'elbR_8x.png',1300,1365,900,965,8,[R4a,T8a])
crop(O+'tipR_8x.png',1735,1790,1325,1400,8,[R4a,T8a])
crop(O+'tipL_8x.png',280,330,1365,1415,8,[R4a,T8a])
crop(O+'knuR_8x.png',1640,1735,1285,1340,8,[R4a,T8a])
