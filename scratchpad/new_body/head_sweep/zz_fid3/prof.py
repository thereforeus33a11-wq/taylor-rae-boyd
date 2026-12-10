import numpy as np, json, sys
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/head_sweep/'
v=sys.argv[1]; pre=len(sys.argv)>2
a=np.asarray(Image.open(D+('work/pre_notchfix/' if pre else '')+v+'.png')).astype(int)
m=json.load(open(D+'measure.json'))
if v!='now':
    L=m[v]['neck_corner_ledge']['R']; y0=L['leave_jaw_row']-8; y1=L['rejoin_row']+4; xc=int(L['x'])
else:
    y0,y1,xc=650,690,1015
def cls(p):
    r,g,b=p; l=(r+g+b)/3
    if abs(r-g)<14 and abs(g-b)<14 and 135<=l<=200: return 'G'
    if l<22: return '.'
    if abs(r-g)<14 and abs(g-b)<14 and 100<=l<135: return 'g'
    if l<95: return 'D'
    if r>150 and r-b>15: return 'S'
    return 'm'
x0=xc-22;x1=xc+18
print(v,'pre' if pre else 'fix','x from',x0)
for y in range(y0,y1):
    print(y, ''.join(cls(a[y,x]) for x in range(x0,x1)))
