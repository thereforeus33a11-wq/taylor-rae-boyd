import numpy as np
from PIL import Image, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
crown={'front':98,'s0':104,'s1':131,'s10':98,'q0':87}
sole={'front':2414,'s0':2436,'s1':2406,'s10':2427,'q0':1962}
FH=sole['front']-crown['front']
tiles=[]
for k in ['front','s0','s1','s10','q0']:
    im=Image.open(files[k]).convert('RGB')
    s=FH/(sole[k]-crown[k])
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    oy=crown['front']-int(crown[k]*s)
    can=Image.new('RGB',(1700,2560),(202,202,202))
    can.paste(im,((1700-im.width)//2,oy))
    d=ImageDraw.Draw(can)
    # front landmarks (front coordinates): crown 98, shoulder?, hem?, waistband top, crotch 1177, sole 2414
    for y,c in [(98,(0,0,255)),(1177,(255,0,0)),(2414,(0,0,255)),(1080,(0,160,0)),(560,(160,0,160))]:
        d.line([(0,y),(1700,y)],fill=c,width=3)
    d.text((20,20),k,fill=(0,0,0))
    tiles.append(can.resize((850,1280)))
sheet=Image.new('RGB',(850*5,1280),(255,255,255))
for i,t in enumerate(tiles): sheet.paste(t,(850*i,0))
sheet.save('cmp_sheet.png')
