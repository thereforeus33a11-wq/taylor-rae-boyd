import sys; sys.path.insert(0,'tools')
from reink import *
C=load('w/s3c_C.png'); B=load('w/s3c_B.png')
def armstrip(img):
    out=img.copy(); x0,x1,y0,y1=719,738,584,627
    ref_rows=img[630:662,x0:x1].mean(0)                # per column, clean skin below
    trend=img[y0:y1,742:762].mean(1)-img[630:662,742:762].mean((0,1))   # vertical shading trend
    fill=ref_rows[None,:,:]+trend[:,None,:]
    # feather the left (line) and top (tan line) borders lightly
    wx=np.clip((np.arange(x0,x1)-718.5)/1.5,0,1); wy=np.clip((np.arange(y0,y1)-583.5)/1.5,0,1)
    w=(wy[:,None]*wx[None,:])[...,None]
    out[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-w)+fill*w
    return out
C=armstrip(C); B=armstrip(B)
save(C,'w/s4a_C.png'); save(B,'w/s4a_B.png')
# arm back outline: one smooth line (removes the ghost beside it and the jog at y~700)
pts=[(716,586),(719,610),(719.5,640),(718.5,670),(716.5,700),(714.5,730),(713,760),(712,778)]
C=reink(C,pts,R=7,out="shift",thr=100,csig=6,wsig=12,K=3,endfade=5,width=[3.4,3.0,2.9,2.9,3.0])
B=reink(B,pts,R=7,out="shift",thr=100,csig=6,wsig=12,K=3,endfade=5,width=[3.4,3.0,2.9,2.9,3.0])
save(C,'w/s4b_C.png'); save(B,'w/s4b_B.png')
# junction: pale blotch in the hair beside the arm, dark tick at the tan-line corner of the rim
for nm in ['C','B']:
    img=C if nm=='C' else B
    img=vfill(img,700,711,583,603,606,626,feather=0.7)
    L=lum(img)
    tick=np.zeros((H,W),np.float32); tick[584:592,718:723]=(L[584:592,718:723]<150)
    img=vfill(img,718,723,584,592,596,606,feather=0.5,mask=cv2.dilate(tick,np.ones((3,3))))
    if nm=='C': C=img
    else: B=img
save(C,'w/s4c_C.png'); save(B,'w/s4c_B.png')
# bare shoulder: one clean outline with a normal-width rim (the wide lavender band and grey ghost line were left by the sleeve)
pts=[(737,463),(733,466),(722.5,475),(714.5,485),(708,495),(705.5,505),(703.5,515),(702.5,525),(702,535),(702.5,545),(704,555),(706.5,565),(710,575),(712.8,585)]
B=reink(B,pts,R=6,out='shift',fixed_offset=0.0,csig=0,K=3,endfade=4,width=[2.4,3.1,3.3,3.3,3.2,3.0],inner_pt=(745,530),rimw=3.0,bandw=21.0)
save(B,'w/s4d_B.png')
Lb=lum(B); tanr=(Lb<186).astype(np.uint8); n_,lab_,st_,_=cv2.connectedComponentsWithStats(tanr,8)
tanbig=np.isin(lab_,[i for i in range(1,n_) if st_[i,4]>300]); tanbig=cv2.dilate(tanbig.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
B,n1=smooth_pale(B,795,560,826,596,lmin=150,sig=2.5,thr=2.5,keep=tanbig,line_thr=95)
B,n2=smooth_pale(B,828,545,858,582,lmin=195,sig=2.5,thr=2.5)
print('ghost px',n1,n2)
Lb=lum(B)
med=cv2.medianBlur(np.clip(B,0,255).astype(np.uint8),9).astype(np.float32); Lm=lum(med)
M=np.zeros((H,W),bool); M[575:590,810:826]=True; M&=(Lb<Lm-4)&(Lb>120)
M=cv2.dilate(M.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&(Lb>120)
M[:,825:]=False
print('ghost dots',M.sum())
B=fill_masked(B,M,(Lb>120)&~M,sig=1.5)
save(B,'w/s4e_B.png')
