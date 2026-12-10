# s22d: the s22 hand boxes overlap the outer thigh edges: box L (x<=580) covered her-left thigh outline + rim band
# (y 1060-1335), box R (x>=1090) the outer anti-aliasing of her-right thigh outline (y 1200-1275). s22 composed v12
# pixels there (v12's thigh line sits 1-3 px off v13's) and the bare tan recolour bit blocky notches into the band.
# Put the thigh strips back exactly as they were before the hand work (stage s20c), both images.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s22c'); C0,B0=stage_load('s20c')
def bg_run_end(I,y,x0,x1):
    bg=isbg(I[y:y+1,x0:x1],8)[0]; xs=np.where(bg)[0]
    return x0+xs.max() if len(xs) else None
M=np.zeros(C.shape[:2],bool)
for y in range(1000,1340):
    g0=bg_run_end(C0,y,480,600); g1=bg_run_end(C,y,480,600)
    if g0 is None or g1 is None: continue
    lb=min(g0,g1)-3
    if lb<=580: M[y,lb:581]=True
M[1000:1340,1086:1101]=True
# only pixels that the hand work changed
chg=(np.abs(C-C0).max(2)>0)|(np.abs(B-B0).max(2)>0)
M&=chg
C2=C.copy(); B2=B.copy(); C2[M]=C0[M]; B2[M]=B0[M]
print('thigh-strip pixels restored:',int(M.sum()))
# her-left hip just under the shorts hem (x 576-612, y 1076-1112): skin, rim band and outline that v13 had identical in
# both images; earlier bare-only passes (hip band, flank edge) left the clothed copy with the old soft grey outline and
# the old band/tan corner. Copy the bare pixels there so both images show the same crisp skin.
c13,b13=load(P['c13']),load(P['b13'])
S=box(576,1076,612,1112)&(np.abs(c13-b13).max(2)<=2)&(np.abs(C2-B2).max(2)>2)
C2[S]=B2[S]; print('left hip pixels synced into clothed:',int(S.sum()))
# her-right waist just above the shorts waistband (x 985-1015, y 948-972): the bare flank band edge was smoothed (H3),
# the clothed copy still had the band widening into a vertical edge and a cream fleck in the hem corner. Same skin in
# both images -> copy the bare pixels above the waistband line; the anti-aliased row on the line is recoloured by unmixing.
nC=0
for x in range(985,1016):
    col=lum(C2[:,x:x+1])[:,0]
    ys=[y for y in range(956,980) if col[y]<90]
    if not ys: continue
    ht=ys[0]
    for y in range(948,ht-1):
        if np.abs(C2[y,x]-B2[y,x]).max()>2 and col[y]>=90 and not (C2[y,x,2]>C2[y,x,0]+10 and col[y]<150):
            C2[y,x]=B2[y,x]; nC+=1
    y=ht-1; go=C[y-1,x]; gn=C2[y-1,x]
    a=np.clip((lum(go[None,None])[0,0]-col[y])/max(lum(go[None,None])[0,0]-20,1),0,1)
    C2[y,x]=C2[y,x]+(1-a)*(gn-go)
print('right waist pixels synced into clothed:',nC)
# near-white flecks where the waistband line meets the outline, and one orange AA pixel on the line -> band / skin-ink mix
EDGE2=np.array([201,218,229.]); PALE=np.array([243,207,180.])
for (x,y) in ((1009,969),(1009,970),(1010,970)):
    l=lum(C2[y:y+1,x:x+1])[0,0]
    if l>205: C2[y,x]=EDGE2 if (x,y)!=(1009,969) else np.array([199,209,219.])
C2[965,999]=PALE
for (x,y) in ((1001,966),):
    l=lum(C2[y:y+1,x:x+1])[0,0]; a=np.clip((l-15)/(lum(PALE[None,None])[0,0]-15),0,1); C2[y,x]=PALE*a+INK*(1-a)
stage_save('s22d',C2,B2)
