import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3')
from common import *
import cv2
from paint import disc
from PIL import Image
B=np.array(Image.open('stage/nofix6/T8_E1.png').convert('RGB')).astype(np.float32)
L=tolab(B)[...,0]
sk=((skin_now(B)>0)&(ARM_L|ARM_R|HAND_L|HAND_R)&(L>55))
skf=sk.astype(np.uint8)
d=cv2.distanceTransform(skf,cv2.DIST_L2,5)
print('L elbow dist',d[928,566])
for y in range(915,945,3):
    print(y,[(x,round(float(d[y,x]),1),round(float(sk[y-10:y+11,x-10:x+11].mean()),2)) for x in range(1320,1346,3)])
def best(x,y,rx,ry,R):
    out=[]
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            if dx*dx+dy*dy>R*R: continue
            m=disc(x+dx,y+dy,rx,ry,0.8)
            core=m>0.5
            cov=sk[core].mean()
            out.append((cov,-(dx*dx+dy*dy),x+dx,y+dy))
    full=[o for o in out if o[0]>=0.95]
    pick=max(full,key=lambda o:o[1]) if full else max(out)
    return pick
for p in [(210,1306),(252,1304),(292,1322),(323,1339),(1612,1306),(1652,1310),(1692,1320),(1722,1333)]:
    print('knu',p,best(*p,7,6,12))
for p in [(163,1396),(218,1425),(272,1420),(318,1394),(1772,1354),(1740,1386),(1682,1399),(1612,1390)]:
    print('tip',p,best(*p,6,6,12))
