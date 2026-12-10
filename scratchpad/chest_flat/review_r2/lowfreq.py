import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
box=(640,600,1040,860)
def L(p):
    x=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    return 0.299*x[...,0]+0.587*x[...,1]+0.114*x[...,2]
outs=[]
for p in [O+'clothed_front.png',F+'clothed_front.png']:
    l=L(p)[box[1]:box[3],box[0]:box[2]]
    tee=(l<70).astype(np.uint8)
    tee=cv2.erode(tee,np.ones((5,5),np.uint8))
    # weighted blur ignoring non-tee
    k=21
    num=cv2.GaussianBlur(l*tee,(0,0),k); den=cv2.GaussianBlur(tee.astype(np.float32),(0,0),k)
    lf=np.where(tee>0,num/np.maximum(den,1e-3),0)
    print(p.split('/')[-3], 'tee lum stats', l[tee>0].mean())
    vis=np.clip((lf-10)*12,0,255).astype(np.uint8)
    vis=cv2.applyColorMap(vis,cv2.COLORMAP_JET); vis[tee==0]=0
    outs.append(vis)
    # print row profile of lf along certain rows, cols
    for y in [660,700,740,780,800]:
        r=y-box[1]
        vals=[f'{lf[r,x-box[0]]:.0f}' if tee[r,x-box[0]] else '.' for x in range(680,1020,20)]
        print(y,' '.join(vals))
im=np.concatenate([outs[0],np.zeros((outs[0].shape[0],10,3),np.uint8),outs[1]],1)
cv2.imwrite('front_lowfreq.png',cv2.resize(im,None,fx=1.2,fy=1.2))
