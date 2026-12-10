# s16: isolated specks on flat skin/band areas of the forearms and hands (left by the hand rework), both images.
# A speck = a pixel (or 2-3 px cluster) that differs from a uniform surrounding ring; lines, cel edges and band edges
# are not uniform around and are left alone. Pixels within 2 px of ink are never touched.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s15')
BOXES=[(320,900,545,1320),(1125,900,1335,1320)]
def specks(img):
    out=img.copy(); l=lum(img); tot=0
    ink=dil(l<120,2)
    for it in range(2):
        l=lum(out)
        # ring of the 5x5 window (16 px): mean and std per channel via filters
        k5=np.ones((5,5),np.float32); k3=np.ones((3,3),np.float32)
        s5=cv2.filter2D(out,-1,k5,borderType=cv2.BORDER_REFLECT); s3=cv2.filter2D(out,-1,k3,borderType=cv2.BORDER_REFLECT)
        q5=cv2.filter2D(out*out,-1,k5,borderType=cv2.BORDER_REFLECT); q3=cv2.filter2D(out*out,-1,k3,borderType=cv2.BORDER_REFLECT)
        rm=(s5-s3)/16.0; rv=np.maximum((q5-q3)/16.0-rm*rm,0); rs=np.sqrt(rv).max(2)
        dev=np.abs(out-rm).max(2)
        m=(rs<5.0)&(dev>9)&~ink
        sel=np.zeros((H,W),bool)
        for (x0,y0,x1,y1) in BOXES: sel[y0:y1,x0:x1]=True
        m&=sel
        # replace the 3x3 core (the speck may be 2-3 px) by the ring mean
        core=dil(m,1)&~ink&sel
        rmd=cv2.dilate(rm,np.ones((3,3),np.uint8))  # not used for colour; keep rm of the centre
        idx=np.nonzero(core)
        # nearest speck centre's ring mean for each core pixel
        cen=np.zeros((H,W,3),np.float32); cen[m]=rm[m]; wt=m.astype(np.float32)
        cs=cv2.filter2D(cen,-1,k3); ws=cv2.filter2D(wt,-1,k3)
        ok=core&(ws>0)
        newc=cs/np.maximum(ws,1e-6)[...,None]
        # only overwrite core pixels that themselves deviate from that colour
        dv=np.abs(out-newc).max(2)
        ok&=(dv>6)|m
        out[ok]=newc[ok]; tot+=int(ok.sum())
    return out,tot
C2,a=specks(C); B2,b=specks(B)
print('speck px C',a,'B',b)
stage_save('s16',C2,B2)
