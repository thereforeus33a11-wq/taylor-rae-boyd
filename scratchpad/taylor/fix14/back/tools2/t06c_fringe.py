# t06c (bare only, clean pre-freckle stage): her-right flank x 1024-1072, y 994-1082: a 1 px fringe of warm skin-coloured
# pixels sits between the black outline and the blue-grey rim band (since v13). Repaint each as ink over the local band
# colour, with the ink coverage it already has (unmixed against the skin tone it shows).
import numpy as np, cv2
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
X=np.array(Image.open(D+'/stages2/B_t06b.png').convert('RGB')).astype(float)
l=0.299*X[...,0]+0.587*X[...,1]+0.114*X[...,2]
ink=(l<80).astype(np.uint8); band=((X[...,2]>X[...,0]+3)&(l>150))
warm=(X[...,0]>X[...,2]+25)&(l>130)
f=warm&(cv2.dilate(ink,np.ones((5,5),np.uint8))>0)&(cv2.dilate(band.astype(np.uint8),np.ones((5,5),np.uint8))>0)
box=np.zeros_like(f); box[994:1082,1024:1072]=True; f&=box
out=X.copy(); n=0
for y,x in zip(*np.nonzero(f)):
    w=X[y-4:y+5,x-4:x+5]; bm=band[y-4:y+5,x-4:x+5]; lm=l[y-4:y+5,x-4:x+5]
    if bm.sum()<3: continue
    bc=np.median(w[bm],0); ic=w.reshape(-1,3)[lm.argmin()]
    sk=np.array([246,209,182.]); lsk=0.299*sk[0]+0.587*sk[1]+0.114*sk[2]; lic=0.299*ic[0]+0.587*ic[1]+0.114*ic[2]
    a=np.clip((lsk-l[y,x])/(lsk-lic),0,1)
    out[y,x]=a*ic+(1-a)*bc; n+=1
Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8)).save(D+'/stages2/B_t06c.png')
Image.open(D+'/stages2/C_t06b.png').save(D+'/stages2/C_t06c.png')
print('repainted',n)
