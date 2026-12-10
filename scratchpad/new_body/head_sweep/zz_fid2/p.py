import sys
from PIL import Image, ImageDraw
names=sys.argv[3].split(',') if len(sys.argv)>3 else ['now','h08','h16','h21','h32','h44','hog']
ims={n:Image.open(n+'.png').convert('RGB') for n in names}
box=tuple(int(v) for v in sys.argv[1].split(',')); z=int(sys.argv[2])
w=(box[2]-box[0])*z; h=(box[3]-box[1])*z
cols=4 if len(names)>4 else len(names)
rows=(len(names)+cols-1)//cols
P=Image.new('RGB',(w*cols+10*cols,h*rows+10*rows),(40,40,40))
for i,n in enumerate(names):
    c=ims[n].crop(box).resize((w,h),Image.NEAREST)
    P.paste(c,((i%cols)*(w+10),(i//cols)*(h+10)))
    ImageDraw.Draw(P).text(((i%cols)*(w+10)+4,(i//cols)*(h+10)+4),n,fill=(0,255,0))
P.save(sys.argv[4] if len(sys.argv)>4 else 'zz_fid2/out.png')
