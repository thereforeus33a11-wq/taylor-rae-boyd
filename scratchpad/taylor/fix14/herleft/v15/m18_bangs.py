from common import *
import cv2
im=load('w/m17_b.png').astype(float)
x0,y0,x1,y1=712,104,766,190
sub=im[y0:y1,x0:x1].copy()
L=sub@np.array([.299,.587,.114])
bg=(np.abs(sub-201).max(-1)<5)
RB=sub[...,0]-sub[...,2]
near=cv2.dilate(((bg)|(L<60)).astype(np.uint8),np.ones((5,5)))>0
white=(L>236)
w=np.clip((62-RB)/36,0,1)*((L>65)&(L<218)&~near)
# soften mask edge
w=cv2.GaussianBlur(w.astype(np.float32),(0,0),0.6)*(~near)
base=np.array([233,210,176.]); dark=np.array([118,86,60.])
t=np.clip((212-L)/(212-110),0,1.3)[...,None]
tgt=base+(dark-base)*t
# match luminance exactly
tl=tgt@np.array([.299,.587,.114])
tgt=tgt*(L/np.maximum(tl,1))[...,None]
out=sub*(1-w[...,None])+tgt*w[...,None]
# mild unsharp on strand area
m=(cv2.dilate((w>0.15).astype(np.uint8),np.ones((3,3)))>0)&~near&~white
bl=cv2.GaussianBlur(out.astype(np.float32),(0,0),1.3)
sh=np.clip(out+0.55*(out-bl),0,255)
out=np.where(m[...,None],sh,out)
im[y0:y1,x0:x1]=out
save(im,'w/m18_b.png')
