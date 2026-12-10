"""master step 32: neck form line (bare, x 820-846 y 478-500) back to v14a darkness (the clean single line from the
neck pass came out brown, L~50 vs ink in v14a); same shape and width, highlight kept."""
from common import *
b=load('w/m31_b.png').astype(np.float32); L=lum(b)
P=np.array([(846,477),(840,484),(834,490),(828,495.5),(824,499)],np.float32)
from scipy.spatial import cKDTree
seg=[]
for i in range(len(P)-1):
    for t in np.linspace(0,1,40): seg.append(P[i]*(1-t)+P[i+1]*t)
d,_=cKDTree(np.array(seg)).query(np.c_[xx.ravel(),yy.ravel()]); d=d.reshape(L.shape)
band=(d<3.2)&box(818,476,850,502)
dark=band&(L<180)
valid=(d<7)&~dil(dark,1)&(L>=170)&(L<=226)&box(810,470,860,510)
S=harmonic_fill(b,dil(dark,1)&band,valid,iters=500)
Ls=lum(S)
a=np.clip((Ls-L)/np.maximum(Ls-14,1),0,1)
a2=np.clip(a*1.45,0,1)
# taper the boost toward the lower end (the line fades into the chest there)
t=np.clip((yy-494)/6,0,1); a2=a*t+a2*(1-t)
out=b.copy(); m=dark
out[m]=(S*(1-a2[...,None])+INK*a2[...,None])[m]
save(out,'w/m32_b.png')
