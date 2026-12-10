"""Profile each stroke of the strokes JSON along its centerline on v14 and on the composite.
Darkness = grey closing(13) of luma - luma. Per sample: peak darkness on the normal (+-3 px), integral
(sum of darkness on +-4 px, ~ coverage*contrast), FWHM.  Writes a CSV-ish text and a PNG plot."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/front'; R=D+'/review_r0_quality'
def luma(p):
    a=np.array(Image.open(p).convert('RGB')).astype(float)
    return a@[0.299,0.587,0.114]
def curve(pts,n):
    pts=np.array(pts,float)
    if len(pts)<4:
        t=np.linspace(0,1,len(pts)); tt=np.linspace(0,1,n)
        return np.c_[np.interp(tt,t,pts[:,0]),np.interp(tt,t,pts[:,1])]
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]
    tck,u=splprep([pts[:,0],pts[:,1]],u=d/d[-1],s=0,k=3)
    x,y=splev(np.linspace(0,1,n),tck); return np.c_[x,y]
def run(kind,names):
    j=json.load(open(f'{D}/{kind}_strokes.json')); items={it['name']:it for it in j['items']}
    res={}
    for v,p in [('v14',f'{T}/fix14/front/{kind}_v14.png'),('new',f'{D}/{kind}_v16defs.png')]:
        L=luma(p); C=ndi.grey_closing(L,size=(13,13)); Dk=np.clip(C-L,0,None)
        for nm in names:
            it=items[nm]; pts=np.array(it['points'],float)
            length=np.hypot(*np.diff(pts,axis=0).T).sum(); n=int(length*2)+1
            c=curve(pts,n); tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9
            nrm=np.c_[-tg[:,1],tg[:,0]]
            offs=np.linspace(-4,4,33)
            X=c[:,0][:,None]+nrm[:,0][:,None]*offs[None]; Y=c[:,1][:,None]+nrm[:,1][:,None]*offs[None]
            prof=ndi.map_coordinates(Dk,[Y,X],order=1)
            pk=prof.max(1); integ=prof.sum(1)*(offs[1]-offs[0])
            fw=[]
            for r in prof:
                m=r.max()
                if m<8: fw.append(0); continue
                above=np.where(r>=m/2)[0]; fw.append((above[-1]-above[0]+1)*(offs[1]-offs[0]))
            res[v,nm]=dict(c=c,pk=pk,integ=integ,fw=np.array(fw),s=np.arange(n)/2.0)
    return res
if __name__=='__main__':
    kind=sys.argv[1]; names=sys.argv[2].split(','); tag=sys.argv[3]
    res=run(kind,names)
    # plot
    H=170; W=900
    img=Image.new('RGB',(W,len(names)*(3*H+30)+10),'white'); d=ImageDraw.Draw(img)
    y0=5
    for nm in names:
        a=res['v14',nm]; b=res['new',nm]; n=len(a['s'])
        d.text((5,y0),f'{kind} {nm}: length {a["s"][-1]:.0f}px  start {a["c"][0].round(1)} end {a["c"][-1].round(1)}  (grey v14, red new)',fill='black'); y0+=14
        for key,scale,lab in [('pk',200,'peak dark'),('integ',500,'integral'),('fw',5,'FWHM px')]:
            d.rectangle([40,y0,W-10,y0+H-10],outline=(200,200,200))
            d.text((2,y0),lab,fill='black')
            for g in range(1,5):
                yy=y0+H-10-(H-10)*g/4; d.line([40,yy,W-10,yy],fill=(235,235,235)); d.text((2,yy-5),f'{scale*g/4:g}',fill=(120,120,120))
            for arr,col in [(a[key],(150,150,150)),(b[key],(220,0,0))]:
                xs=40+(W-50)*np.arange(n)/max(n-1,1); ys=y0+H-10-(H-10)*np.clip(arr/scale,0,1)
                d.line(list(zip(xs,ys)),fill=col,width=1)
            # tick every 10 px along with y coordinate
            for i in range(0,n,20):
                xx=40+(W-50)*i/max(n-1,1); d.line([xx,y0+H-10,xx,y0+H-6],fill='black')
                if key=='fw': d.text((xx-8,y0+H-6),f'{int(a["c"][i][1])}',fill=(0,0,160))
            y0+=H
        y0+=16
    img.save(f'{R}/{tag}.png'); print(f'{R}/{tag}.png')
    for nm in names:
        b=res['new',nm]; a=res['v14',nm]
        print(nm)
        for i in range(0,len(b['s']),6):
            print(f"  s{b['s'][i]:6.1f} xy({b['c'][i][0]:.1f},{b['c'][i][1]:.1f}) v14 pk{a['pk'][i]:5.0f} int{a['integ'][i]:6.0f} | new pk{b['pk'][i]:5.0f} int{b['integ'][i]:6.0f} fw{b['fw'][i]:.2f}")
