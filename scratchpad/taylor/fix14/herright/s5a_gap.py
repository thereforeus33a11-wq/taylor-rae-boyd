# s5a: arm-torso gap pocket (790-830, 772-872): both pocket outlines redrawn as single smooth strokes with
# clean background on the pocket side (no white halo, no stray dot), and the torso-side rim made one clean
# band with a crisp step to the local skin (no soft lavender glow)
import sys; sys.path.insert(0,'tools')
from lib14 import *
import reink as RK
def fix(img):
    out=img.copy()
    L=lum(img); S=sat(img)
    X0,Y0,X1,Y1=786,768,832,890
    sub=L[Y0:Y1,X0:X1]; ss=S[Y0:Y1,X0:X1]
    cand=(sub>=110)&(ss<26)
    n,lab=cv2.connectedComponents(cand.astype(np.uint8),connectivity=4)
    P=lab==lab[820-Y0,805-X0]
    ink=(sub<70).astype(np.uint8)
    dink=cv2.distanceTransform(1-ink,cv2.DIST_L2,5)
    far=P&(dink>2.5)
    o=out[Y0:Y1,X0:X1]; o[far]=BGC; out[Y0:Y1,X0:X1]=o
    right=[(800,778),(803,786),(806,796),(809,806),(812,816),(814,826),(815,836),(814.5,846),(813,854),(810.5,862),(807,870),(803,880)]
    left=[(793,778),(793,790),(793.5,800),(794,812),(795,824),(796.5,836),(798,846),(799.5,856),(801,864),(803,872)]
    out=RK.reink(out,right,R=4,thr=110,csig=3.0,wsig=8,out='bg',outer_pt=(805,822),K=4,endfade=8,
                 inner_pt=(830,822),rimw=3.0,bandw=11.0,rimstep=True,RIM=(196,186,192))
    out=RK.reink(out,left,R=3,thr=110,csig=3.0,wsig=8,out='bg',outer_pt=(805,822),K=3,endfade=8)
    # keep the junctions at the pocket's two tips as drawn: fade the redraw out at y 776-782 and 858-868
    yy=np.arange(img.shape[0],dtype=np.float32)
    W=np.clip(np.minimum((yy-776)/6.0,(868-yy)/10.0),0,1)[:,None,None]
    return np.clip(img.astype(np.float32)*(1-W)+out.astype(np.float32)*W,0,255).astype(np.uint8)
C=load('w/s4f_C.png'); B=load('w/s4f_B.png')
save(fix(C),'w/s5a_C.png'); save(fix(B),'w/s5a_B.png')
