import numpy as np
from PIL import Image, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
cg={'front':(94,2415),'hl10':(100,2403),'hl1':(97,2460),'hr1':(121,2386),'hrp0':(132,2414),'bk0':(92,2437),'bk1':(103,2408)}
order=['hl10','hl1','front','hr1','hrp0','bk0','bk1']
H=2321; s=0.4
tiles=[]
for k in order:
    im=Image.open(files[k]).convert('RGB')
    c,g=cg[k]; sc=H/(g-c)
    im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    c2=c*sc
    # crop so crown at y=94 front-equivalent
    top=round(c2-94)
    canvas=Image.new('RGB',(im.width,2528),(202,202,202))
    canvas.paste(im,(0,-top))
    # crop horizontally around figure
    a=np.asarray(canvas).astype(int); m=np.abs(a-202).sum(2)>40
    cols=np.where(m.sum(0)>2)[0]; cx=(cols.min()+cols.max())//2
    x0=max(0,cx-520); canvas=canvas.crop((x0,0,x0+1040,2528))
    tiles.append(canvas.resize((round(1040*s),round(2528*s))))
W=sum(t.width for t in tiles)
out=Image.new('RGB',(W,tiles[0].height),(202,202,202))
x=0
for t in tiles: out.paste(t,(x,0)); x+=t.width
d=ImageDraw.Draw(out)
for y,lab in [(94,'crown'),(2415,'ground')]:
    d.line([(0,y*s),(W,y*s)],fill=(255,0,0),width=1)
out.save('lineup.png')
print(out.size)
