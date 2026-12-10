"""regression guard: v14 vs v13. Lists places where v13 ink got lighter/thinner/removed in v14 (connected
components), and writes an amplified difference map."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
a=load(sys.argv[1]); b=load(sys.argv[2]); out=sys.argv[3]
La=lum(a); Lb=lum(b)
d=np.abs(a-b).max(-1)
print('changed px (>10):',int((d>10).sum()))
# ink lost: v13 dark core whose 3x3 neighbourhood in v14 is no longer dark
mn=cv2.erode(Lb.astype(np.float32),np.ones((3,3),np.uint8))
lost=(La<60)&(mn>100)
# ink lightened: v13 core dark, v14 same px clearly lighter but still near ink
light=(La<45)&(Lb>La+40)&~lost
# ink thinner: count of dark px in 7x7 window drops by >40%
ka=cv2.boxFilter((La<90).astype(np.float32),-1,(7,7),normalize=False); kb=cv2.boxFilter((Lb<90).astype(np.float32),-1,(7,7),normalize=False)
thin=(La<60)&(ka>=8)&(kb<0.6*ka)&~lost
for name,m in (('lost',lost),('lighter',light),('thinner',thin)):
    n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8)),8)
    comps=sorted([(int(st[i,4]),int(st[i,0]),int(st[i,1]),int(st[i,0]+st[i,2]),int(st[i,1]+st[i,3])) for i in range(1,n)],reverse=True)
    print(name,'px',int(m.sum()),'components',n-1)
    for c in comps[:40]: print('   area %d box %d,%d,%d,%d'%c)
amp=np.clip(d*4,0,255)
vis=np.stack([np.clip(La*0.35+amp,0,255),La*0.35,La*0.35],-1)
vis[lost]=[0,255,255]; vis[light]=[255,255,0]; vis[thin]=[0,255,0]
save(vis,out)
