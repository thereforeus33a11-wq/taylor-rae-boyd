import numpy as np
from PIL import Image
def edges(img, y0, y1, x0, x1):
    L=np.array(Image.open(img).convert('RGB')).astype(float)@[0.299,0.587,0.114]
    out=[]; fw=[]
    for y in range(y0,y1):
        r=L[y,x0:x1]
        bg=max(np.median(r[:3]),np.median(r[-3:]))
        dk=np.clip(bg-r,0,None); m=dk.max()
        if m<40: continue
        i=int(np.argmax(dk))
        # left edge: from i going left find 90% and 10%
        def cross(level, side):
            j=i
            while 0<j<len(dk)-1 and dk[j]>level: j+= -1 if side<0 else 1
            # interpolate between j and j-side
            a,b=dk[j],dk[j-(-1 if side<0 else 1)]
            t=(level-a)/(b-a) if b!=a else 0
            return j+(t*(1 if side<0 else -1))
        for side in (-1,1):
            e=abs(cross(0.9*m,side)-cross(0.1*m,side)); out.append(e)
        fw.append(abs(cross(0.5*m,1)-cross(0.5*m,-1)))
    out=np.array(out); return np.median(out), np.percentile(out,75), np.median(fw), len(fw)
import sys
for name,img,box in [
 ('v16 ab line (bare)','fix16/defs/front/bare_v16defs.png',(690,760,792,810)),
 ('v16 cleft','fix16/defs/front/bare_v16defs.png',(1142,1166,790,810)),
 ('v16 ankle R','fix16/defs/front/bare_v16defs.png',(2246,2270,980,999)),
 ('v14 knee inner stroke (631-644)','fix14/front/bare_v14.png',(1610,1680,622,654)),
 ('v14 knee R inner long','fix14/front/bare_v14.png',(1630,1730,850,900)),
 ('v14 elbow crease R','fix14/front/bare_v14.png',(775,808,1018,1045)),
 ('v14 thigh line','fix14/front/bare_v14.png',(1290,1380,712,752)),
 ('v16 V dark tan L','fix16/defs/front/bare_v16defs.png',(940,990,660,700)),
 ('v16 V pale L','fix16/defs/front/bare_v16defs.png',(1010,1080,690,740)),
 ('v14 V pale L','fix14/front/bare_v14.png',(1010,1080,690,740)),
]:
    print('%-34s edge10-90 med %.2f p75 %.2f  fwhm(row) %.2f n %d'%((name,)+edges(img,*box)))
