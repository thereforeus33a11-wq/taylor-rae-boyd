import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
box=(600,600,1060,880)
outs=[]
for p in [f'{S}/venice_help/turnaround/final/clothed_front.png',f'{S}/chest_flat/final/clothed_front.png']:
    a=np.asarray(Image.open(p).convert('L').crop(box)).astype(np.float32)
    m=(a<45).astype(np.float32)
    k=(15,15)
    num=cv2.GaussianBlur(a*m,(0,0),8); den=cv2.GaussianBlur(m,(0,0),8)
    lf=np.where(den>0.3,num/np.maximum(den,1e-3),np.nan)
    v=np.nan_to_num((lf-10)*8,nan=255); v=np.clip(v,0,255).astype(np.uint8)
    outs.append(v)
c=np.full((outs[0].shape[0],outs[0].shape[1]*2+10),255,np.uint8); c[:,:outs[0].shape[1]]=outs[0]; c[:,outs[0].shape[1]+10:]=outs[1]
Image.fromarray(c).save('front_lowfreq.png')
