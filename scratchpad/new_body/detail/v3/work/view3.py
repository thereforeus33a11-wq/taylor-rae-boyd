import sys
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail'
# usage: view3.py name x0 y0 x1 y1 scale resample(n|l) file...
name=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); rs=Image.NEAREST if sys.argv[7]=='n' else Image.LANCZOS
fs=sys.argv[8:]; w,h=int((x1-x0)*sc),int((y1-y0)*sc)
vert='--h' not in name
parts=[Image.open(f).convert('RGB').crop((x0,y0,x1,y1)).resize((w,h),rs) for f in fs]
if vert:
    c=Image.new('RGB',(w,h*len(parts)+6*(len(parts)-1)),(255,255,255))
    for i,p in enumerate(parts): c.paste(p,(0,i*(h+6)))
else:
    c=Image.new('RGB',(w*len(parts)+6*(len(parts)-1),h),(255,255,255))
    for i,p in enumerate(parts): c.paste(p,(i*(w+6),0))
c.save(name.replace('--h',''))
