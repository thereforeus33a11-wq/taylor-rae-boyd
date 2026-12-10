import numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for kind in ['bare','clothed']:
    b=np.array(Image.open(f'{T}/fix14/back/{kind}_v14.png').convert('RGB')).astype(float)
    c=np.array(Image.open(f'{T}/fix16/defs/back/{kind}_v16defs.png').convert('RGB')).astype(float)
    L=lambda a:(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])
    diff=np.any(b!=c,-1)
    gr=b[...,1]/np.maximum(b[...,0],1)
    reg=np.zeros(diff.shape,bool); reg[780:924,650:1010]=True
    hairlike=(gr>0.78)&(L(b)>110)&reg
    # tan skin in same region for comparison
    tanlike=(gr<0.74)&(L(b)>110)&reg
    h=diff&hairlike
    print('==',kind,'hair-coloured pixels changed (y<924):',h.sum(),' max luma drop %.1f'%((L(b)-L(c))[h].max() if h.sum() else 0))
    lab,n=ndi.label(cv2:=None) if False else ndi.label(ndi.binary_dilation(h,iterations=3))
    for i in range(1,n+1):
        s=(lab==i)&h; ys,xs=np.nonzero(s)
        print('  cluster x %d-%d y %d-%d n %d maxdrop %.1f'%(xs.min(),xs.max(),ys.min(),ys.max(),s.sum(),(L(b)-L(c))[s].max()))
    # also all changed pixels in hair silhouette: find dark ink pixels changed in region
    ink=diff&reg&(L(b)<90)
    print('  ink/AA pixels (L<90) changed in lumbar region:',ink.sum(),'max drop %.1f'%((L(b)-L(c))[ink].max() if ink.sum() else 0))
