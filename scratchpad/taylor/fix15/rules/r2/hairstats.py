import sys, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/rules')
from probe import classes
from PIL import Image
def ld(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)
def labhue(a):
    lab=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2LAB).astype(float)
    A=lab[...,1]-128; B=lab[...,2]-128
    return np.degrees(np.arctan2(B,A)), np.hypot(A,B), lab[...,0]*100/255
def stat(name,a,box):
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1]
    pale,tan,ink,fg=classes(s)
    h,c,L=labhue(s)
    gr=s[...,1]/np.maximum(s[...,0],1)
    sk=pale|tan
    print(f'{name} box {box}: skin-class share {sk.mean():.3f} (pale {pale.mean():.3f}, tan {tan.mean():.3f})')
    if sk.any():
        print(f'   in skin-class: hue p5/p50/p95 {np.percentile(h[sk],[5,50,95]).round(1)}  G/R p5/50/95 {np.percentile(gr[sk],[5,50,95]).round(3)}  chroma p50 {np.median(c[sk]):.1f}')
I='inputs'
stat('back hair', ld(f'{I}/back/bare_v14clean.png'), (700,200,960,800))
stat('back hair clothed', ld(f'{I}/back/clothed_v14clean.png'), (700,200,960,800))
stat('front hair L', ld(f'{I}/front/bare_v14clean.png'), (560,250,640,560))
stat('herleft hair', ld(f'{I}/herleft/bare_v14clean.png'), (820,200,960,500))
stat('back pale band (bare)', ld(f'{I}/back/bare_v14clean.png'), (700,1000,780,1060))
stat('back pale band 2', ld(f'{I}/back/bare_v14clean.png'), (880,1000,960,1060))
stat('front pale under shorts', ld(f'{I}/front/bare_v14clean.png'), (650,1060,760,1150))
stat('front tan thigh', ld(f'{I}/front/bare_v14clean.png'), (640,1250,740,1400))
stat('herleft pale', ld(f'{I}/herleft/bare_v14clean.png'), (720,1020,830,1090))
stat('front tuft', ld(f'{I}/front/bare_v14clean.png'), (770,980,830,1030))
