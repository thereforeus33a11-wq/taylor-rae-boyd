# preview.py: before/after x6 tiles with 2x and 1x for a list of boxes
import numpy as np
from PIL import Image
def sheet(before, after, boxes, out, Z=6):
    rows=[]
    for b in boxes:
        x0,y0,x1,y1=b; w,h=x1-x0,y1-y0
        B=Image.fromarray(np.clip(before[y0:y1,x0:x1],0,255).astype(np.uint8)); A=Image.fromarray(np.clip(after[y0:y1,x0:x1],0,255).astype(np.uint8))
        tiles=[B.resize((w*Z,h*Z),Image.LANCZOS),A.resize((w*Z,h*Z),Image.LANCZOS),B.resize((w*2,h*2),Image.LANCZOS),A.resize((w*2,h*2),Image.LANCZOS),B,A]
        W=sum(t.width for t in tiles)+8*len(tiles); H=max(t.height for t in tiles)
        R=Image.new('RGB',(W,H),(30,28,32)); x=0
        for t in tiles: R.paste(t,(x,0)); x+=t.width+8
        rows.append(R)
    W=max(r.width for r in rows); H=sum(r.height+8 for r in rows)
    S=Image.new('RGB',(W,H),(30,28,32)); y=0
    for r in rows: S.paste(r,(0,y)); y+=r.height+8
    S.save(out)
