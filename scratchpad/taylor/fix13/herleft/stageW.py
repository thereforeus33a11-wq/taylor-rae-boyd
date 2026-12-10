import sys; sys.path.insert(0,'tools')
from lib import *
C=load('w/C1a.png'); G=load('w/Gm2.png')
gc=cv2.cvtColor(np.clip(C,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
gg=cv2.cvtColor(np.clip(G,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
fl=dis.calc(gc,gg,None)
garm=np.zeros((H,W),bool)
for k in ['visor','shirt','shorts','glove','ff']: garm|=mask(k)>0.1
garm|=np.array(Image.open('m/shorts_full.png'))>127
garm=cv2.dilate(garm.astype(np.uint8),np.ones((11,11),np.uint8)).astype(bool)
gx=cv2.Sobel(gc.astype(np.float32),cv2.CV_32F,1,0); gy=cv2.Sobel(gc.astype(np.float32),cv2.CV_32F,0,1)
mag=np.sqrt(gx**2+gy**2)
conf=((mag>60)&~garm).astype(np.float32)
# also exclude the regions I repaired by hand in G (mons, hand) from driving the flow
conf[1040:1330,640:1000]=0
mag_f=np.linalg.norm(fl,axis=-1); conf[mag_f>6]=0
s=14
num=np.stack([cv2.GaussianBlur(fl[...,i]*conf,(0,0),s) for i in range(2)],-1)
den=cv2.GaussianBlur(conf,(0,0),s)[...,None]
# wider fallback for areas with no support
num2=np.stack([cv2.GaussianBlur(fl[...,i]*conf,(0,0),45) for i in range(2)],-1); den2=cv2.GaussianBlur(conf,(0,0),45)[...,None]
f1=num/np.maximum(den,1e-4); f2=num2/np.maximum(den2,1e-4)
a=np.clip(den/0.15,0,1)
flow=f1*a+f2*(1-a)
flow=np.clip(flow,-4,4)
np.save('w/warpflow.npy',flow.astype(np.float32))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
Gw=cv2.remap(G,xx+flow[...,0],yy+flow[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
save(Gw,'w/Gw.png')
print('flow stats',np.abs(flow).max(),np.percentile(np.linalg.norm(flow,axis=-1),[50,90,99]))
# residual check
gw=cv2.cvtColor(np.clip(Gw,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
fl2=dis.calc(gc,gw,None); m=(mag>60)&~garm
for (y0,y1) in [(60,300),(300,500),(500,800),(800,1050),(1350,1700),(1700,2050),(2050,2420)]:
    mm=m.copy(); mm[:y0]=0; mm[y1:]=0; v=fl2[mm]
    print(y0,y1,'p90 before %.2f after %.2f'%(np.percentile(np.linalg.norm(fl[mm],axis=1),90),np.percentile(np.linalg.norm(v,axis=1),90)))
