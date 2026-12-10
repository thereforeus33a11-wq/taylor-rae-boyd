export PYTHONDONTWRITEBYTECODE=1
FR=../../freckles
python3 make_views15.py >/dev/null && python3 $FR/freckles14.py maps --view herleft15.json --out maps >/dev/null 2>&1 && python3 $FR/freckles14.py maps --view herright15.json --out maps >/dev/null 2>&1 && python3 $FR/freckles14.py apply --view herleft15.json --no-erase --clothed ../clothed_clean_v14.png --bare ../bare_clean_v14.png --out-clothed t_clothed.png --out-bare t_bare.png --layer t_layer.npz --maps maps --stats t_stats.json --dots t_dots.json 2>&1 | grep acceptance
python3 -c "
import json; d=json.load(open('t_stats.json'))
for a in d['acceptance']:
  if (not a['ok']): print('FAIL', a['area'], a.get('check'), round(a.get('value'),3), a.get('limit'))
"
python3 -c "
import sys; sys.path.insert(0,'../../freckles')
import freckles14 as F, numpy as np, json
v=F.load_view('herleft15.json')
c0=F.load_rgb('../clothed_clean_v14.png'); b0=F.load_rgb('../bare_clean_v14.png')
c1=F.load_rgb('t_clothed.png'); b1=F.load_rgb('t_bare.png')
m=F.view_masks(c0,b0,v,F.no_dot_polys(v))
R=F.view_regions(v,b0.shape,m)
for side,(lo,hi) in {'behind':(936,2000),'front':(0,860)}.items():
  for reg,img0,img1 in [('butt:crescent',c0,c1),('butt:tan_near',b0,b1),('butt:mid',b0,b1)]:
    M=R[reg].copy(); M[:, :lo]=False; M[:, hi:]=False
    d1=F.detect_dots(img1,M,min_contrast=8,max_d=6); d0=F.detect_dots(img0,M,min_contrast=8,max_d=6)
    n=len(d1)-len(d0); a=M.sum()
    print(side,reg,a,n, round(n/a*2500,1) if a else None)
"
