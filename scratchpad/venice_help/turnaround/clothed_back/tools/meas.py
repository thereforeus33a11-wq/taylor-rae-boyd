import sys, numpy as np
from PIL import Image
# figure mask: pixels differing from local bg (grey) by colour distance; report top/bottom and widths of the central run
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(1664,2496): im=im.resize((1664,2496))
    return np.asarray(im).astype(int)
def central_run(row, cx):
    if not row[cx]:
        # search nearest true
        xs=np.where(row)[0]
        if len(xs)==0: return None
        cx=xs[np.argmin(abs(xs-cx))]
    l=cx
    while l>0 and row[l-1]: l-=1
    r=cx
    while r<len(row)-1 and row[r+1]: r+=1
    return l,r
for p in sys.argv[1:]:
    a=load(p); bg=np.median(np.concatenate([a[:40,:40].reshape(-1,3),a[:40,-40:].reshape(-1,3),a[1200:1240,:30].reshape(-1,3),a[1200:1240,-30:].reshape(-1,3)]),0)
    d=np.abs(a-bg).sum(2); m=d>40
    # close small gaps horizontally
    rows=np.where(m[:, 300:1360].sum(1)>6)[0]; top, bot=rows[0], rows[-1]
    dark=a.sum(2)<200
    out=[]
    for y in [900, 950, 1000, 1050, 1100,1150,1200,1250,1285,1320,1400,1500,1600,1700,1800,1900]:
        row=dark[y]; xs=np.where(row[500:1170])[0]+500
        if len(xs): out.append(f'{y}:{xs.min()}-{xs.max()}({xs.max()-xs.min()})')
    print(p.split('/')[-1], 'bg', bg.astype(int), 'top', top, 'bot', bot, 'h', bot-top)
    print('  dark extents', ' '.join(out))
