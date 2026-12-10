import sys, numpy as np
sys.path.insert(0,'../../tools')
import deflib as dl
from scipy import ndimage as ndi
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/'
a=dl.load_rgb(V+'bare_v14.png').astype(float); L=dl.luma(a); D=dl.darkness(L,9)
skin=dl.load_mask('../../tools/masks/herright_bare_skin.png')
for name,(x0,y0,x1,y1) in {'groin_crease':(945,1020,992,1190),'oblique':(925,860,965,1062),'underbust':(870,615,1000,662),'serratus':(865,685,925,750)}.items():
    reg=np.zeros(L.shape,bool); reg[y0:y1,x0:x1]=True; reg&=ndi.binary_erosion(skin,iterations=2)
    cand=(D>10)&reg
    lab,n=ndi.label(cand,np.ones((3,3))); sizes=ndi.sum(cand,lab,range(1,n+1)); k=np.argmax(sizes)+1; c=lab==k
    from skimage.morphology import skeletonize
    sk=skeletonize(c); ys,xs=np.nonzero(sk)
    # order along principal axis
    P=np.stack([xs,ys],1).astype(float); mu=P.mean(0); u=np.linalg.svd(P-mu)[2][0]; t=(P-mu)@u; o=np.argsort(t); P=P[o]; t=t[o]-t[o].min()
    # local coverage width: darkness sum across normal / local skin-ink diff
    nrm=np.array([-u[1],u[0]])
    cov=[]
    for p in P:
        s=np.arange(-6,6.01,0.25); q=p[None,:]+s[:,None]*nrm[None,:]
        Ls=ndi.map_coordinates(L,[q[:,1],q[:,0]],order=1)
        sk_l=np.percentile(Ls,90); cov.append(np.clip(sk_l-Ls,0,None).sum()*0.25/max(sk_l-9,20))
    cov=ndi.gaussian_filter1d(np.array(cov),2)
    pk=cov.max(); ln=t.max()
    def d80(c,tt):
        i=np.argmax(c>=0.8*pk); return tt[i]
    print(name,'len %.0f'%ln,'peak cov w %.2f at %.2f of length'%(pk,t[np.argmax(cov)]/ln),'dist to 80%% from start %.1f, from end %.1f'%(d80(cov,t),ln-t[len(t)-1-np.argmax(cov[::-1]>=0.8*pk)]),
          'ends start %.2f end %.2f'%(cov[0]/pk,cov[-1]/pk), 'ends px',P[0].astype(int).tolist(),P[-1].astype(int).tolist())
    print('   profile (every ~10%):',[round(float(cov[int(i)]),2) for i in np.linspace(0,len(cov)-1,11)])
