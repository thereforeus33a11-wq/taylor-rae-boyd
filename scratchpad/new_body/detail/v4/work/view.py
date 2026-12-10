import sys, numpy as np
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
P={'T5':D+'tall5/T5.png','T7':D+'detail/v3/T7_E1.png','T7b':D+'detail/v3/T7_E2.png',
   'T8':D+'detail/v4/T8_E1.png','T8b':D+'detail/v4/T8_E2.png','A':D+'detail/cand_A.png'}
def crop(names,x0,y0,x1,y1,s,out,res=Image.NEAREST):
    ims=[Image.open(P.get(n,n)).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),res) for n in names]
    w,h=ims[0].size; S=Image.new('RGB',(w*len(ims)+6*(len(ims)-1),h+16),(255,255,255))
    d=ImageDraw.Draw(S)
    for i,(n,im) in enumerate(zip(names,ims)):
        S.paste(im,(i*(w+6),16)); d.text((i*(w+6)+2,2),f'{n} {x0},{y0} {s}x',fill=(0,0,0))
    S.save(out)
if __name__=='__main__':
    a=sys.argv; names=a[1].split(','); x0,y0,x1,y1,s=map(int,a[2:7]); crop(names,x0,y0,x1,y1,s,a[7])
