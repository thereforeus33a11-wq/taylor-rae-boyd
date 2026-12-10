"""soften the stair-stepped lower edge of the shadow under the inframammary fold (both images); tan line and ink kept crisp"""
from common import *
def smooth_patch(img, bx, sig=1.8, pale_thr=186, ink_thr=110, keep_r=(3,2), feather=3):
    L=lum(img)
    reg=box(*bx)
    pale=dil(L>pale_thr,keep_r[0]); ink=dil(L<ink_thr,keep_r[1])
    m=(reg&~pale&~ink).astype(np.float32)
    num=cv2.GaussianBlur(img*m[...,None],(0,0),sig); den=cv2.GaussianBlur(m,(0,0),sig)
    sm=num/np.maximum(den[...,None],1e-3)
    w=cv2.GaussianBlur(m,(0,0),feather*0.5)*m
    x0,y0,x1,y1=bx
    w*=np.clip(np.minimum(xx-x0,x1-xx)/feather,0,1)*np.clip(np.minimum(yy-y0,y1-yy)/feather,0,1)
    return img*(1-w[...,None])+sm*w[...,None]
if __name__=='__main__':
    b=load('w/m5c2_b.png'); c=load('w/m6_c.png')
    bx=(730,645,778,670)
    save(smooth_patch(b,bx),'w/m7_b.png'); save(smooth_patch(c,bx),'w/m7_c.png')
