import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
V=sys.argv[1] if len(sys.argv)>1 else 'E2_MB'; tag=sys.argv[2] if len(sys.argv)>2 else 'n'
f=cv2.imread(FIN.format(V)); p1=cv2.imread(FX+f'/prev_masters/final_{V}_1x.png'); n1=cv2.imread(CL+f'/master_1x/final_{V}_1x.png'); n2=cv2.imread(CL+f'/master_2x/final_{V}_2x.png')
def sh(box,z,out,two=False):
    x0,y0,x1,y1=box; W=(x1-x0)*z; H=(y1-y0)*z
    ims=[f[y0:y1,x0:x1],p1[y0:y1,x0:x1],n1[y0:y1,x0:x1]]
    ims=[cv2.resize(i,(W,H),interpolation=cv2.INTER_NEAREST if z>1 else cv2.INTER_AREA) for i in ims]
    if two: ims.append(cv2.resize(n2[2*y0:2*y1,2*x0:2*x1],(W,H),interpolation=cv2.INTER_NEAREST if z>=2 else cv2.INTER_AREA))
    sep=np.full((H,4,3),(255,0,255),np.uint8); row=[]
    for i in ims: row+= [i,sep]
    cv2.imwrite(FX+f'/look/{tag}_{out}.png',np.hstack(row[:-1]))
sh((560,120,1360,1500),1,'x1_upper')
sh((820,230,1100,540),2,'x2_face')
sh((880,360,1070,530),4,'x4_nose_mouth_choker',True)
sh((1015,265,1065,300),8,'x8_brow',True)
sh((830,395,1080,470),4,'x4_ears',True)
sh((300,1140,480,1280),3,'x3_cuffL',True)
sh((1440,1150,1580,1270),3,'x3_cuffR',True)
sh((880,1050,1010,1270),3,'x3_navel_buckle',True)
sh((1480,1150,1800,1420),2,'x2_rhand')
sh((550,2550,1350,2900),1,'x1_boots')
sh((700,120,1000,330),2,'x2_hair')
