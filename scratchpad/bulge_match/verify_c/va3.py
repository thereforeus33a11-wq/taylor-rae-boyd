import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def A(p,m=False):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float); return a[:,::-1].copy() if m else a
lum=lambda a:a@np.array([0.299,0.587,0.114])
ims={'hl':A(R+'fly_closed/final/clothed_hisleft.png'),'hrn':A(R+'bulge_match/final/clothed_hisright.png',True),'hro':A(R+'fly_closed/final/clothed_hisright.png',True)}
shift={'hl':2,'hrn':0,'hro':0}
def edges(a,y,xc):
    l=ndi.gaussian_filter1d(lum(a[y]),0.6)
    # walk from centre to find outline (luma<110) both sides; subpixel 50% crossing between skin (local) and outline min
    def walk(step):
        x=xc
        while 600<x<1100 and l[x]>=110: x+=step
        # outline min nearby
        seg=range(x, x+6*step, step); xm=min(seg,key=lambda q:l[q])
        inside=l[x-4*step]; t=0.5*(inside+l[xm])
        # crossing between x-4*step and xm
        q=x-4*step
        while q!=xm:
            if (l[q]-t)*(l[q+step]-t)<=0 and l[q]!=l[q+step]:
                return q+step*(l[q]-t)/(l[q]-l[q+step])
            q+=step
        return float(x)
    return walk(-1), walk(+1)
res={}
for nm,a in ims.items():
    fr={};bk={}
    # centre seed per row: use previous centre
    xc=910 if nm!='hl' else 908
    for y in range(830,1235):
        f,b=edges(a,y,int(xc)); fr[y]=f; bk[y]=b; xc=(f+b)/2
    res[nm]=(fr,bk)
rows=range(830,1230)
print('row  hl+2 front/back   hrn front/back   diff')
for y in range(830,1230,10):
    f0,b0=res['hl'][0][y]+2,res['hl'][1][y]+2; f1,b1=res['hrn'][0][y],res['hrn'][1][y]
    print(y, round(f0,1),round(b0,1),'|',round(f1,1),round(b1,1),'|',round(f1-f0,1),round(b1-b0,1))
d_f=np.array([res['hrn'][0][y]-res['hl'][0][y]-2 for y in range(900,1215)]); d_b=np.array([res['hrn'][1][y]-res['hl'][1][y]-2 for y in range(900,1215)])
print('rows 900-1214 max|front diff| %.2f  max|back diff| %.2f'%(np.abs(d_f).max(),np.abs(d_b).max()))
# junction steps 815-910 on hrn
for nm in ('hrn','hro'):
    fr,bk=res[nm]
    sf=np.abs(np.diff([fr[y] for y in range(830,911)])); sb=np.abs(np.diff([bk[y] for y in range(830,911)]))
    print(nm,'rows 830-910 max row step front %.2f (row %d) back %.2f (row %d)'%(sf.max(),830+sf.argmax(),sb.max(),830+sb.argmax()))
# forearm centre line fit elbow(956) -> cuff-10 (1216)
for nm in ('hl','hrn'):
    fr,bk=res[nm]; yy=np.arange(956,1216); cl=np.array([(fr[y]+bk[y])/2 for y in yy]); p=np.polyfit(yy,cl,1)
    # elbow back point: max back dev from chord rows 900-1040
    y2=np.arange(900,1041); xb=np.array([bk[y] for y in y2]); chd=np.interp(y2,[900,1040],[xb[0],xb[-1]]); i=int(np.argmax(xb-chd))
    print(nm,'forearm angle %.2f deg; elbow back point (%.1f,%d); elbow centre at 956: %.1f; width at 956: %.1f'%(np.degrees(np.arctan(p[0])),xb[i]+shift[nm],y2[i],(fr[956]+bk[956])/2+shift[nm],bk[956]-fr[956]))
json.dump({nm:{'front':{y:v for y,v in res[nm][0].items()},'back':{y:v for y,v in res[nm][1].items()}} for nm in res},open('arm_edges.json','w'))
