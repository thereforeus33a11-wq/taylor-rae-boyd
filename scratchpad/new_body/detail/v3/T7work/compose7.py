"""T7 = cand_A3 + v3 eye pixels. E files are T5 + eye paint (changes only inside the eye boxes),
cand_A3 equals T5 inside its eye boxes, so T7 takes E's pixel wherever E differs from T5
(that set already holds E's own feathering toward T5) and cand_A3's pixel everywhere else."""
import numpy as np, struct, zlib, sys
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
V=D+'v3/'
L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.int16)
T=L(D+'../tall5/T5.png'); A=L(V+'cand_A3.png')
H,W=T.shape[:2]; YY,XX=np.mgrid[0:H,0:W]
bx=lambda x0,y0,x1,y1:(XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1)
EYES_SKIN=bx(862,292,946,372)|bx(952,276,1068,364)          # cand_A3's own protected eye boxes (common.py)
EYES_EYE=bx(962,306,1065,365)|bx(864,318,937,365)            # eye builder's boxes, inclusive ends
print('cand_A3 vs T5 inside its eye boxes:',(A!=T).any(2)[EYES_SKIN].sum(),'px')
print('cand_A3 vs T5 inside the eye builder boxes:',(A!=T).any(2)[EYES_EYE].sum(),'px (row y364 only, outside skin boxes)')
def chunks(p):
    b=open(p,'rb').read(); i=8; out=[]
    while i<len(b):
        n=struct.unpack('>I',b[i:i+4])[0]; out.append(b[i+4:i+8].decode()); i+=12+n
    return out
for e in ['E1','E2']:
    E=L(V+f'eyes_{e}.png')
    ch=(E!=T).any(2)
    print(e,'E changed',ch.sum(),'outside eye boxes',(ch&~EYES_EYE).sum(),'outside cand_A3 eye boxes',(ch&~EYES_SKIN).sum(),
          'overlap with cand_A3 changes',(ch&(A!=T).any(2)).sum())
    out=np.where(ch[...,None],E,A).astype(np.uint8)
    o=out.astype(np.int16)
    print('  out!=E where E changed:',(o!=E).any(2)[ch].sum(),' out!=A3 outside E-changed:',((o!=A).any(2)&~ch).sum(),
          ' out vs A3 total:',(o!=A).any(2).sum())
    p=V+f'T7_{e}.png'
    Image.fromarray(out,'RGB').save(p,optimize=True)
    print('  saved',p,Image.open(p).size,Image.open(p).mode,chunks(p) if len(set(chunks(p)))<=3 else 'CHUNKS:'+str(set(chunks(p))))
    print('  chunk set',sorted(set(chunks(p))))
