import sys
from PIL import Image, ImageDraw
V14='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
def srcs(kind):
    return [('v14',V14+f'{kind}_v14.png'),('A',f'A/{kind}_v16face.png'),('B',f'B/{kind}_v16face.png'),('C',f'C/{kind}_v16face.png')]
def sheet(kind,box,scale,out,cols=4,axis=True):
    x0,y0,x1,y1=box
    ims=[]
    for name,p in srcs(kind):
        im=Image.open(p).convert('RGB').crop(box)
        im=im.resize(((x1-x0)*scale,(y1-y0)*scale),Image.NEAREST)
        d=ImageDraw.Draw(im)
        if axis and x0<800<x1:
            X=(800-x0)*scale+scale//2
            for yy in range(0,im.size[1],6): d.line([(X,yy),(X,yy+2)],fill=(0,255,0))
        d.rectangle([0,0,60,22],fill=(0,0,0)); d.text((4,4),name,fill=(255,255,255))
        ims.append(im)
    w,h=ims[0].size
    rows=(len(ims)+cols-1)//cols
    S=Image.new('RGB',(w*cols+8*(cols-1),h*rows+8*(rows-1)),(255,255,255))
    for i,im in enumerate(ims):
        S.paste(im,((i%cols)*(w+8),(i//cols)*(h+8)))
    S.save(out)
kind=sys.argv[1]; box=tuple(map(int,sys.argv[2:6])); scale=int(sys.argv[6]); out=sys.argv[7]; cols=int(sys.argv[8]) if len(sys.argv)>8 else 4
sheet(kind,box,scale,out,cols)
