import numpy as np, sys
from PIL import Image, ImageDraw
exec(open('meas.py').read().split('for k,f')[0])
crown={'front':98,'s0':104,'s1':131,'s10':98,'q0':87}
sole={'front':2414,'s0':2436,'s1':2406,'s10':2427,'q0':1962}
FH=sole['front']-crown['front']
y0,y1,x0,x1,name=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
lines=[int(v) for v in sys.argv[6].split(',')] if len(sys.argv)>6 else []
tiles=[]
for k in ['front','s0','s1','s10','q0']:
    im=Image.open(files[k]).convert('RGB')
    s=FH/(sole[k]-crown[k])
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    oy=crown['front']-int(crown[k]*s)
    can=Image.new('RGB',(1700,2560),(202,202,202))
    can.paste(im,((1700-im.width)//2,oy))
    d=ImageDraw.Draw(can)
    for y in lines: d.line([(0,y),(1700,y)],fill=(255,0,0),width=2)
    tiles.append(can.crop((x0,y0,x1,y1)))
w=x1-x0
sheet=Image.new('RGB',(w*5,y1-y0),(255,255,255))
for i,t in enumerate(tiles): sheet.paste(t,(w*i,0))
sheet.save(name)
print(sheet.size)
