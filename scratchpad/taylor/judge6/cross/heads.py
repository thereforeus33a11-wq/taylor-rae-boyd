import numpy as np
from PIL import Image, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
cg={'front':(94,2415),'hl10':(100,2403),'hl1':(97,2460),'hr1':(121,2386),'hrp0':(132,2414),'bk0':(92,2437),'bk1':(103,2408)}
H=2321
tiles=[]
for k in ['hl10','front','hr1','hrp0']:
    im=Image.open(files[k]).convert('RGB'); c,g=cg[k]; sc=H/(g-c)
    im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    top=round(c*sc-94)
    a=np.asarray(im).astype(int); m=np.abs(a-202).sum(2)>40
    yy=300+top; cols=np.where(m[yy]>0)[0]; cx=(cols.min()+cols.max())//2
    t=im.crop((cx-300,top,cx+300,top+750))
    d=ImageDraw.Draw(t)
    for y in [94,420,460,650]:
        d.line([(0,y),(600,y)],fill=(255,0,0),width=1); d.text((5,y+2),str(y),fill=(255,0,0))
    tiles.append(t)
o=Image.new('RGB',(600*4,750),(255,255,255))
for i,t in enumerate(tiles): o.paste(t,(600*i,0))
o.resize((1600,500)).save('heads.png')
