import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
lum=lambda a:a@np.array([0.299,0.587,0.114])
hl=A(R+'fly_closed/final/clothed_hisleft.png'); hrn=A(R+'bulge_match/final/clothed_hisright.png',True); hro=A(R+'fly_closed/final/clothed_hisright.png',True)
ch=np.load('ch_hisright.npy')[:,::-1]
E=json.load(open('arm_edges.json'))
fr=lambda nm,y:E[nm]['front'][str(y)]; bk=lambda nm,y:E[nm]['back'][str(y)]
Ln=lum(hrn); Lo=lum(hro)
# seam: per column the first changed row in rows 815-870
steps=[];base=[];cols=[]
for x in range(868,946):
    c=np.nonzero(ch[815:880,x])[0]
    if not len(c): continue
    ys=815+c[0]
    yq=max(ys,830)
    if not (fr("hrn",yq)+5 < x < bk("hrn",yq)-5): continue
    up=Ln[ys-6:ys-1,x].mean(); dn=Ln[ys+6:ys+11,x].mean()
    upo=Lo[ys-6:ys-1,x].mean(); dno=Lo[ys+6:ys+11,x].mean()
    steps.append(dn-up); base.append(dno-upo); cols.append((x,ys))
steps=np.array(steps); base=np.array(base)
print('seam cols',len(steps),'first changed rows range',min(c[1] for c in cols),max(c[1] for c in cols))
print('per-column luma step (below-above, 11-row span) new: mean|.| %.2f mean %.2f ; same rows in old his-right (natural gradient): mean|.| %.2f mean %.2f'%(np.abs(steps).mean(),steps.mean(),np.abs(base).mean(),base.mean()))
# tighter: immediate 3 rows across the feathered band
# per-channel colour across seam
for nm,a in (('new',hrn),('old',hro)):
    up=np.array([a[ys-8:ys-1,x] .mean(0) for x,ys in cols]); dn=np.array([a[ys+6:ys+13,x].mean(0) for x,ys in cols])
    print(nm,'mean RGB above',up.mean(0).round(1),'below',dn.mean(0).round(1),'diff',(dn-up).mean(0).round(1))
# zoom image
x0,x1,y0,y1=850,965,795,880; s=6
def st(a): return np.clip((a-140)/(245-140)*255,0,255)
tiles=[st(hro[y0:y1,x0:x1]),st(hrn[y0:y1,x0:x1]),st(hl[y0:y1,x0-2:x1-2])]
W=(x1-x0)*s;H=(y1-y0)*s
out=Image.new('RGB',(W*3+20,H),(255,255,255))
for i,t in enumerate(tiles):
    im=Image.fromarray(t.astype(np.uint8)).resize((W,H),Image.NEAREST); d=ImageDraw.Draw(im)
    for y in range(800,880,10):
        yy=(y-y0)*s; d.line([(0,yy),(10,yy)],fill=(0,0,255),width=2); d.text((12,yy-6),str(y),fill=(0,0,255))
    out.paste(im,(i*(W+10),0))
out.save('seam_zoom.png'); print(out.size)
