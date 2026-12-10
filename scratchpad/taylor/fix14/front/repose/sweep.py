import numpy as np, sys, os
from PIL import Image, ImageDraw
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
def tiles(img, other=None, T=200, sc=3):
    A=np.array(img).astype(int)
    bg=np.array([202,202,202])
    nonbg=np.abs(A-bg).max(-1)>14
    H,W=nonbg.shape
    out=[]
    for y in range(0,H,T):
        for x in range(0,W,T):
            m=nonbg[y:y+T,x:x+T]
            if m.mean()<0.002: continue
            if other is not None:
                O=np.array(other).astype(int)[y:y+T,x:x+T]
                if (np.abs(O-A[y:y+T,x:x+T]).max(-1)>3).mean()<0.002: continue
            out.append((x,y,min(x+T,W),min(y+T,H)))
    return out
def sheets(path, prefix, other=None, T=200, sc=3):
    img=Image.open(path).convert('RGB')
    oth=Image.open(other).convert('RGB') if other else None
    tl=tiles(img,oth,T,sc)
    n=0
    for i in range(0,len(tl),4):
        S=Image.new('RGB',(2*T*sc+8,2*T*sc+8),(255,255,255))
        d=ImageDraw.Draw(S)
        for j,b in enumerate(tl[i:i+4]):
            t=img.crop(b).resize(((b[2]-b[0])*sc,(b[3]-b[1])*sc),Image.NEAREST)
            ox=(j%2)*(T*sc+8); oy=(j//2)*(T*sc+8)
            S.paste(t,(ox,oy)); d.text((ox+3,oy+3),'%d,%d'%b[:2],fill=(255,0,0))
        S.save(RP+'z/sw_%s_%02d.png'%(prefix,n)); n+=1
    return tl,n
if __name__=='__main__':
    tl,n=sheets(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else None)
    print(len(tl),'tiles',n,'sheets'); print(tl)
