import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C
from PIL import Image
def cmp(view, other, box, z, out):
    a=Image.fromarray(C.load_canon(view)); b=Image.open(other).convert('RGB')
    x0,y0,x1,y1=box; w,h=(x1-x0)*z,(y1-y0)*z
    s=Image.new('RGB',(w*2+8,h),'white')
    s.paste(a.crop(box).resize((w,h),Image.LANCZOS),(0,0)); s.paste(b.crop(box).resize((w,h),Image.LANCZOS),(w+8,0))
    C.save_any(s,out)
if __name__=='__main__':
    v,o,box,z,out=sys.argv[1],sys.argv[2],tuple(map(int,sys.argv[3].split(','))),int(sys.argv[4]),sys.argv[5]
    cmp(v,o,box,z,out)
