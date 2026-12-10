"""fixes applied to the composited clothed image (garment edges)"""
import sys; sys.path.insert(0,'tools')
from lib import *
yy_,xx_=np.mgrid[0:H,0:W].astype(np.float32)
def run(a):
    # (1) shorts front contour: one clean outline (was broken/doubled with a pale fringe), blunt cuff front
    cp=[(670.5,1083),(673.5,1092),(676.5,1102),(678.6,1112),(679.8,1122),(680.6,1132),(682.0,1142),(684.6,1150),(687.4,1159),(689.6,1168),(691.0,1176),(692.0,1186),(692.7,1196),(693.0,1204)]
    c=resample(np.asarray(catmull(cp,n=24),np.float32),0.25)
    y0,y1=1085,1195
    xs=np.interp(np.arange(y0,y1),c[:,1],c[:,0])
    a=rebuild_edge(a,xs,y0,y1,width=3.2,rimw=2.4,ref_off=8,ext=12,RIM=(128,142,178),taper=3)
    # (2) seam right of the glove: the cuff/hem left of x~950 sat ~8 px low; continue the right part instead
    b=a.copy()
    for x in range(937,953):
        dx=16; sy=0.40*dx
        src_x=x+dx
        for y in range(1084,1146):
            ys=y+sy; y0_=int(np.floor(ys)); f=ys-y0_
            b[y,x]=a[y0_,src_x]*(1-f)+a[y0_+1,src_x]*f
    w=np.zeros((H,W),np.float32)
    for x in range(937,953): w[1084:1146,x]=min(1.0,(953-x)/2.5)
    w[1084:1088,:]*=np.linspace(0,1,4)[:,None]; w[1140:1146,:]*=np.linspace(1,0,6)[:,None]
    # never paint over the glove
    glove=mask('glove')>0.3
    w*=~cv2.dilate(glove.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    a=a*(1-w[...,None])+b*w[...,None]
    # (3) gap left of the cuff (845-856, 1062-1112): continue the shorts / pale band from the left
    b=a.copy()
    for y in range(1060,1114):
        # glove left edge on this row
        gx=np.nonzero(glove[y,830:880])[0]
        if not len(gx): continue
        ge=830+gx[0]
        for x in range(838,ge+1):
            b[y,x]=a[y,837]
    w=np.zeros((H,W),np.float32); w[1060:1114,838:880]=1
    w*=~glove
    w=cv2.GaussianBlur(w,(0,0),0.7)
    a=a*(1-w[...,None])+b*w[...,None]
    # (4) clean ink on the glove's cuff corner (was a stair-stepped, detached edge)
    ln=stroke([(860.2,1092),(859.6,1100),(858.6,1107),(857.0,1111),(854.6,1116),(852.6,1121)],2.4)
    ln*=np.clip((yy_-1091)/2.0,0,1)*np.clip((1122-yy_)/2.0,0,1)
    a=a*(1-ln[...,None])+np.array(INK,np.float32)*ln[...,None]
    return a
if __name__=='__main__':
    a=load('w/Cc0_bg.png'); save(run(a),'w/Cc1.png')
