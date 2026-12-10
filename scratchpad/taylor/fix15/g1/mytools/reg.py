# reg.py A B [ax0 ay0 ax1 ay1] : estimate similarity transform mapping A coords -> B coords via SIFT
import sys, cv2, numpy as np
a=cv2.imread(sys.argv[1]); b=cv2.imread(sys.argv[2])
if len(sys.argv)>3:
    x0,y0,x1,y1=map(int,sys.argv[3:7]); a=a[y0:y1,x0:x1]
else: x0=y0=0
ga=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); gb=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
s=cv2.SIFT_create(8000)
ka,da=s.detectAndCompute(ga,None); kb,db=s.detectAndCompute(gb,None)
m=cv2.BFMatcher().knnMatch(da,db,k=2)
good=[p for p,q in m if p.distance<0.7*q.distance]
pa=np.float32([ka[g.queryIdx].pt for g in good])+[x0,y0]; pb=np.float32([kb[g.trainIdx].pt for g in good])
M,inl=cv2.estimateAffinePartial2D(pa,pb,ransacReprojThreshold=3,maxIters=5000)
inl=inl.ravel().astype(bool)
r=(pa[inl]@M[:,:2].T+M[:,2])-pb[inl]
sc=np.hypot(M[0,0],M[1,0]); ang=np.degrees(np.arctan2(M[1,0],M[0,0]))
print('good',len(good),'inliers',inl.sum(),'scale',round(sc,5),'rot',round(ang,3),'t',M[:,2].round(2))
print('resid px median',np.median(np.hypot(*r.T)).round(2),'p90',np.percentile(np.hypot(*r.T),90).round(2))
np.save(sys.argv[2].split('/')[-1]+'_M.npy',M)
# full affine too
A,inl2=cv2.estimateAffine2D(pa,pb,ransacReprojThreshold=3)
print('affine',A.round(5).tolist())
