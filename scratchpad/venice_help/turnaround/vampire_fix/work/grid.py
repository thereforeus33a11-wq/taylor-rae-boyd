import sys
from PIL import Image, ImageDraw
def grid(path, x0,y0,x1,y1, out, k=10, flip=False):
    im=Image.open(path).convert('RGB').crop((x0,y0,x1,y1))
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.resize((im.width*k,im.height*k),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for x in range(x0,x1):
        if x%5==0:
            X=(x-x0)*k if not flip else (x1-1-x)*k
            d.line((X,0,X,im.height),fill=(0,160,255) if x%10 else (255,0,0),width=1)
            if x%10==0: d.text((X+2,2),str(x),fill=(255,0,0))
    for y in range(y0,y1):
        if y%5==0:
            Y=(y-y0)*k
            d.line((0,Y,im.width,Y),fill=(0,160,255) if y%10 else (255,0,0),width=1)
            if y%10==0: d.text((2,Y+2),str(y),fill=(255,0,0))
    im.save(out)
if __name__=='__main__':
    a=sys.argv
    grid(a[1],*map(int,a[2:6]),a[6],int(a[7]) if len(a)>7 else 10, len(a)>8 and a[8]=='flip')
