import numpy as np
from PIL import Image, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
cg={'front':(77,2415),'hl10':(88,2403),'hr1':(110,2386),'hrp0':(123,2414),'bk0':(77,2437),'bk1':(88,2408)}
order=['hl10','front','hr1','bk0','hrp0','bk1']
H=2415-77
tiles=[]
for k in order:
    im=Image.open(files[k]).convert('RGB'); c,g=cg[k]; sc=H/(g-c)
    im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    top=round(c*sc-77)
    a=np.asarray(im).astype(int); m=np.abs(a-202).sum(2)>40
    yy=1600+top; cols=np.where(m[yy]>0)[0]; cx=(cols.min()+cols.max())//2
    t=Image.new('RGB',(700,2528),(202,202,202)); t.paste(im.crop((cx-350,top,cx+350,top+2528)),(0,0))
    d=ImageDraw.Draw(t)
    for y in [77,397,650,1005,1145,1180,1650,2415]:
        d.line([(0,y),(700,y)],fill=(255,0,0),width=2)
    d.text((10,10),k,fill=(0,0,0))
    tiles.append(t)
o=Image.new('RGB',(700*len(tiles),2528),(255,255,255))
for i,t in enumerate(tiles): o.paste(t,(700*i,0))
o.crop((0,850,700*len(tiles),1800)).resize((2100,475)).save('lineup_mid.png')
o.resize((1400,842)).save('lineup2.png')
