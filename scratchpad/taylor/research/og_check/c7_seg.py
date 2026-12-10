import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
im=np.asarray(Image.open(D+'9a2d88df-image.jpg').convert('RGB')).astype(np.float32)
x0,y0,x1,y1=280,1680,1660,2300
c=im[y0:y1,x0:x1]
R,G,B=c[...,0],c[...,1],c[...,2]
gr=G/np.maximum(R,1)
skin=(R>140)&(R>G)&(G>B)&(R-B>25)
pale=skin&(gr>0.765)
# close freckle holes
pm=ndi.binary_closing(pale,structure=np.ones((9,9)),iterations=1)
pm=ndi.binary_opening(pm,structure=np.ones((5,5)))
lab,n=ndi.label(pm); sizes=ndi.sum(pm,lab,range(1,n+1))
big=np.argsort(sizes)[::-1][:6]+1
print('components',[(int(i),int(sizes[i-1])) for i in big])
for i in big[:4]:
    ys,xs=np.where(lab==i); print(i,'bbox x',xs.min()+x0,xs.max()+x0,'y',ys.min()+y0,ys.max()+y0)
np.save('c7_lab.npy',lab)
vis=c.copy().astype(np.uint8); 
for k,i in enumerate(big[:4]):
    col=[(255,0,0),(0,255,0),(0,0,255),(255,255,0)][k]
    m=lab==i; vis[m]=(0.5*vis[m]+0.5*np.array(col)).astype(np.uint8)
Image.fromarray(vis).resize((vis.shape[1]//2,vis.shape[0]//2)).save('c7_seg.jpg',quality=85)
