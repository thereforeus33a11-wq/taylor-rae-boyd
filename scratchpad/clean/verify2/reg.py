import numpy as np, cv2, sys
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
v='E2_MB'
f=cv2.imread(f'{S}/new_body/detail/mouth/final_{v}.png')
m2=cv2.imread(f'{S}/clean/master_2x/final_{v}_2x.png')
m1=cv2.imread(f'{S}/clean/master_1x/final_{v}_1x.png')
up=cv2.resize(f,(3872,5806),interpolation=cv2.INTER_CUBIC)
regs={'earR_hoop':(1045,405,1075,450),'earL_hoop':(840,410,870,465),'nose':(905,375,955,420),'brow':(1020,265,1060,295),
'choker':(860,480,1060,530),'navel':(900,1055,990,1165),'buckle':(880,1165,990,1200),'cuffL':(290,1140,400,1270),'cuffR':(1440,1150,1570,1260)}
def lap(x): 
    g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32); return np.abs(cv2.Laplacian(g,cv2.CV_32F)).mean()
def grad(x):
    g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32); gx=cv2.Sobel(g,cv2.CV_32F,1,0); gy=cv2.Sobel(g,cv2.CV_32F,0,1); return np.percentile(np.hypot(gx,gy),99)
for k,(x0,y0,x1,y1) in regs.items():
    a=f[y0:y1,x0:x1]; b=m1[y0:y1,x0:x1]; c=m2[2*y0:2*y1,2*x0:2*x1]; u=up[2*y0:2*y1,2*x0:2*x1]
    ga=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); gc=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
    print(f'{k:10s} max {ga.max()}/{gc.max()} p99 {np.percentile(ga,99):.0f}/{np.percentile(gc,99):.0f} mean {a.reshape(-1,3).mean(0).round(1)}/{c.reshape(-1,3).mean(0).round(1)}  grad99 up {grad(u):.0f} m2 {grad(c):.0f}  lap up {lap(u):.2f} m2 {lap(c):.2f}')
