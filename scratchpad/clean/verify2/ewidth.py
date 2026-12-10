import numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
f=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png',0).astype(np.float32)
m1=cv2.imread(S+'/clean/master_1x/final_E2_MB_1x.png',0).astype(np.float32)
m2=cv2.imread(S+'/clean/master_2x/final_E2_MB_2x.png',0).astype(np.float32)
def width(img,scale,box):
    x0,y0,x1,y1=[v*scale for v in box]; a=img[y0:y1,x0:x1]
    gx=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3)/8
    g=np.hypot(gx,gy)
    # local range in a window of 5 (1x units) as step height
    k=int(5*scale)|1
    mx=cv2.dilate(a,np.ones((k,k))); mn=cv2.erode(a,np.ones((k,k)))
    rng=mx-mn
    sel=(rng>60)&(g>=cv2.dilate(g,np.ones((3,3))))&(g>5)
    w=rng[sel]/g[sel]/scale
    return np.median(w).round(2), np.percentile(w,25).round(2), sel.sum()
for n,b in {'face':(820,230,1090,540),'outline/boots':(550,2550,1350,2900),'hands':(1480,1150,1800,1420),'belt':(700,1150,1150,1300),'hair':(700,120,1000,330)}.items():
    print(n,'orig',width(f,1,b),'m1',width(m1,1,b),'m2',width(m2,2,b))
print('--- downscales of m2')
dA=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_AREA)
dL=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_LANCZOS4)
for n,b in {'face':(820,230,1090,540),'hands':(1480,1150,1800,1420)}.items():
    print(n,'area',width(dA,1,b),'lanczos',width(dL,1,b))
