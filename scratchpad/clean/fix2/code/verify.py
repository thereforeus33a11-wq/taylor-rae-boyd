import sys, json; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
R={}
f=rd(FIN.format('E2_MB')); fl=lum(f)
m1=rd(CL+'/master_1x/final_E2_MB_1x.png'); m2=rd(M2.format('E2_MB')); p1=rd(FX+'/prev_masters/final_E2_MB_1x.png')
fig=fl>-1
d=np.abs(m1-f).mean(-1); dp=np.abs(p1-f).mean(-1)
R['1x_vs_final']=dict(mean=round(float(d.mean()),2),p99=float(np.percentile(d,99)),prev_mean=round(float(dp.mean()),2),prev_p99=float(np.percentile(dp,99)))
R['bands']={k:dict(orig=bands(fl[y0:y1,x0:x1]),prev1x=bands(lum(p1)[y0:y1,x0:x1]),new1x=bands(lum(m1)[y0:y1,x0:x1])) for k,(x0,y0,x1,y1) in REG.items()}
R['edge_width_1x']={k:dict(orig=width(fl,1,b),prev=width(lum(p1),1,b),new=width(lum(m1),1,b)) for k,b in REG.items()}
R['edge_width_2x']={k:width(lum(m2),2,b) for k,b in REG.items()}
up=cv2.resize(fl,(3872,5806),interpolation=cv2.INTER_CUBIC); L2=lum(m2)
pm2=lum(rd(FX+'/prev_masters/final_E2_MB_2x.png'))
def area(img,box,T,s,sc):
    x0,y0,x1,y1=[v*sc for v in box]; return float(((img[y0:y1,x0:x1]-T)*s>0).sum())/sc/sc
for n,b,T,s in [('navel',(900,1055,990,1165),150,-1),('cuffL lower cone',(398,1220,426,1254),85,1),('cuffL upper cone',(322,1165,360,1198),85,1),('cuffL round stud',(364,1193,398,1226),85,1),('cuffL lower spike',(425,1232,452,1258),85,1)]:
    R['area_'+n]=dict(bicubic2x=area(up,b,T,s,2),prev2x=area(pm2,b,T,s,2),new2x=area(L2,b,T,s,2),orig1x=area(fl,b,T,s,1),new1x=area(lum(m1),b,T,s,1))
def bandw(img,row,x0,x1,T,sc):
    r=img[row*sc,x0*sc:x1*sc]; ins=r<T; # runs of dark
    runs=[];start=None
    for i,v in enumerate(ins):
        if v and start is None: start=i
        if not v and start is not None: runs.append((start,i)); start=None
    if start is not None: runs.append((start,len(ins)))
    return [round((b-a)/sc,1) for a,b in runs if b-a>2*sc]
for row in [1120,1130]:
    R[f'navel_row{row}']=dict(bicubic=bandw(up,row,905,990,150,2),prev2x=bandw(pm2,row,905,990,150,2),new2x=bandw(L2,row,905,990,150,2))
# buckle top bar dark area at 1x and 2x
bx=(905,1172,995,1202)
R['buckle_dark_area_1x']=dict(orig=area(fl,bx,40,-1,1),prev=area(lum(p1),bx,40,-1,1),new=area(lum(m1),bx,40,-1,1))
x0,y0,x1,y1=960,1180,990,1181
R['buckle_row1180_x960_990']=dict(orig=round(float(fl[1180,960:990].mean()),1),prev=round(float(lum(p1)[1180,960:990].mean()),1),new=round(float(lum(m1)[1180,960:990].mean()),1))
# variants differ only in the boxes
b1=cv2.imread(CL+'/master_1x/final_E2_MB_1x.png'); b2=cv2.imread(M2.format('E2_MB'))
for v in VARS[1:]:
    for sc,bb in [(1,b1),(2,b2)]:
        m=cv2.imread(CL+f'/master_{sc}x/final_{v}_{sc}x.png'); dd=np.abs(m.astype(int)-bb).max(-1)>0
        ys,xs=np.nonzero(dd); R[f'var_{v}_{sc}x']=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if dd.any() else None
print(json.dumps(R,indent=1,default=float))
json.dump(R,open(FX+'/verify_fix2.json','w'),indent=1,default=float)
