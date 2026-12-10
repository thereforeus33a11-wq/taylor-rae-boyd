import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'
F=S+'/chest_flat/final/'
def sbs(v,box,scale,name,boost=None):
    a=Image.open(O+f'clothed_{v}.png').convert('RGB').crop(box); b=Image.open(F+f'clothed_{v}.png').convert('RGB').crop(box)
    if boost:
        from PIL import ImageOps
        import numpy as np
        def bo(im):
            x=np.asarray(im).astype(float); x=np.clip(x*boost,0,255).astype('uint8'); return Image.fromarray(x)
        a=bo(a); b=bo(b)
    w,h=a.size; W,H=int(w*scale),int(h*scale)
    a=a.resize((W,H),Image.LANCZOS if scale<1 else Image.NEAREST); b=b.resize((W,H),Image.LANCZOS if scale<1 else Image.NEAREST)
    im=Image.new('RGB',(W*2+10,H),(255,0,0)); im.paste(a,(0,0)); im.paste(b,(W+10,0)); im.save(name)
for v in ['front','hisleft','hisright','back']:
    sbs(v,(0,0,1664,2496),0.3,f'full_{v}.png')
sbs('front',(600,560,1080,880),1.0,'front_chest_1x.png')
sbs('front',(600,560,1080,880),1.0,'front_chest_boost3.png',boost=3)
sbs('hisleft',(520,520,900,900),1.0,'hl_chest_1x.png')
sbs('hisright',(780,500,1120,880),1.0,'hr_chest_1x.png')
sbs('front',(630,620,780,850),2.0,'front_L2x.png')
sbs('front',(900,620,1050,850),2.0,'front_R2x.png')
sbs('front',(860,650,940,700),6.0,'front_tick6x.png')
sbs('front',(860,650,940,700),6.0,'front_tick6x_boost.png',boost=2.5)
sbs('hisleft',(600,580,840,720),2.5,'hl_top2x.png')
sbs('hisleft',(600,700,840,860),2.5,'hl_bot2x.png')
sbs('hisright',(840,550,1080,690),2.5,'hr_top2x.png')
sbs('hisright',(840,680,1080,840),2.5,'hr_bot2x.png')
sbs('hisright',(840,560,1080,840),2.0,'hr_inner_boost4.png',boost=4)
sbs('hisleft',(600,580,840,860),2.0,'hl_inner_boost4.png',boost=4)
sbs('front',(640,730,760,840),4.0,'front_Lside4x.png')
sbs('front',(930,730,1050,840),4.0,'front_Rside4x.png')
sbs('front',(640,730,760,840),4.0,'front_Lside4x_boost.png',boost=4)
sbs('front',(930,730,1050,840),4.0,'front_Rside4x_boost.png',boost=4)
sbs('hisleft',(730,630,830,690),6.0,'hl_slits6x.png')
sbs('front',(700,650,1000,780),2.5,'front_print2x.png')
sbs('front',(680,770,1010,860),2.5,'front_hem2x.png')
sbs('front',(680,760,1010,840),3.0,'front_hem3x_boost.png',boost=4)
sbs('hisleft',(770,570,840,650),7.0,'hl_strand7x.png')
