import sys; sys.path.insert(0,'tools')
from lib import *
x0,y0=660,1000
Hd=load('w/hand_seedream-v5-pro-edit__0.png'); h,w=Hd.shape[:2]
L=lum(Hd); dark=(L<95).astype(np.uint8)
sealed=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
ff=np.where(sealed>0,0,255).astype(np.uint8)
outside=np.zeros((h,w),bool)
for s in [(20,150),(190,150),(110,322),(30,250),(200,300),(160,300),(185,240)]:
    f2=ff.copy(); m2=np.zeros((h+2,w+2),np.uint8)
    if ff[s[1],s[0]]==0: print('blocked',s); continue
    cv2.floodFill(f2,m2,s,128,flags=4); outside|=(f2==128)
inside=~outside
# keep only the component touching the top edge in the forearm (x 70-135)
n,lab=cv2.connectedComponents(inside.astype(np.uint8),connectivity=4)
top=np.unique(lab[0,70:136]); top=top[top>0]
hand=np.isin(lab,top)
print('hand px',hand.sum())
full=np.zeros((H,W),bool); full[y0:y0+h,x0:x0+w]=hand
np.save('w/hand_mask.npy',full)
vis=Hd.copy(); vis[hand]=vis[hand]*0.5+np.array([0,255,0])*0.5; save(cv2.resize(vis,(w*2,h*2),interpolation=cv2.INTER_NEAREST),'v/hand_mask.png')
