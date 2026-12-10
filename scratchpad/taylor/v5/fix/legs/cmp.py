import sys
from PIL import Image
sys.path.insert(0,'.')
from grid import crop_grid
def cmp(a,b,box,scale,out,step=10,lab=50):
    crop_grid(a,*box,scale,'/tmp/_ca.png',step,lab); crop_grid(b,*box,scale,'/tmp/_cb.png',step,lab)
    A=Image.open('/tmp/_ca.png'); B=Image.open('/tmp/_cb.png')
    if A.width>A.height*1.2:
        C=Image.new('RGB',(A.width,A.height*2+10),'white'); C.paste(A,(0,0)); C.paste(B,(0,A.height+10))
    else:
        C=Image.new('RGB',(A.width*2+10,A.height),'white'); C.paste(A,(0,0)); C.paste(B,(A.width+10,0))
    C.save(out)
if __name__=='__main__':
    a=sys.argv; cmp(a[1],a[2],tuple(map(int,a[3:7])),int(a[7]),a[8],*(map(int,a[9:11]) if len(a)>9 else ()))
