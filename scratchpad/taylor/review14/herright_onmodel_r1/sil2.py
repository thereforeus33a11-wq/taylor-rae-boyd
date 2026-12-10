import numpy as np, cv2, sys
from PIL import Image, ImageOps
exec(open(sys.argv[2]).read().split("imgs={")[0])
S=sys.argv[1]
imgs={'c14':load('fix14/herright/clothed_v14a.png'),'b14':load('fix14/herright/bare_v14a.png'),
'cL':load('fix13/herleft/clothed_v13.png',True),'bL':load('fix13/herleft/bare_v13.png',True)}
M={k:mask(v) for k,v in imgs.items()}
for y in list(range(860,1300,10)):
    row=[]
    for k in ['c14','cL','b14','bL']:
        xs=np.nonzero(M[k][y])[0]
        # list segments
        segs=[];
        if len(xs):
            br=np.nonzero(np.diff(xs)>1)[0]
            st=[xs[0]]+[xs[i+1] for i in br]; en=[xs[i] for i in br]+[xs[-1]]
            segs=list(zip(st,en))
        row.append(segs)
    print(y,row)
# xor images
for a,b in [('c14','cL'),('b14','bL'),('c14','b14')]:
    x=(M[a]^M[b]); ys,xs=np.nonzero(x)
    print(a,b,x.sum())
    lab=cv2.connectedComponentsWithStats(x.astype(np.uint8),8)
    n,l,st,c=lab
    big=[(st[i,4],st[i,0],st[i,1],st[i,0]+st[i,2],st[i,1]+st[i,3]) for i in range(1,n) if st[i,4]>40]
    big.sort(reverse=True)
    for bb in big[:25]: print('  ',bb, 'A-only' if M[a][l==big.index(bb)+1].any() else '')
