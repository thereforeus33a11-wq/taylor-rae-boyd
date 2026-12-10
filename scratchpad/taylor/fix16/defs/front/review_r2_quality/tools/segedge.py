"""segedge.py KIND [seglen]: per-segment cross-section metrics (deflib.measure_profiles, the gate's own code)
along every line stroke in KIND_strokes.json, on the composite and on v14; plus v14 reference lines."""
import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
F=T+'/fix16/defs/front'
k=sys.argv[1]; SEG=float(sys.argv[2]) if len(sys.argv)>2 else 12
comp=np.array(Image.open(f'{F}/{k}_v16defs.png').convert('RGB')).astype(float)
base=np.array(Image.open(f'{T}/fix14/front/{k}_v14.png').convert('RGB')).astype(float)
d=json.load(open(f'{F}/{k}_strokes.json')); items=d['items'] if isinstance(d,dict) else d
def resample(pts,step=1.0):
    pts=np.asarray(pts,float); seg=np.diff(pts,axis=0); sl=np.hypot(*seg.T); m=sl>1e-6; pts=np.r_[pts[:1],pts[1:][m]]
    seg=np.diff(pts,axis=0); sl=np.hypot(*seg.T); cum=np.r_[0,np.cumsum(sl)]
    s=np.arange(0,cum[-1],step); out=[];nor=[]
    for si in s:
        i=min(np.searchsorted(cum,si,side='right')-1,len(seg)-1); t=(si-cum[i])/sl[i]
        p=pts[i]+t*seg[i]; dd=seg[i]/sl[i]; out.append(p); nor.append([-dd[1],dd[0]])
    return s,np.array(out),np.array(nor)
def meas(img,P,N):
    L=dl.luma(img)
    Pr,_=dl.refine_centres(L,P.copy(),N)
    m=dl.measure_profiles(img,Pr,N,L=L)
    return m
def report(name,pts,img_list):
    s,P,N=resample(pts)
    ms=[meas(im,P,N) for im in img_list]
    nseg=int(np.ceil(s[-1]/SEG)) if len(s) else 0
    print(f'--- {name} len {s[-1] if len(s) else 0:.0f}px')
    for j in range(nseg):
        sel=(s>=j*SEG)&(s<(j+1)*SEG)
        row=f'  s{j*SEG:5.0f} ({P[sel][0][0]:6.1f},{P[sel][0][1]:6.1f})'
        for lab,m in zip(['v16','v14'][:len(ms)],ms):
            ok=m['ok']&sel
            if ok.sum()==0: row+=f' | {lab} n0'; continue
            ew=np.concatenate([m['ewl'][ok],m['ewr'][ok]])
            dep=np.minimum(m['bgl'][ok],m['bgr'][ok])-m['Lc'][ok]
            core=np.median(m['core_rgb'][ok],0).astype(int)
            row+=f' | {lab} n{ok.sum():2d} ew {np.median(ew):.2f} fw {np.nanmedian(m["fwhm"][ok]):.2f} dep {np.median(dep):5.1f} core {tuple(core)}'
        print(row)
    for lab,m in zip(['v16','v14'][:len(ms)],ms):
        ok=m['ok']
        if ok.sum():
            ew=np.concatenate([m['ewl'][ok],m['ewr'][ok]])
            print(f'  ALL {lab}: n{ok.sum()} ew med {np.median(ew):.2f} p75 {np.percentile(ew,75):.2f} fw med {np.nanmedian(m["fwhm"][ok]):.2f}')
only=sys.argv[3].split(',') if len(sys.argv)>3 else None
for it in items:
    if it.get('type')!='line': continue
    if only and it['name'] not in only: continue
    report(it['name'],it['points'],[comp,base])
if not only:
  refs={'v14 collar inner L':[(700,462),(742,475),(783,489)],'v14 collar inner R':[(817,489),(858,475),(899,462)],
      'v14 knee L stroke':[(631,1601),(638,1645),(644,1690)],'v14 thigh line':[(717,1276),(730,1334),(742,1392)],
      'v14 elbow crease L':[(563,768),(568,791),(574,814)],'v14 elbow crease R':[(1037,768),(1031,791),(1025,814)],
      'v14 outer knee R':[(943,1643),(950,1675),(957,1707)]}
  for n,p in refs.items(): report(n,p,[base])
