import numpy as np, sys
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/front/'
P={'af7':U+'af7a4a11-image.png','fb':I+'bare_v14clean.png','fc':I+'clothed_v14clean.png'}
def mask_fig(k,a):
    R,G,B=a[...,0],a[...,1],a[...,2]
    if k=='af7':
        bg=(B>R+20)&(G>R+10)
    else:
        bg=((np.abs(R-G)<10)&(np.abs(G-B)<10)&(R>170))|((B>R+5)&(R>150))  # grey + light-blue halo
    return ~bg
def legs(k,y0,y1,step,xs):
    a=np.asarray(Image.open(P[k]).convert('RGB')).astype(int)
    m=mask_fig(k,a)
    out=[]
    for y in range(y0,y1,step):
        row=m[y]
        res=[]
        for (x0,x1) in xs:
            idx=np.nonzero(row[x0:x1])[0]
            if len(idx)==0: res.append(None); continue
            res.append((x0+idx.min(),x0+idx.max(),idx.max()-idx.min()+1))
        out.append((y,res))
    return out
if __name__=='__main__':
    k=sys.argv[1]; y0,y1,st=map(int,sys.argv[2:5])
    xs=[tuple(map(int,s.split(':'))) for s in sys.argv[5:]]
    for y,r in legs(k,y0,y1,st,xs): print(y,r)
