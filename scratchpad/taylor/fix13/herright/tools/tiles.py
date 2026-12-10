import sys
from PIL import Image, ImageDraw
# tiles.py src outprefix scale tile [x0 y0 x1 y1]
src,pre=sys.argv[1],sys.argv[2]; sc=int(sys.argv[3]); T=int(sys.argv[4])
X0,Y0,X1,Y1=(map(int,sys.argv[5:9]) if len(sys.argv)>8 else (540,20,1130,2420))
im=Image.open(src).convert('RGB')
k=0
y=Y0
while y<Y1:
    x=X0
    while x<X1:
        x1=min(x+T,1664); y1=min(y+T,2496)
        c=im.crop((x,y,x1,y1)).resize(((x1-x)*sc,(y1-y)*sc),Image.NEAREST)
        P=Image.new('RGB',(c.width+30,c.height+14),'white'); P.paste(c,(30,14)); d=ImageDraw.Draw(P)
        st=25
        for gx in range((x//st+1)*st,x1,st):
            X=30+(gx-x)*sc; d.line([(X,14),(X,P.height)],fill=(255,0,255) if gx%100==0 else (120,200,255),width=1); 
            if gx%50==0: d.text((X+1,1),str(gx),fill='black')
        for gy in range((y//st+1)*st,y1,st):
            Y=14+(gy-y)*sc; d.line([(30,Y),(P.width,Y)],fill=(255,0,255) if gy%100==0 else (120,200,255),width=1)
            if gy%50==0: d.text((1,Y-5),str(gy),fill='black')
        P.save('%s_%02d_%d_%d.png'%(pre,k,x,y)); k+=1
        x+=T-20
    y+=T-20
print(k,'tiles')
