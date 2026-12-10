import numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
f=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png',0).astype(np.float32)
m1=cv2.imread(S+'/clean/master_1x/final_E2_MB_1x.png',0).astype(np.float32)
m2=cv2.imread(S+'/clean/master_2x/final_E2_MB_2x.png',0).astype(np.float32)
up=cv2.resize(f,(3872,5806),interpolation=cv2.INTER_CUBIC)
def bands(x):
    x=x-x.mean(); F=np.abs(np.fft.fftshift(np.fft.fft2(x)))**2
    h,w=x.shape; yy,xx=np.mgrid[-h//2:h-h//2,-w//2:w-w//2]; r=np.hypot(yy/(h/2),xx/(w/2))
    tot=F.sum(); return [round(F[(r>=a)&(r<b)].sum()/tot*100,3) for a,b in [(0,.125),(.125,.25),(.25,.5),(.5,1.5)]]
regions={'face':(820,230,1090,540),'torso':(700,700,1250,1200),'boots':(550,2550,1350,2900),'hand':(1500,1200,1800,1400)}
for k,(x0,y0,x1,y1) in regions.items():
    print(k,'orig1x',bands(f[y0:y1,x0:x1]),'m1',bands(m1[y0:y1,x0:x1]))
    print(k,'bicub2x',bands(up[2*y0:2*y1,2*x0:2*x1]),'m2',bands(m2[2*y0:2*y1,2*x0:2*x1]))
def mtf(x):
    gx=cv2.Sobel(x,cv2.CV_32F,1,0); gy=cv2.Sobel(x,cv2.CV_32F,0,1); return np.hypot(gx,gy)
for k,(x0,y0,x1,y1) in regions.items():
    a=mtf(f[y0:y1,x0:x1]); b=mtf(m1[y0:y1,x0:x1])
    print(k,'grad p99 orig',np.percentile(a,99).round(0),'m1',np.percentile(b,99).round(0),'mean',a.mean().round(2),b.mean().round(2))
