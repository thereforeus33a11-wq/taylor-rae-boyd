import numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
f=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png').astype(np.float32)
m2=cv2.imread(S+'/clean/master_2x/final_E2_MB_2x.png')
d=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_AREA).astype(np.float32)
gf=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); gd=cv2.cvtColor(d,cv2.COLOR_BGR2GRAY)
s=cv2.GaussianBlur(gd,(0,0),1.5)-cv2.GaussianBlur(gf,(0,0),1.5)
regs={'navel':(895,1050,995,1170),'cuffL':(290,1135,470,1270),'chokR':(980,480,1055,530),'chokL':(860,480,930,530),'cuffR':(1440,1150,1575,1265),'nose':(900,370,960,425),'earL':(830,395,880,470),'earR':(1035,380,1085,460),'belt':(880,1160,1000,1205)}
for k,(x0,y0,x1,y1) in regs.items():
    z=6
    a=cv2.resize(f[y0:y1,x0:x1].astype(np.uint8),None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
    b=cv2.resize(m2[2*y0:2*y1,2*x0:2*x1],None,fx=z/2,fy=z/2,interpolation=cv2.INTER_NEAREST)
    ss=s[y0:y1,x0:x1]; h=np.zeros(ss.shape+(3,),np.uint8)
    h[...,2]=np.clip(ss*6,0,255); h[...,0]=np.clip(-ss*6,0,255)  # red = master brighter, blue = darker
    h=cv2.resize(h,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
    g=cv2.cvtColor(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)//3
    h=cv2.add(h,g)
    sep=np.full((a.shape[0],4,3),(255,0,255),np.uint8)
    cv2.imwrite(f'sd_{k}.png',np.hstack([a,sep,b,sep,h]))
    print(k,'max+',ss.max().round(1),'max-',ss.min().round(1))
