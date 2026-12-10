# guard.py C B : regression guard vs v13 (ink lightening, silhouette shift, stray specks in background)
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
from scipy import ndimage as ndi
HANDS=box(300,990,600,1345)|box(1070,990,1360,1345)
def outside(img):
    bgpx=isbg(img,10)
    n,lab=cv2.connectedComponents(bgpx.astype(np.uint8),connectivity=4)
    border=np.zeros_like(bgpx); border[0,:]=border[-1,:]=border[:,0]=border[:,-1]=True
    ids=np.unique(lab[bgpx&border]); ids=ids[ids>0]
    return np.isin(lab,ids)
def specks(img):
    fg=~isbg(img,6)
    n,lab,st,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8),connectivity=8)
    big=np.argmax(st[1:,4])+1
    return [tuple(int(v) for v in st[i]) for i in range(1,n) if i!=big]
for tag,new,old in (('clothed',load(sys.argv[1]),load(P['c13'])),('bare',load(sys.argv[2]),load(P['b13']))):
    ln,lo=lum(new),lum(old)
    # 1. ink lightening: v13 ink (lum<70) now >35 lighter
    m=(lo<70)&(ln>lo+35)
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
    big=[tuple(st[i]) for i in range(1,n) if st[i][4]>=6]
    inh=[b for b in big if HANDS[b[1]+b[3]//2,b[0]+b[2]//2]]
    oth=[b for b in big if not HANDS[b[1]+b[3]//2,b[0]+b[2]//2]]
    print(tag,'ink-lightened comps>=6px: hands',len(inh),'elsewhere',len(oth))
    for b in oth[:25]: print('   ',b)
    # 2. silhouette
    on,oo=outside(new),outside(old)
    fig_n,fig_o=~on,~oo
    dn=ndi.distance_transform_edt(~fig_o); do=ndi.distance_transform_edt(~fig_n)
    grow=fig_n&~fig_o; shrink=fig_o&~fig_n
    g3=grow&(dn>3); s3=shrink&(do>3)
    print(tag,'silhouette px grown',int(grow.sum()),'shrunk',int(shrink.sum()),'>3px grown',int(g3.sum()),'>3px shrunk',int(s3.sum()))
    for mm,nm in ((g3,'grow'),(s3,'shrink')):
        n,lab,st,_=cv2.connectedComponentsWithStats(mm.astype(np.uint8))
        for i in range(1,min(n,12)): print('    ',nm,tuple(st[i]))
    # 3. stray specks: anything not BG that is not part of the main figure
    sn,so=specks(new),specks(old)
    print(tag,'stray non-BG components: new',len(sn),'v13',len(so)); 
    for t in sn[:15]: print('    ',t)
    # figure components
    fl=(lum(new)<150)|(~isbg(new,12))
    n,lab,st,_=cv2.connectedComponentsWithStats(fl.astype(np.uint8))
    comps=[tuple(st[i]) for i in range(1,n) if st[i][4]>=3]
    print(tag,'dark/coloured components >=3px:',len(comps),[c for c in comps if c[4]<500][:10])
# 4. C/B: skin visible in clothed should match bare outside clothing (report max diff by area)
C,B=load(sys.argv[1]),load(sys.argv[2]); c13,b13=load(P['c13']),load(P['b13'])
same13=np.abs(c13-b13).max(2)<=2; d=np.abs(C-B).max(2)
newdiff=same13&(d>6)
n,lab,st,_=cv2.connectedComponentsWithStats(newdiff.astype(np.uint8))
cs=sorted([tuple(st[i]) for i in range(1,n)],key=lambda t:-t[4])
print('C/B new differences where v13 had C==B:',int(newdiff.sum()),'px; biggest',cs[:12])
