import sys
from PIL import Image
d='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review9/'
label=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]); mode=sys.argv[7] if len(sys.argv)>7 else 'L'
vers=sys.argv[8].split(',') if len(sys.argv)>8 else ['src','v8','v9']
ims=[Image.open(d+f'front_{v}.png').crop((x0,y0,x1,y1)) for v in vers]
w=int((x1-x0)*s); h=int((y1-y0)*s)
rs=Image.NEAREST if mode=='N' else Image.LANCZOS
ims=[im.resize((w,h),rs) for im in ims]
vertical = len(sys.argv)>9 and sys.argv[9]=='v'
if vertical:
    out=Image.new('RGB',(w,h*len(ims)+6*(len(ims)-1)),(255,0,255))
    for i,im in enumerate(ims): out.paste(im,(0,i*(h+6)))
else:
    out=Image.new('RGB',(w*len(ims)+6*(len(ims)-1),h),(255,0,255))
    for i,im in enumerate(ims): out.paste(im,(i*(w+6),0))
out.save(d+f'tmp_front_{label}.png'); print(out.size)
