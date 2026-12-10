import sys
from load import *
from PIL import ImageDraw
def crop_sheet(v,box,zoom,out,cols=('final','m1','m2')):
    x0,y0,x1,y1=box
    ims=[]
    for c in cols:
        if c=='final': a=Image.open(f'{S}/new_body/detail/mouth/final_{v}.png').crop(box); a=a.resize(((x1-x0)*zoom,(y1-y0)*zoom),Image.NEAREST)
        elif c=='m1': a=Image.open(f'{S}/clean/master_1x/final_{v}_1x.png').crop(box); a=a.resize(((x1-x0)*zoom,(y1-y0)*zoom),Image.NEAREST)
        elif c=='m2':
            a=Image.open(f'{S}/clean/master_2x/final_{v}_2x.png').crop((2*x0,2*y0,2*x1,2*y1))
            a=a.resize(((x1-x0)*zoom,(y1-y0)*zoom),Image.NEAREST)
        ims.append(a)
    W=sum(i.width for i in ims)+10*(len(ims)-1); H=ims[0].height
    s=Image.new('RGB',(W,H),(255,0,255)); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+10
    s.save(out)
if __name__=='__main__':
    v=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); z=int(sys.argv[3]); out=sys.argv[4]
    cols=tuple(sys.argv[5].split(',')) if len(sys.argv)>5 else ('final','m1','m2')
    crop_sheet(v,box,z,out,cols)
