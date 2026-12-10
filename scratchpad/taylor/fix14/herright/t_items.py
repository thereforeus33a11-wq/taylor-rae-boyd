# per-item verification sheets: every review13 box, v13 | v14 side by side (3-4x where it fits)
import sys, re; sys.path.insert(0,'tools')
from lib14 import *
from PIL import Image, ImageDraw
F13='../../fix13/herright/'
cur={'clothed':load(sys.argv[1]),'bare':load(sys.argv[2])}
old={'clothed':load(F13+'clothed_v13.png'),'bare':load(F13+'bare_v13.png')}
items=[]
for i,line in enumerate(open('review13_findings.md'),1):
    m=re.search(r'\[(clothed|bare)_v13\.png box \[(\d+), (\d+), (\d+), (\d+)\]\]',line)
    if m: items.append((i,m.group(1),*map(int,m.groups()[1:])))
tiles=[]
for (ln,im,x0,y0,x1,y1) in items:
    p=8; x0=max(0,x0-p); y0=max(0,y0-p); x1=min(W,x1+p); y1=min(H,y1+p)
    sc=max(1,min(4,int(260/max(x1-x0,y1-y0))))
    def t(I): return Image.fromarray(np.clip(I[y0:y1,x0:x1]+.5,0,255).astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    a=t(old[im]); b=t(cur[im])
    T=Image.new('RGB',(a.width*2+6,a.height+14),(255,0,255)); T.paste(a,(0,14)); T.paste(b,(a.width+6,14))
    ImageDraw.Draw(T).text((2,1),'L%d %s %dx'%(ln,im[0].upper(),sc),fill='white')
    tiles.append(T)
def montage(ts,out,maxw=1560):
    rows=[];row=[];w=0
    for im in ts:
        if w+im.width>maxw and row: rows.append(row); row=[]; w=0
        row.append(im); w+=im.width+4
    if row: rows.append(row)
    Hh=sum(max(i.height for i in r)+4 for r in rows); Ww=max(sum(i.width+4 for i in r) for r in rows)
    M=Image.new('RGB',(Ww,Hh),(40,40,40)); y=0
    for r in rows:
        x=0
        for i in r: M.paste(i,(x,y)); x+=i.width+4
        y+=max(i.height for i in r)+4
    M.save(out); return M.size
k=0; batch=[]; hsum=0
import os; os.makedirs(sys.argv[3],exist_ok=True)
for T in tiles:
    batch.append(T)
    if len(batch)==8:
        print(sys.argv[3]+'/it%02d.png'%k, montage(batch,sys.argv[3]+'/it%02d.png'%k)); k+=1; batch=[]
if batch: print(sys.argv[3]+'/it%02d.png'%k, montage(batch,sys.argv[3]+'/it%02d.png'%k))
print(len(items),'items')
