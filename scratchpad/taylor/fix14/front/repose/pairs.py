import sys
from PIL import Image, ImageDraw
def pairs(a,b,boxes,out,sc=3,maxw=1400):
    A=Image.open(a).convert('RGB'); B=Image.open(b).convert('RGB')
    rows=[]
    for bx in boxes:
        w=(bx[2]-bx[0])*sc; h=(bx[3]-bx[1])*sc
        r=Image.new('RGB',(2*w+10,h+14),'white')
        r.paste(A.crop(bx).resize((w,h),Image.NEAREST),(0,14)); r.paste(B.crop(bx).resize((w,h),Image.NEAREST),(w+10,14))
        ImageDraw.Draw(r).text((2,1),'%s  v13 | v14'%(bx,),fill=(200,0,0))
        rows.append(r)
    # pack rows into columns
    W=max(r.width for r in rows); H=sum(r.height+6 for r in rows)
    S=Image.new('RGB',(W,H),'white'); y=0
    for r in rows: S.paste(r,(0,y)); y+=r.height+6
    S.save(out)
if __name__=='__main__':
    boxes=[tuple(int(v) for v in s.split(',')) for s in sys.argv[5:]]
    pairs(sys.argv[1],sys.argv[2],boxes,sys.argv[3],int(sys.argv[4]))
