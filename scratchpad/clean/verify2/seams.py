import numpy as np, cv2
from scipy.ndimage import uniform_filter1d
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
f=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png',0).astype(np.float32)
m2=cv2.imread(S+'/clean/master_2x/final_E2_MB_2x.png',0).astype(np.float32)
up=cv2.resize(f,(3872,5806),interpolation=cv2.INTER_CUBIC)
D=cv2.GaussianBlur(m2-up,(0,0),1.0)
# vertical seams: step in D across x, consistent along y
gx=D[:,1:]-D[:,:-1]
gy=D[1:,:]-D[:-1,:]
# signed run-consistency: average signed step over 24-px vertical windows
L=24
vx=np.abs(uniform_filter1d(gx,L,axis=0))
hy=np.abs(uniform_filter1d(gy,L,axis=1))
# exclude places where original image has a strong edge in same orientation (real art edges)
ux=np.abs(cv2.Sobel(up,cv2.CV_32F,1,0,ksize=3))/8; uy=np.abs(cv2.Sobel(up,cv2.CV_32F,0,1,ksize=3))/8
vx2=vx*(ux[:,1:]<2.0); hy2=hy*(uy[1:,:]<2.0)
for name,a in [('vert',vx2),('horiz',hy2)]:
    m=a>3.0
    n,l,st,c=cv2.connectedComponentsWithStats(cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8)))
    idx=np.argsort(-st[1:,4])[:20]+1
    print(name,n-1)
    for i in idx:
        x,y,w,h,ar=st[i]
        if (name=='vert' and h<12) or (name=='horiz' and w<12): continue
        print('  2x box',x,y,x+w,y+h,'1x',x//2,y//2,(x+w)//2,(y+h)//2,'area',ar,'peak',round(float(a[l[:a.shape[0],:a.shape[1]]==i].max()),1))
