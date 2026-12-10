import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality/tools')
from sheet import img, font
from PIL import Image, ImageDraw
def grid(keys, box, sc, out, step=10):
    x0,y0,x1,y1=box; w=(x1-x0)*sc; h=(y1-y0)*sc; L=34; T=22
    sh=Image.new('RGB',(len(keys)*(w+L)+L, h+T+20),(30,30,30)); d=ImageDraw.Draw(sh); f=font(11)
    for i,k in enumerate(keys):
        X=L+i*(w+L)
        c=img(k).crop(box).resize((w,h),Image.NEAREST); sh.paste(c,(X,T))
        d.text((X,3),f'{k} {box} x{sc}',fill=(255,255,0),font=font(14))
        for gx in range((x0//step+1)*step, x1, step):
            px=X+(gx-x0)*sc; d.line([(px,T),(px,T+h)],fill=(0,255,255) if gx%50==0 else (0,140,140),width=1)
            if gx%20==0: d.text((px-10,T+h+3),str(gx),fill=(255,255,255),font=f)
        for gy in range((y0//step+1)*step, y1, step):
            py=T+(gy-y0)*sc; d.line([(X,py),(X+w,py)],fill=(0,255,255) if gy%50==0 else (0,140,140),width=1)
            if gy%20==0: d.text((X-32,py-6),str(gy),fill=(255,255,255),font=f)
    sh.save(out); print(out, sh.size)
if __name__=='__main__':
    grid(sys.argv[1].split(','), tuple(int(v) for v in sys.argv[2].split(',')), int(sys.argv[3]), sys.argv[4])
