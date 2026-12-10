import sys, numpy as np
from PIL import Image, ImageDraw
SRC='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
def bbox(im):
    a=np.asarray(im.convert('RGB')).astype(int)
    bg=np.median(a,axis=1,keepdims=True)
    d=np.abs(a-bg).sum(2)>75
    d[:20]=0; d[-20:]=0; d[:,:20]=0; d[:,-20:]=0
    rows=np.where(d.sum(1)>8)[0]; cols=np.where(d.sum(0)>8)[0]
    return cols[0],rows[0],cols[-1],rows[-1]
def fig(path,H=1600):
    im=Image.open(path).convert('RGB'); x0,y0,x1,y1=bbox(im)
    c=im.crop((max(0,x0-30),y0,min(im.size[0],x1+30),y1+1)); s=H/c.size[1]
    return c.resize((round(c.size[0]*s),H)), (x0,y0,x1,y1), im.size
out=sys.argv[1]; paths=[SRC]+sys.argv[2:]
figs=[fig(p) for p in paths]
W=sum(f[0].size[0] for f in figs)+40*len(figs); sheet=Image.new('RGB',(W,1700),(255,255,255)); d=ImageDraw.Draw(sheet)
x=20
for (f,bb,sz),p in zip(figs,paths):
    sheet.paste(f,(x,60)); d.text((x,10),p.split('/')[-1]+f' bb={bb} sz={sz}',fill=(0,0,0)); x+=f.size[0]+40
# landmark lines (fraction of figure height from canon: chin 0.18, shoulder, waist, crotch, knee, boot collar)
H=1600
for fr,lab in [(0.18,'chin'),(0.215,'shoulder'),(0.33,'chest'),(0.405,'waist/hem'),(0.43,'navel'),(0.51,'hips/fly'),(0.515,'crotch'),(0.69,'knee'),(0.81,'boot collar')]:
    y=60+int(fr*H); d.line([(0,y),(W,y)],fill=(255,0,0),width=1); d.text((2,y-12),lab,fill=(255,0,0))
sheet.save(out); print([ (p.split('/')[-1], f[1]) for f,p in zip(figs,paths)])
