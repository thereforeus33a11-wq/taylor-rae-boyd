export PYTHONDONTWRITEBYTECODE=1
FR=../../freckles
H=../../herright
python3 $FR/freckles14.py apply --view herright15.json --no-erase --clothed $H/clothed_clean_v14.png --bare $H/bare_clean_v14.png --out-clothed $H/frk_t_clothed.png --out-bare $H/frk_t_bare.png --layer $H/frk_t_layer.npz --maps maps --stats $H/frk_t_stats.json --dots $H/frk_t_dots.json 2>&1 | grep acceptance
python3 -c "
import json; d=json.load(open('$H/frk_t_stats.json'))
for a in d['acceptance']:
  if (not a['ok']): print('FAIL', a['area'], a.get('check'), round(a.get('value'),3), a.get('limit'))
"
python3 -c "
import sys; sys.path.insert(0,'../../freckles')
import freckles14 as F, numpy as np, json
H='$H/'
v=F.load_view('herright15.json')
c0=F.load_rgb(H+'clothed_clean_v14.png'); b0=F.load_rgb(H+'bare_clean_v14.png')
c1=F.load_rgb(H+'frk_t_clothed.png'); b1=F.load_rgb(H+'frk_t_bare.png')
m=F.view_masks(c0,b0,v,F.no_dot_polys(v))
R=F.view_regions(v,b0.shape,m)
for side,(lo,hi) in {'behind':(0,728),'front':(803,2000)}.items():
  for reg,img0,img1 in [('butt:crescent',c0,c1),('butt:tan_near',b0,b1),('butt:mid',b0,b1)]:
    M=R[reg].copy(); M[:, :lo]=False; M[:, hi:]=False
    d1=F.detect_dots(img1,M,min_contrast=8,max_d=6); d0=F.detect_dots(img0,M,min_contrast=8,max_d=6)
    n=len(d1)-len(d0); a=M.sum()
    print(side,reg,a,n, round(n/a*2500,1) if a else None)
"
