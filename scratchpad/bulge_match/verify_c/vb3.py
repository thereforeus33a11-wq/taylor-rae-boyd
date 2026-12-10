import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1] if m else a
lum=lambda a:a@np.array([0.299,0.587,0.114])
o=lum(A(R+'fly_closed/final/clothed_hisleft.png')); n=lum(A(R+'bulge_match/final/clothed_hisleft.png'))
E=np.load('bulge_edges.npz'); rows=E['rows']
en=E['hl1A']; eo=E['hl0A']
def ring(l,e,y0,y1):
    out=[]
    for y in range(y0,y1+1):
        ex=e[y-rows[0]]
        # ring: px whose centre is 1..6 px in front of the 50% crossing
        xs=np.arange(int(np.floor(ex-6)),int(np.floor(ex-1))+1)
        xs=xs[(ex-xs>=1)&(ex-xs<=6)]
        bg=l[y,int(ex-20):int(ex-10)+1].mean()
        out.append(l[y,xs].mean()-bg)
    return np.array(out)
rn=ring(n,en,1181,1292); ro=ring(o,eo,1181,1292)
print('5a ring - bg (new): mean %.2f, min %.2f max %.2f'%(rn.mean(),rn.min(),rn.max()))
for i in range(0,len(rn),10): print('  rows',1181+i,'-',min(1181+i+9,1292),'new %.2f'%rn[i:i+10].mean(),'old(own edge) %.2f'%ro[i:i+10].mean())
# same ring definition on pure background check: shift the new ring position on the OLD image (same pixels)
rs=[]
for y in range(1181,1293):
    ex=en[y-rows[0]]; xs=np.arange(int(np.floor(ex-6)),int(np.floor(ex-1))+1); xs=xs[(ex-xs>=1)&(ex-xs<=6)]
    rs.append(n[y,xs].mean()-o[y,xs].mean())
rs=np.array(rs); print('ring pixels new - old (same pixels): mean %.2f, max|.| %.2f'%(rs.mean(),np.abs(rs).max()))
# halo: any ring px lighter than bg by >? 
# 5b Sobel across feathers
mk=np.asarray(Image.open(R+'bulge_match/check/bulge_mask_hisleft.png'))>127
wt=np.asarray(Image.open(R+'bulge_match/check/bulge_weight_hisleft.png')).astype(float)/255
print('weight unique count',len(np.unique(wt)), 'min',wt[mk].min(),'max',wt.max())
sx=ndi.sobel(n,1); sy=ndi.sobel(n,0); sob=np.hypot(sx,sy)/8
feather=(wt>0.05)&(wt<0.95)
# exclude outline area: px within 4 of new edge
X=np.arange(1664)[None,:]; ed=np.full((2496,1),1e9); ed[rows,0]=en
nearedge=np.abs(X-ed)<=5
for nm,(y0,y1) in {'top':(1180,1192),'back':(1193,1289),'bottom':(1290,1302)}.items():
    f=feather.copy(); f[:y0]=0; f[y1+1:]=0; f&=~nearedge
    print('5b feather',nm,'n',f.sum(),'mean|sobel| %.2f'%sob[f].mean() if f.sum() else '')
# his-left denim p90 in surrounding denim: rows 1150-1340, x 690-760, outside mask, excluding rips (skin red) and bright lines
a=A(R+'bulge_match/final/clothed_hisleft.png')
den=np.zeros_like(mk); den[1150:1341,690:761]=1; den&=~ndi.binary_dilation(mk,iterations=2); den&= (lum(a)<60)
print('his-left denim |sobel| p90 %.2f (n %d)'%(np.percentile(sob[den],90),den.sum()))
# compare with seams: mean sobel in the same feather px in old image
for nm,(y0,y1) in {'top':(1180,1192),'back':(1193,1289),'bottom':(1290,1302)}.items():
    f=feather.copy(); f[:y0]=0; f[y1+1:]=0; f&=~nearedge
    so=np.hypot(ndi.sobel(o,1),ndi.sobel(o,0))/8
    print('   old image same px %s: %.2f'%(nm,so[f].mean()))
