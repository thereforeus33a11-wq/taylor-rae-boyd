import sys,os,io,numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/decoys/r2')
os.chdir('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/decoys/work')
import comp_r2 as c
S=c.S
def meas(a):
    im=Image.fromarray(a.astype(np.uint8)).resize((832,1248),Image.LANCZOS); s=np.asarray(im).astype(int)
    out=[]
    for (y,x) in [(20,20),(20,620),(1000,20),(1000,640)]:
        p=s[y:y+200,x:x+180]; out.append(((p[...,1]==p[...,2]).mean(),(np.diff(p[...,1],axis=1)==0).mean(),p[...,1].std()))
    b=io.BytesIO(); im.crop((0,0,180,1248)).save(b,'PNG')
    return np.array(out).mean(0).round(3), len(b.getvalue())
T=np.asarray(Image.open(f'{S}/test/T0.png').convert('RGB'))
print('T0',meas(T))
field,sd,chan,fr,lp=c.bg_psd(); print('sd',sd,'chan',chan)
for k,sig,pd in [(0.62,0.8,0.03),(0.65,1.0,0.03),(0.6,1.0,0.03),(0.66,0.8,0.035)]:
    rng=np.random.default_rng(5)
    fy=np.fft.fftfreq(c.H)[:,None]; fx=np.fft.fftfreq(c.W)[None,:]; r=np.hypot(fy,fx)
    amp=np.sqrt(np.exp(np.interp(r,fr,lp))); amp[0,0]=0
    n=np.real(np.fft.ifft2(np.fft.fft2(rng.normal(0,1,(c.H,c.W)))*amp)); n/=n.std()
    n=n+0.45*c.smooth_field((c.H,c.W),40,rng)
    if sig: n=nd.gaussian_filter(n,sig)
    n*=k*sd/n.std()
    grey=np.round(field+n+chan[:2].mean()); bd=rng.random(grey.shape)<pd
    a=np.clip(np.stack([grey,grey,grey-bd],-1),0,255)
    print(k,sig,pd,meas(a))
