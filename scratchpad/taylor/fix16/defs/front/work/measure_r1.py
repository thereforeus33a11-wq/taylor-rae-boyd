import sys, json, numpy as np
sys.path.insert(0,'.')
from prof import *
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
out=sys.argv[1] if len(sys.argv)>1 else 'r1/out'
what=sys.argv[2].split(',') if len(sys.argv)>2 else ['V','rib','collar','cleft']
st=json.load(open('../bare_strokes.json'))['items']
P={it['name']:it['points'] for it in st if 'points' in it}
b=np.array(Image.open(f'{T}/fix14/front/bare_v14.png').convert('RGB'))
c=np.array(Image.open(f'{out}/front_bare_defs_composite.png').convert('RGB'))
Db,Lb=darkmap(b); Dc,Lc=darkmap(c)
if 'V' in what:
    ys=[880,900,915,925,940,960,980,990,995,1000,1005,1020,1030,1045,1060,1080,1090,1100,1110,1120,1130,1140,1150,1156,1160,1163]
    for s in 'L':
        full=P[f'oblique_{s}']+P[f'hipV_{s}_end']
        PP=[p for p in json.load(open('../bare_strokes.json'))['items'] if p['name']==f'hipV_{s}_dark'][0]['points']
        allp=sorted(P[f'oblique_{s}']+PP+P[f'hipV_{s}']+P[f'hipV_{s}_end'],key=lambda p:p[1])
        show(f'v14 V{s}',profile(b,allp,ys,D=Db,L=Lb)); show(f'r1 V{s}',profile(c,allp,ys,D=Dc,L=Lc))
if 'rib' in what:
    for s in 'LR':
        ys=list(range(684,727,3))
        show(f'v14 rib{s}',profile(b,P[f'rib_{s}'],ys,D=Db,L=Lb)); show(f'r1 rib{s}',profile(c,P[f'rib_{s}'],ys,D=Dc,L=Lc))
if 'collar' in what:
    show('v14 colL',profile(b,P['collar_outer_L'],xs=list(range(612,672,4)),D=Db,L=Lb)); show('r1 colL',profile(c,P['collar_outer_L']+[[664,456],[672,457.5]],xs=list(range(612,676,4)),D=Dc,L=Lc))
    pr=[[920,458.5]]+P['collar_outer_R']
    show('v14 colR',profile(b,pr,xs=list(range(920,990,4)),D=Db,L=Lb)); show('r1 colR',profile(c,pr,xs=list(range(920,990,4)),D=Dc,L=Lc))
if 'cleft' in what:
    ys=list(range(1136,1176,3))
    show('v14 cleft',profile(b,P['vulva_cleft'],ys,D=Db,L=Lb)); show('r1 cleft',profile(c,P['vulva_cleft'],ys,D=Dc,L=Lc))
