import numpy as np, math
from PIL import Image
from scipy import ndimage as nd
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
P={'base':S+'/fly_closed/final/clothed_front.png','A':S+'/v3/level/A/front.png','B':S+'/v3/level/B/front.png'}
for k,p in P.items():
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    R,G,B=a[...,0],a[...,1],a[...,2]; L=0.299*R+0.587*G+0.114*B
    skin=(R-B>18)&(L>110)&(R>150)
    skin=nd.binary_closing(skin,iterations=3)
    rows=[]
    for y in range(400,506,3):
        row=skin[y]
        lb,n=nd.label(row)
        c=lb[848]
        if c==0:
            # nearest
            xs=np.nonzero(row[800:900])[0]
            if len(xs)==0: continue
            c=lb[800+xs[np.argmin(abs(xs-48))]]
        xs=np.nonzero(lb==c)[0]
        rows.append((y,xs.min(),xs.max(),(xs.min()+xs.max())/2,xs.max()-xs.min()))
    print('==',k)
    for r in rows: print('  y%d  L%d R%d  mid %.1f  w %d'%r)
    # features
    sub=(slice(395,500),slice(790,910))
    Ls=L[sub]; 
    # bites: black blobs L<40 in y 455-485
    yy,xx=np.mgrid[395:500,790:910]
    d=(Ls<45)&(yy>458)&(yy<490)
    lb,n=nd.label(d); bites=[]
    for j in range(1,n+1):
        m=lb==j
        if m.sum()>15: bites.append((xx[m].mean(),yy[m].mean(),m.sum()))
    # nose glint: brightest small in y 400-430
    g=np.where((yy>400)&(yy<435),Ls,0); i=np.unravel_index(np.argmax(g),g.shape); glint=(xx[i],yy[i])
    gm=(g>g.max()-30); glint=(xx[gm].mean(),yy[gm].mean())
    # septum ring: silver pixels low sat L 150-240 & |R-B|<15 in y 418-450
    Rs,Bs,Gs=R[sub],B[sub],G[sub]
    ring=(abs(Rs-Bs)<14)&(abs(Rs-Gs)<14)&(Ls>120)&(yy>418)&(yy<455)&(Ls<250)
    lb,n=nd.label(ring); 
    big=max(range(1,n+1),key=lambda j:(lb==j).sum())
    rm=lb==big; ringc=(xx[rm].mean(),yy[rm].mean(),xx[rm].min(),xx[rm].max())
    # lips: lip line dark strokes? use lip pink: R-G>45 & y 445-470 & L<200
    lip=(Rs-Gs>40)&(yy>445)&(yy<470)&(Ls>120)
    lb,n=nd.label(lip); big=max(range(1,n+1),key=lambda j:(lb==j).sum()); lm=lb==big
    lipc=(xx[lm].mean(),yy[lm].mean(),xx[lm].min(),xx[lm].max())
    print('  bites',[(round(b[0],1),round(b[1],1),b[2]) for b in bites])
    print('  glint (%.1f,%.1f)'%glint,' ring c=(%.1f,%.1f) x%d-%d'%ringc,' lip c=(%.1f,%.1f) x%d-%d'%lipc)
    # chin tip: lowest skin pixel of the face in x 820-880, y 480-520 above choker
    cs=skin[480:520,800:900]; 
    # choker: L<30 rows
    print('  oval mid mean rows 440-495: %.1f'%np.mean([r[3] for r in rows if 440<=r[0]<=495]))
    print('  oval mid mean rows 400-440: %.1f'%np.mean([r[3] for r in rows if 400<=r[0]<440]))
