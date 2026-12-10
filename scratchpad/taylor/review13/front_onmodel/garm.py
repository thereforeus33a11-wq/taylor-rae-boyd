import numpy as np, cv2
from PIL import Image
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/front/'
c=np.array(Image.open(F+'clothed_v13.png')).astype(int)
b=np.array(Image.open(F+'bare_v13.png')).astype(int)
R,G,B=c[...,0],c[...,1],c[...,2]
hsv=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
white=(S<40)&(V>150)&(B>=R-8)  # shirt white / grey shade
red=(R>110)&(G<80)&(B<90)&(R>G+60)
denim=(B>R+15)&(B>G)&(V<200)&(S>40)
cuff=(B>R+8)&(V>=150)&(S>=15)
garm=white|red|denim|cuff
# restrict to garment area bounding (exclude background which is grey ~ (200,200,200)?)
bg=c[5,5]; print('bg',bg)
isbg=(np.abs(c-bg).max(2)<10)
garm&=~isbg
garm=garm.astype(np.uint8)
garm=cv2.morphologyEx(garm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
garm=cv2.morphologyEx(garm,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,cen=cv2.connectedComponentsWithStats(garm)
keep=np.zeros_like(garm)
for i in range(1,n):
    if st[i,4]>800: keep[lab==i]=1
cv2.imwrite('garm_mask.png',keep*255)
cnt,_=cv2.findContours(keep,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
ov=b.astype(np.uint8).copy()
cv2.drawContours(ov,cnt,-1,(0,255,0),1)
Image.fromarray(ov).save('bare_garm_overlay.png')
ov2=c.astype(np.uint8).copy()
cv2.drawContours(ov2,cnt,-1,(0,255,0),1)
Image.fromarray(ov2).save('clothed_garm_overlay.png')
