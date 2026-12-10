import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, numpy as np
view=sys.argv[1]; xs=range(*map(int,sys.argv[2].split(','))); ystart=int(sys.argv[3]); yend=int(sys.argv[4])
a=C.load_canon(view).astype(float); L=a.mean(-1); R,G,B=a[...,0],a[...,1],a[...,2]
out=[]
for x in xs:
    # find the liner: first row from ystart with L<25, then the first row after it that is not liner-black
    col=L[ystart:yend,x]
    ys=np.where(col<25)[0]
    if not len(ys): out.append((x,None)); continue
    y=ys[0]
    while y<len(col) and (col[y]<25 or (col[y]<45 and abs(R[ystart+y,x]-B[ystart+y,x])<6)): y+=1
    if y>=len(col): out.append((x,None)); continue
    # subpixel: interpolate L between y-1 and y at level 35
    l0,l1=col[y-1],col[y]; t=(35-l0)/(l1-l0) if l1!=l0 else 0.5
    cls='S' if col[y]>120 else ('I' if B[ystart+y,x]>G[ystart+y,x]+10 else '?')
    out.append((x,round(ystart+y-1+np.clip(t,0,1),1),cls))
print(out)
