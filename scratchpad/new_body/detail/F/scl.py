import sys,numpy as np; from PIL import Image
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/E/code'); from geom import EYES
def cnt(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); R,G,B=a[...,0],a[...,1],a[...,2]
    L=.3*R+.59*G+.11*B; gr=(G+1)/(R+1); sat=a.max(-1)-a.min(-1)
    iris=((gr<0.3)&(L<175))|((R-G>65)&(L<190)); scl=(L>=95)&(sat<26)&~iris
    out={}
    for e,E in EYES.items():
        x0,x1,y0,y1=E['box']; top,bot=E['top'],E['bot']
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1]; yt=np.interp(xx,top[:,0],top[:,1]); yb=np.interp(xx,bot[:,0],bot[:,1])
        inside=(xx>=top[0,0])&(xx<=top[-1,0])&(yy>=yt-3)&(yy<=yb+2)
        s=scl[y0:y1+1,x0:x1+1]&inside
        out[e]=int(s.sum())
        # mean L of band region for R
    b=a[337:342,884:903]; out['band_maxL']=round(float((.3*b[...,0]+.59*b[...,1]+.11*b[...,2]).max()),1); out['band_meanL']=round(float((.3*b[...,0]+.59*b[...,1]+.11*b[...,2]).mean()),1)
    return out
for p in sys.argv[1:]: print(p,cnt(p))
