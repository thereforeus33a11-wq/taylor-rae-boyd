import cv2, numpy as np, json, glob, os
T=cv2.imread('t5_head4x.png'); H,W=T.shape[:2]; g0=cv2.cvtColor(T,cv2.COLOR_BGR2GRAY)
sift=cv2.SIFT_create(10000); k0,d0=sift.detectAndCompute(g0,None)
os.makedirs('reg',exist_ok=True); res={}
for f in sorted(glob.glob('raw/*.png')):
    I=cv2.imread(f); n=os.path.basename(f)[:-4]; sh=I.shape[:2]
    I=cv2.resize(I,(W,H),interpolation=cv2.INTER_CUBIC); g1=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY)
    k1,d1=sift.detectAndCompute(g1,None); ms=cv2.BFMatcher().knnMatch(d1,d0,k=2)
    good=[a for a,b in ms if a.distance<0.75*b.distance]
    p1=np.float32([k1[a.queryIdx].pt for a in good]); p0=np.float32([k0[a.trainIdx].pt for a in good])
    A,inl=cv2.estimateAffinePartial2D(p1,p0,method=cv2.RANSAC,ransacReprojThreshold=4)
    Wp=cv2.warpAffine(I,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f'reg/{n}.png',Wp)
    # eye-region local residual
    r=(p1@A[:,:2].T+A[:,2])-p0
    sel=(p0[:,0]>584)&(p0[:,0]<1504)&(p0[:,1]>936)&(p0[:,1]<1296)&(np.linalg.norm(r,axis=1)<20)
    res[n]={'raw_size':sh[::-1],'scale':float(np.hypot(A[0,0],A[1,0])),'inl':int(inl.sum()),'eye_n':int(sel.sum()),'eye_med_off':np.round(np.median(r[sel],0),2).tolist() if sel.sum() else None}
    print(n,res[n])
json.dump(res,open('reg/register.json','w'),indent=1)
# contact sheet of eye region
rows=[T[936:1296,584:1504]]
names=['T5']
for f in sorted(glob.glob('reg/*.png')):
    rows.append(cv2.imread(f)[936:1296,584:1504]); names.append(os.path.basename(f)[:-4])
for i,(r,n) in enumerate(zip(rows,names)):
    cv2.putText(r,n,(8,30),cv2.FONT_HERSHEY_SIMPLEX,0.9,(0,255,0),2)
cv2.imwrite('reg/sheet_E1.jpg',np.vstack([rows[0]]+[r for r,n in zip(rows,names) if n.startswith('E1')]),[cv2.IMWRITE_JPEG_QUALITY,88])
cv2.imwrite('reg/sheet_E2.jpg',np.vstack([rows[0]]+[r for r,n in zip(rows,names) if n.startswith('E2')]),[cv2.IMWRITE_JPEG_QUALITY,88])
