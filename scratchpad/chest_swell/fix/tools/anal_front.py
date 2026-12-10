import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_swell/tools')
from PIL import Image
import swell_front as SF, pec_lobes as PL
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
f=np.asarray(Image.open(S+'/venice_help/turnaround/final/clothed_front.png').convert('RGB')).astype(np.float32)
s2=np.asarray(Image.open(S+'/chest_swell/levels/s2/front.png').convert('RGB')).astype(np.float32)
lum=SF.lum
lf=lum(f); l2=lum(s2)
pr=cv2.dilate(((lf>60)|(l2>60)).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)
fab=((~pr)&SF.load()['poly']).astype(np.float32)
def lowf(x,sig):
    return cv2.GaussianBlur(x*fab,(0,0),sig)/np.maximum(cv2.GaussianBlur(fab,(0,0),sig),1e-3)
dl=lowf(l2-lf,6)
print('delta lowf s2-flat (sigma6), rows 700..830 step 5, cols 690..1000 step 15')
xs=list(range(690,1001,15))
print('     '+' '.join(f'{x:5d}' for x in xs))
for y in range(700,831,5):
    print(f'{y:4d} '+' '.join(f'{dl[y,x]:5.1f}' for x in xs))
# per column: darkest row in 760..825
print('darkest y per column (760-825) and value')
for x in xs:
    col=dl[760:826,x]; i=int(np.argmin(col)); print(x, 760+i, round(float(col[i]),2))
# components: pec field shade/lift and g*D
p=dict(lam=0.674,shade=6.064,lift=3.032,g=0.451)
Fsh=PL.field(2496,1664,p['lam'],p['shade'],0.0)
Fli=PL.field(2496,1664,p['lam'],0.0,p['lift'])
D=p['g']*lum(SF.shading_delta(12.0,4.5))
for name,F in (('pec shade',Fsh),('pec lift',Fli),('g*D',D)):
    print(name)
    for y in range(700,831,10):
        print(f'{y:4d} '+' '.join(f'{F[y,x]:5.1f}' for x in xs))
