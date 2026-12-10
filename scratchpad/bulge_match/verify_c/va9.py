import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
hrn=A(R+'bulge_match/final/clothed_hisright.png',True); hro=A(R+'fly_closed/final/clothed_hisright.png',True); hl=A(R+'fly_closed/final/clothed_hisleft.png')
S=np.zeros_like(hl); S[:,2:]=hl[:,:-2]
L=hrn@[0.299,0.587,0.114]
ch=np.load('ch_hisright.npy')[:,::-1]; core=np.load('arm_core.npy')
# full new arm region incl. outline: core dilated 3
armr=ndi.binary_dilation(core,iterations=3)
# above row 900 core not defined; treat the arm above 900 via edges json
import json; E=json.load(open('arm_edges.json'))
for y in range(830,900):
    f=E['hrn']['front'][str(y)]; b=E['hrn']['back'][str(y)]; armr[y,int(f)-3:int(b)+4]=True
reb=ch&~armr
print('rebuilt px (changed, outside new arm+3px):',reb.sum())
untouched=~ch
# expectation: normalized convolution of untouched px excluding the arm region
w=(untouched&~armr).astype(float)
def expect(sig):
    num=ndi.gaussian_filter(L*w,sig); den=ndi.gaussian_filter(w,sig); return num/np.maximum(den,1e-6)
EX=expect(5)
m5=ndi.uniform_filter(L,5)
hp=L-ndi.gaussian_filter(L,1.5)
sob=np.hypot(ndi.sobel(L,0),ndi.sobel(L,1))/8
# drawn lines in new image: strong local minima/maxima -> px with |hp|>8 dilated 2
lines=ndi.binary_dilation(np.abs(L-ndi.gaussian_filter(L,3))>10,iterations=2)
zones={'Z1 waist':(885,1028,840,882),'Z2 band':(1013,1111,830,880),'Z3 hip':(1100,1300,785,885),'Z4 band':(1296,1322,790,835)}
for nm,(y0,y1,x0,x1) in zones.items():
    z=np.zeros_like(ch); z[y0:y1,x0:x1]=1
    zz=reb&z
    if zz.sum()==0: print(nm,'no rebuilt px'); continue
    zl=zz&~lines
    d=np.abs(m5-EX)[zl]
    ring=ndi.binary_dilation(zz,iterations=10)&~ndi.binary_dilation(zz,iterations=1)&untouched&~armr
    g_z=np.median(np.abs(hp[zz&~lines])); g_r=np.median(np.abs(hp[ring&~lines]))
    bnd=ndi.binary_dilation(zz,iterations=1)&~ndi.binary_erosion(zz,iterations=1)&~armr&~lines
    print('%-9s px %5d | 5x5 mean vs ring expectation (off lines, n %d): median %.1f, p95 %.1f, %%<=8 %.0f%% | grain (median|hp|) zone %.2f ring %.2f ratio %.2f | boundary |sobel| %.2f ring %.2f ratio %.2f'%(
        nm,zz.sum(),zl.sum(),np.median(d),np.percentile(d,95),100*(d<=8).mean(),g_z,g_r,g_z/g_r,sob[bnd].mean(),sob[ring&~lines].mean(),sob[bnd].mean()/sob[ring&~lines].mean()))
