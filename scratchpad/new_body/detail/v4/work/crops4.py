import sys; sys.path.insert(0,'.')
from view import crop
from PIL import Image
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/crops/'
J=[('fix1_forearmL_4x',['T5','T7','T8'],(470,1030,610,1170),4),('fix1_forearmL_8x',['T7','T8'],(540,1080,580,1115),8),
   ('fix1_handL_2x',['T5','T7','T8'],(120,1240,360,1450),2),('fix1_handR_2x',['T5','T7','T8'],(1480,1160,1780,1420),2),
   ('fix1_handR_4x',['T7','T8'],(1600,1340,1680,1410),4),
   ('fix2_crookL_6x',['T7','T8'],(565,925,615,985),6),('fix2_crookR_6x',['T7','T8'],(1305,940,1355,1000),6),
   ('fix2_crooks_2x',['T7','T8'],(540,900,640,1000),2),
   ('fix3_neck_3x',['T7','T8'],(880,515,1020,590),3),('fix3_neck_6x',['T7','T8'],(895,525,960,580),6),
   ('fix4_cheek_8x',['T5','T7','T8'],(878,352,918,392),8),
   ('fix5_face_3x',['T7','T8'],(850,330,1070,420),3),('fix5_portrait_1x',['T7','T8'],(780,200,1160,520),1),
   ('fix6_elbowL_2x',['T7','T8'],(520,880,660,1000),2),('fix6_elbowR_2x',['T7','T8'],(1290,880,1420,1000),2),
   ('fix6_handL_2x',['T7','T8'],(130,1270,350,1450),2),('fix6_handR_2x',['T7','T8'],(1580,1270,1790,1420),2),
   ('fix7_flickE2_8x',['T7b','T8b','T8'],(870,320,910,350),8),('fix7_flickE2_14x',['T7b','T8b'],(876,326,898,346),14),
   ('fix7_eyesE2_4x',['T7b','T8b'],(856,292,1072,376),4),
   ('fix8_belly_1x',['T7','T8'],(690,1030,1230,1195),1),('fix8_flankR_3x',['T7','T8'],(1120,1060,1230,1180),3),
   ('fix8_flankL_3x',['T7','T8'],(690,1040,800,1180),3)]
for n,names,(x0,y0,x1,y1),s in J: crop(names,x0,y0,x1,y1,s,C+n+'.png')
# full figure 1x (downscaled to 900 high) side by side, and a 1x torso
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
ims=[Image.open(D+p).convert('RGB') for p in ('detail/v3/T7_E1.png','detail/v4/T8_E1.png','detail/v4/T8_E2.png')]
sm=[i.resize((600,900),Image.LANCZOS) for i in ims]
S=Image.new('RGB',(1812,900),(255,255,255))
for k,i in enumerate(sm): S.paste(i,(k*606,0))
S.save(C+'full_T7E1_T8E1_T8E2.png')
crop(['T7','T8'],100,180,1820,1470,1,C+'upper_1x.png',Image.NEAREST)
