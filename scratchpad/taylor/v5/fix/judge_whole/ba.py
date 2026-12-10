import sys
from PIL import Image, ImageDraw
a=Image.open('Q13.png'); b=Image.open('FRONT_v6.png')
def ba(name,box,s,grid=None):
    x0,y0,x1,y1=box
    ca=a.crop(box).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>=4 else Image.LANCZOS)
    cb=b.crop(box).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST if s>=4 else Image.LANCZOS)
    W,H=ca.size
    out=Image.new('RGB',(W*2+10,H+16),'white')
    out.paste(ca,(0,16)); out.paste(cb,(W+10,16))
    d=ImageDraw.Draw(out)
    d.text((2,2),'Q13 %s'%(box,),fill='black'); d.text((W+12,2),'v6',fill='black')
    if grid:
        for gx in range((x0//grid+1)*grid,x1,grid):
            for off in (0,W+10):
                d.line([(off+(gx-x0)*s,16),(off+(gx-x0)*s,16+4)],fill='red')
                d.text((off+(gx-x0)*s+1,16+4),str(gx),fill='red')
        for gy in range((y0//grid+1)*grid,y1,grid):
            for off in (0,W+10):
                d.line([(off,16+(gy-y0)*s),(off+4,16+(gy-y0)*s)],fill='red')
                d.text((off+5,16+(gy-y0)*s-5),str(gy),fill='red')
    out.save('judge_whole/%s.png'%name)
if __name__=='__main__':
    n=sys.argv[1]; box=tuple(map(int,sys.argv[2:6])); s=int(sys.argv[6]); g=int(sys.argv[7]) if len(sys.argv)>7 else None
    ba(n,box,s,g)
