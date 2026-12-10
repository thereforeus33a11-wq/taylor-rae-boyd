import hl, sys
from PIL import Image, ImageDraw
def g(k,x0,y0,x1,y1,s,name,step=20,enh=0):
    im=Image.fromarray(hl.load(k)[y0:y1,x0:x1]).resize(((x1-x0)*s,(y1-y0)*s),Image.LANCZOS)
    if enh: im=hl.enh(im,enh)
    d=ImageDraw.Draw(im)
    for y in range((y0//step+1)*step,y1,step): d.line([(0,(y-y0)*s),(12,(y-y0)*s)],fill=(255,0,0)); d.text((14,(y-y0)*s-6),str(y),fill=(255,0,0))
    for x in range((x0//step+1)*step,x1,step): d.line([((x-x0)*s,0),((x-x0)*s,10)],fill=(0,0,255)); d.text(((x-x0)*s-8,12),str(x),fill=(0,0,255))
    im.save(hl.OUT+name)
if __name__=='__main__':
    a=sys.argv; g(a[1],int(a[2]),int(a[3]),int(a[4]),int(a[5]),int(a[6]),a[7],int(a[8]) if len(a)>8 else 20, float(a[9]) if len(a)>9 else 0)
