"""herright round-1 strokes (source of truth). Writes herright/{bare,clothed}_strokes.json.
Every item goes in BOTH images (DECISIONS O1, C: same line, same place, wherever the skin shows); the clip masks
clip/r1_*_{kind}.png give identical clip values on pixels the two v14 bases share (r1/mkclip_r1.py).
Thin definition lines are drawn at opacity <=1 in v14 herright's own secondary-line brown (the serratus core
(138,76,52), measured with r1/v14refs.py) at 1.5-1.8 px, so they are smooth (no sub-pixel beading) and warm like
v14's serratus / oblique / elbow. Dark folds (gluteal crease, knee crease, tendon tick, patellar accent) keep the
view's dark ink, as her-left (items marked HL = her-left master mirrored, x_hr = 1663 - x_hl, same y)."""
import sys, json, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
H='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herright'
INK={'bare':[18,5,3],'clothed':[18,5,3]}  # one dark ink for both, so shared skin renders identically (v14 bare core; clothed core (20,4,2) is dE 0.2 away)
BROWN=[138,76,52]      # v14 herright serratus core (also the gate G reference 'herright' in tools/ink_refs_extra.json)
BROWN_DARK=[97,44,25]   # v14 herright malleolus core: the knee lines (v12's crisp knee crease core was (90,37,22))
BROWN_PALE=[124,71,54] # v14 herright oblique median core, for the collarbone on pale skin
SHADE=[204,178,162]  # explicit multiply colour for every shade (style.json herright_bare shade_tan); clothed's default is (204,177,162)
SKIN='{H}/clip/r1_skin_{kind}.png'; NOHAND='{H}/clip/r1_nohand_{kind}.png'; FOLD='{H}/clip/r1_fold_{kind}.png'

def prof(pts, curve, pk, pa=0.5, tin=18, tout=18, tip=0.15, sag=0.12, power=0.65):
    C,s=dl.curve_points(dict(points=pts, curve=curve)); L=float(s[-1])
    n=max(41,int(L/1.5)+1); ss=np.linspace(0,L,n); u=ss/L
    span=max(pa,1-pa); body=pk*(1-sag*((u-pa)/span)**2)
    tin=min(tin,L*0.5); tout=min(tout,L*0.5)
    rise=tip+(pk-tip)*np.clip(ss/max(tin,1e-6),0,1)**power
    fall=tip+(pk-tip)*np.clip((L-ss)/max(tout,1e-6),0,1)**power
    return [round(float(v),3) for v in np.minimum(np.minimum(body,rise),fall)], L

def line(name, pts, pk, color=None, opacity=1.0, curve='spline', clip=SKIN, **kw):
    w,L=prof(pts,curve,pk,**kw)
    return dict(type='line',name=name,curve=curve,points=pts,widths=w,clip=clip,opacity=opacity,
                **({'color':color} if color else {}),_len=round(L,1))

def offset(pts, d, side=+1):
    """offset a spline's points by d px along the normal whose y (or, for near-horizontal, x) is positive*side"""
    P=np.asarray(pts,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    N=np.c_[-T[:,1],T[:,0]]
    return [[round(float(x),1),round(float(y),1)] for x,y in P+side*d*N]

COSTAL=[[983,697],[975,722],[965,750],[950,778],[932,806],[915,826],[901,839]]
IT=[[811,1378],[808,1420],[806.5,1465],[807,1510],[810.5,1552]]  # ~44% -> 42% -> 43% of thigh depth from the back: trends forward toward the knee side
CALF=[[776,1790],[779,1818],[779.5,1850],[776,1893]]
ITEMS=[
 # --- torso ---
 line('costal_margin', COSTAL, 1.7, BROWN, 1.0, pa=0.4, tin=18, tout=20, sag=0.1),
 dict(type='shade', name='costal_underside', curve='spline', points=offset(COSTAL,4.5,-1),
      widths=[0.8,4.5,6,6,6,4.5,0.8], strength=0.12, feather=5, clip=NOHAND),
 line('collarbone', [[852,510],[866,514.5],[880,518],[893,520]], 1.25, BROWN_PALE, 0.8, pa=0.4, tin=13, tout=13, sag=0.1),
 # --- hip / buttock form (rule C: covered skin keeps its form; now in clothed too where that skin shows) ---
 dict(type='shade', name='hip_side_form', polygon=[[880,1000],[925,1000],[930,1060],[928,1130],[935,1185],[905,1195],[895,1130],[885,1060]],
      strength=0.18, feather=11, clip=NOHAND),
 dict(type='shade', name='buttock_form', polygon=[[692,1035],[680,1052],[670,1070],[664,1090],[659,1110],[654,1130],[650,1150],[649,1175],[650,1205],
      [688,1205],[686,1175],[688,1150],[692,1130],[697,1110],[702,1090],[706,1070],[706,1052],[700,1035]], strength=0.16, feather=13, clip=NOHAND),
 # --- gluteal fold (HL crease + HL thigh-top shadows) + census under-curve ---
 dict(type='shade', name='buttock_under_curve', polygon=[[700,1294],[707,1293],[718,1290],[729,1286.5],[737,1284],[760,1279],[790,1272],
      [790,1258],[760,1265],[737,1270],[718,1275],[705,1279],[699,1284]], strength=0.25, feather=6, clip=NOHAND),
 dict(type='shade', name='glute_fold_shadow_core_HL', curve='spline', clip=NOHAND,
      points=[[698.0,1300.6],[707.0,1300.0],[716.0,1298.6],[724.0,1296.4],[729.0,1294.6]], widths=[5.5,5.0,4.0,2.6,0.8], strength=0.42, feather=2.5),
 dict(type='shade', name='glute_fold_shadow_soft_HL', curve='spline', clip=NOHAND,
      points=[[700.0,1305.0],[711.0,1303.5],[721.0,1300.5],[727.0,1297.5]], widths=[11.0,10.0,7.0,2.0], strength=0.13, feather=6),
 dict(type='line', name='glute_fold_crease_HL', curve='spline', clip=FOLD, opacity=1.0, color=BROWN_DARK,
      points=[[695.0,1297.4],[702.0,1297.1],[709.0,1296.4],[716.0,1295.3],[722.0,1293.9],[727.5,1292.4],[731.5,1291.4]],
      widths=[1.75,1.95,1.9,1.75,1.55,1.3,1.05,0.8,0.55,0.32,0.12]),
 # --- thigh ---
 dict(type='shade', name='thigh_back_groove_HL', curve='spline', clip=SKIN,
      points=[[722.0,1322.0],[725.0,1360.0],[728.6,1400.0],[733.0,1440.0],[738.0,1480.0],[743.5,1520.0]],
      widths=[0.6,3.0,4.2,4.2,3.6,2.6,1.4,0.4], strength=0.2, feather=2.5),
 dict(type='shade', name='thigh_IT_backshade', curve='spline', points=[[x-6,y] for x,y in IT],
      widths=[0.5,5,8,10,10,8,0.5], strength=0.15, feather=8, clip=SKIN),
 line('thigh_IT_groove', IT, 1.7, BROWN, 0.8, pa=0.68, tin=60, tout=18, sag=0.1),
 line('vastus_above_knee', [[817,1580],[827,1593],[840,1605]], 1.45, BROWN, 0.8, pa=0.45, tin=13, tout=14, sag=0.1),
 # --- knee (HL; the crease now ends at y 1685.5, above the base of v14's faint tick) ---
 line('knee_back_crease_HL', [[764.2,1621.0],[764.0,1636.0],[763.4,1650.0],[762.0,1663.0],[759.6,1675.0],[757.3,1685.5]], 1.6, BROWN_DARK, 0.86,
      pa=0.62, tin=16, tout=12, sag=0.0, tip=0.1),
 dict(type='line', name='knee_back_tendon_tick_HL', curve='spline', clip=SKIN, opacity=0.75, color=BROWN_DARK,
      points=[[743.5,1683.0],[739.8,1687.6],[736.6,1692.0],[733.6,1697.0],[730.7,1702.4],[728.4,1708.0]],
      widths=[0.1,0.74,1.104,1.35,1.35,1.299,1.021,0.687,0.1]),
 dict(type='line', name='knee_patellar_back_HL', curve='spline', clip=SKIN, opacity=0.87, color=BROWN_DARK,
      points=[[832.0,1693.0],[833.0,1704.0],[834.4,1716.0],[836.4,1728.0],[839.6,1739.0],[843.6,1749.0]],
      widths=[0.1,0.587,0.864,1.095,1.299,1.45,1.45,1.45,1.299,1.095,0.864,0.587,0.1]),
 # --- lower leg ---
 dict(type='shade', name='calf_groove_backshade', curve='spline', points=[[x-6,y] for x,y in CALF],
      widths=[0.5,7,9,8,5,0.5], strength=0.12, feather=10, clip=SKIN),
 line('calf_lateral_groove', CALF, 1.6, BROWN, 0.72, pa=0.33, tin=22, tout=45, sag=0.12),
 line('gastrocnemius_edge', [[708,1987],[720,1976.5],[733,1968]], 1.45, BROWN, 0.8, pa=0.4, tin=12, tout=14, sag=0.1),
]

def build(kind):
    out=[]
    for it in ITEMS:
        d={k:v for k,v in it.items() if not k.startswith('_')}
        d['clip']=d.get('clip',SKIN).format(H=H,kind=kind)
        if d['type']=='shade': d.setdefault('color',SHADE)
        if d['type']=='line':
            if d.get('color') in (None,'INK'): d['color']=INK[kind]
            d.setdefault('blend','ink')
        out.append(d)
    return {'view':f'herright_{kind}','note':'round 1; generated by r1/gen.py','items':out}

if __name__=='__main__':
    for kind in ['bare','clothed']:
        json.dump(build(kind),open(f'{H}/{kind}_strokes.json','w'),indent=1)
    for it in ITEMS:
        if it['type']=='line': print(f"{it['name']:28s} len {it.get('_len','')!s:6s} peak {max(it['widths']):.2f} op {it.get('opacity')} col {it.get('color')}")
