import numpy as np
from PIL import Image, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
crown={'front':98,'s0':104,'s1':131,'s10':98,'q0':87}
sole={'front':2414,'s0':2436,'s1':2406,'s10':2427,'q0':1962}
mids={'front':799,'s0':826,'s1':820,'s10':816,'q0':710}
FH=sole['front']-crown['front']
fm=np.array(Image.open('mask_front.png'))>0
# front contour: torso run around mid for y 840..1177, legs below
pts=[]
mx=mids['front']
for y in range(840,2414,3):
    row=fm[y]
    if row[mx]:
        l=mx
        while row[l-1]: l-=1
        r=mx
        while row[r+1]: r+=1
        pts+= [(l,y),(r,y)]
    else:
        l=mx
        while not row[l]: l-=1
        ll=l
        while row[ll-1]: ll-=1
        r=mx
        while not row[r]: r+=1
        rr=r
        while row[rr+1]: rr+=1
        pts+=[(ll,y),(l,y),(r,y),(rr,y)]
tiles=[]
for k in ['s0','s1','s10','q0']:
    im=Image.open(files[k]).convert('RGB')
    s=FH/(sole[k]-crown[k])
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    can=Image.new('RGB',(1700,2560),(202,202,202))
    ox=int(850-mids[k]*s); oy=crown['front']-int(crown[k]*s)
    can.paste(im,(ox,oy))
    d=ImageDraw.Draw(can)
    for x,y in pts:
        xm=850-(x-mx)  # mirror around mid, place at 850
        d.ellipse([xm-2,y-2,xm+2,y+2],fill=(255,0,0))
    tiles.append(can.crop((450,780,1250,2000)))
sheet=Image.new('RGB',(800*4,1220),(255,255,255))
for i,t in enumerate(tiles): sheet.paste(t,(800*i,0))
sheet.save('contour_cmp.png')
