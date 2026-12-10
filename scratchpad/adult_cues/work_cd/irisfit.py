import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, numpy as np
def fit(view, box, rows):
    a=C.load_canon(view).astype(float); L=a.mean(-1)
    x0,y0,x1,y1=box; pts=[]
    for y in range(rows[0],rows[1]):
        row=L[y,x0:x1]
        scl=row>150
        # transitions sclera->dark and dark->sclera (subpixel at L=120)
        for i in range(len(row)-1):
            if (row[i]-120)*(row[i+1]-120)<0:
                t=(row[i]-120)/(row[i]-row[i+1]); pts.append((x0+i+t, y, 1 if row[i]>row[i+1] else -1))
    return pts
def circ(P):
    P=np.array(P); x,y=P[:,0],P[:,1]
    A=np.c_[2*x,2*y,np.ones(len(x))]; b=x*x+y*y
    c,_,_,_=np.linalg.lstsq(A,b,rcond=None); r=np.sqrt(c[2]+c[0]**2+c[1]**2); return c[0],c[1],r
view=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); rows=tuple(map(int,sys.argv[3].split(',')))
xl,xr=map(float,sys.argv[4].split(','))
pts=fit(view,box,rows)
# keep sclera->iris transitions near expected iris edges
left=[p for p in pts if p[2]==1 and abs(p[0]-xl)<8]; right=[p for p in pts if p[2]==-1 and abs(p[0]-xr)<8]
for p in left: print('L',round(p[0],1),p[1])
for p in right: print('R',round(p[0],1),p[1])
cx,cy,r=circ([(p[0],p[1]) for p in left+right]); print('circle',round(cx,1),round(cy,1),round(r,1))
