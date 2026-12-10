import sys,glob
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/'
src=sys.argv[1]; d=sys.argv[2]; box=tuple(map(int,sys.argv[3].split(','))); Z=int(sys.argv[4]); out=sys.argv[5]
names=['input (bicubic 2x)']+[f for f in sorted(glob.glob(d+'/*.png'))]
x0,y0,x1,y1=box; w,h=(x1-x0)*Z,(y1-y0)*Z
cols=3; rows=(len(names)+cols-1)//cols
sheet=Image.new('RGB',(cols*(w+6),rows*(h+22)),(255,255,255)); dr=ImageDraw.Draw(sheet)
inp=Image.open(src).convert('RGB')
for i,n in enumerate(names):
    if i==0: im=inp.resize((inp.width*2,inp.height*2),Image.BICUBIC); lab=n
    else: im=Image.open(n); lab=n.split('/')[-1][:-4]
    c=im.crop((x0*2,y0*2,x1*2,y1*2)).resize((w,h),Image.NEAREST)
    X=(i%cols)*(w+6); Y=(i//cols)*(h+22)
    sheet.paste(c,(X,Y+20)); dr.text((X+2,Y+4),lab,fill=(0,0,0))
sheet.save(out)
