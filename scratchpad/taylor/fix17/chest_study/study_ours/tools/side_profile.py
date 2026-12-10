import numpy as np, json
from PIL import Image
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def luma(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def profile(f, mirror=False, y0=470, y1=900, thr=90):
    a=np.array(Image.open(P+f).convert('RGB')).astype(float)
    if mirror: a=a[:, ::-1]   # u = 1663 - x, so the figure faces image-left like herleft
    L=luma(a); out={}
    for y in range(y0,y1):
        row=L[y,600:860]; d=np.where(row<thr)[0]
        if len(d): out[y]=int(d[0]+600)
    return out
res={}
for k,f,m in [('herleft_bare','fix14/herleft/bare_v14.png',False),('herleft_clothed','fix14/herleft/clothed_v14.png',False),
              ('herright_bare_mirrored','fix14/herright/bare_v14a.png',True),('herright_clothed_mirrored','fix14/herright/clothed_v14a.png',True)]:
    res[k]=profile(f,m)
json.dump({k:{str(y):x for y,x in v.items()} for k,v in res.items()},open('work/side_profiles.json','w'))
ys=list(range(500,700,4))+list(range(700,900,20))
print('y   ' + '  '.join(k[:14].ljust(14) for k in res))
for y in ys:
    print(y, '  '.join(str(res[k].get(y)).ljust(14) for k in res))
