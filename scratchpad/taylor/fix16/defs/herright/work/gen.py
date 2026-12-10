"""Generate herright bare/clothed strokes JSON (the source of truth is this file's tables)."""
import sys, json, math, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
H='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/herright'
INK={'bare':[18,5,3],'clothed':[20,4,2]}

def prof(pts, curve, pk, pa=0.5, tin=18, tout=18, tip=0.15, sag=0.12, power=0.65, n=None):
    it=dict(points=pts, curve=curve)
    C,s=dl.curve_points(it); L=float(s[-1])
    n=n or max(41,int(L/1.5)+1)
    ss=np.linspace(0,L,n); u=ss/L
    span=np.maximum(pa,1-pa)
    body=pk*(1-sag*((u-pa)/span)**2)
    tin=min(tin,L*0.5); tout=min(tout,L*0.5)
    rise=tip+(pk-tip)*np.clip(ss/max(tin,1e-6),0,1)**power
    fall=tip+(pk-tip)*np.clip((L-ss)/max(tout,1e-6),0,1)**power
    w=np.minimum(np.minimum(body,rise),fall)
    return [round(float(v),3) for v in w], L

def line(name, pts, pk, curve='spline', imgs='both', clip='skin', widths=None, opacity=1.0, **kw):
    w,L=prof(pts,curve,pk,**kw)
    if widths is not None: w=widths
    return dict(type='line',name=name,curve=curve,points=pts,widths=w,clip=clip,opacity=opacity,_imgs=imgs,_len=round(L,1))

def shade(name, imgs='both', **kw):
    d=dict(type='shade',name=name,_imgs=imgs); d.update(kw); return d

NOHAND='{H}/clip/clip_skin_nohand_{kind}.png'
FOLDCLIP='{H}/clip/clip_fold_{kind}.png'
# Items marked HL mirror the her-left master strokes (fix16/defs/herleft/*_strokes.json, x_hr = 1663 - x_hl, same y,
# same widths / opacity / strength), checked on this image's pixels. The rest are census items her-left does not have.
ITEMS=[
 # --- torso: costal margin as one broken diagonal (upper segment = v07-v12 trace; lower segment = HL rib_margin) ---
 line('ribcage_edge_upper', [[986,690],[981,708],[974,728],[966,748],[957,764]], 1.3, pa=0.4, tin=17, tout=19, opacity=0.45),
 shade('ribcage_upper_underside', points=[[982,700],[977,716],[970,734],[962,752],[956,762]], curve='spline',
       widths=[0.8,4.0,5.0,4.0,0.8], strength=0.12, feather=3.0),
 dict(type='line', name='rib_margin_HL', curve='spline', _imgs='both', clip='skin', opacity=0.32,
      points=[[934.5,782.0],[928.6,794.5],[922.0,808.0],[914.8,821.4],[907.6,832.6],[900.6,840.6]],
      widths=[0.1,0.474,0.688,0.865,1.022,1.166,1.3,1.3,1.263,1.064,0.841,0.572,0.1]),
 shade('rib_margin_underside_HL', points=[[930.0,796.0],[921.4,811.0],[913.0,825.5],[905.0,836.5]], curve='spline',
       widths=[0.8,4.0,5.0,3.0,0.8], strength=0.12, feather=3.0),
 # --- hip / buttock (bare: pale-skin form, rule C) ---
 shade('hip_side_form', imgs='bare', polygon=[[880,1000],[925,1000],[930,1060],[928,1130],[935,1185],[905,1195],[895,1130],[885,1060]],
       strength=0.18, feather=11),
 shade('buttock_form', imgs='bare', polygon=[[692,1035],[680,1052],[670,1070],[664,1090],[659,1110],[654,1130],[650,1150],[649,1175],[650,1205],
                                            [688,1205],[686,1175],[688,1150],[692,1130],[697,1110],[702,1090],[706,1070],[706,1052],[700,1035]],
       strength=0.16, feather=13, clip=NOHAND),
 # --- gluteal fold: HL crease + HL thigh-top shadow below it + census under-curve (buttock underside) above it ---
 shade('buttock_under_curve', polygon=[[700,1294],[707,1293],[718,1290],[729,1286.5],[737,1284],[760,1279],[790,1272],
                                       [790,1258],[760,1265],[737,1270],[718,1275],[705,1279],[699,1284]],
       strength=0.25, feather=6, clip=NOHAND),
 dict(type='shade', name='glute_fold_shadow_core_HL', curve='spline', _imgs='both', clip=NOHAND,
      points=[[698.0,1300.6],[707.0,1300.0],[716.0,1298.6],[724.0,1296.4],[729.0,1294.6]],
      widths=[5.5,5.0,4.0,2.6,0.8], strength=0.42, feather=2.5),
 dict(type='shade', name='glute_fold_shadow_soft_HL', curve='spline', _imgs='both', clip=NOHAND,
      points=[[700.0,1305.0],[711.0,1303.5],[721.0,1300.5],[727.0,1297.5]],
      widths=[11.0,10.0,7.0,2.0], strength=0.13, feather=6),
 dict(type='line', name='glute_fold_crease_HL', curve='spline', _imgs='both', clip=FOLDCLIP, opacity=0.55,
      points=[[695.0,1297.4],[702.0,1297.1],[709.0,1296.4],[716.0,1295.3],[722.0,1293.9],[727.5,1292.4],[731.5,1291.4]],
      widths=[1.75,1.95,1.9,1.75,1.55,1.3,1.05,0.8,0.55,0.32,0.12]),
 # --- thigh ---
 dict(type='shade', name='thigh_back_groove_HL', curve='spline', _imgs='both', clip='skin',
      points=[[722.0,1322.0],[725.0,1360.0],[728.6,1400.0],[733.0,1440.0],[738.0,1480.0],[743.5,1520.0]],
      widths=[0.6,3.0,4.2,4.2,3.6,2.6,1.4,0.4], strength=0.2, feather=2.5),
 line('thigh_IT_groove_upper', [[812,1372],[810,1400],[808,1432]], 0.6, pa=0.55, tin=22, tout=18, opacity=0.4),
 line('thigh_IT_groove', [[807,1446],[804,1480],[802,1515],[801,1545],[801,1566]], 1.0, pa=0.6, tin=26, tout=16, opacity=0.52),
 line('vastus_above_knee', [[804,1574],[818,1592],[835,1605]], 0.9, pa=0.45, tin=14, tout=15, opacity=0.52),
 # --- knee (HL) ---
 dict(type='line', name='knee_back_crease_HL', curve='spline', _imgs='both', clip='skin', opacity=0.55,
      points=[[764.2,1621.0],[764.0,1636.0],[763.4,1650.0],[762.0,1663.0],[759.6,1675.0],[756.8,1685.0],[754.4,1692.5]],
      widths=[0.1,0.553,0.812,1.026,1.217,1.391,1.553,1.6,1.6,1.6,1.6,1.6,1.315,0.893,0.15]),
 dict(type='line', name='knee_back_tendon_tick_HL', curve='spline', _imgs='both', clip='skin', opacity=0.5,
      points=[[743.5,1683.0],[739.8,1687.6],[736.6,1692.0],[733.6,1697.0],[730.7,1702.4],[728.4,1708.0]],
      widths=[0.1,0.74,1.104,1.35,1.35,1.299,1.021,0.687,0.1]),
 dict(type='line', name='knee_patellar_back_HL', curve='spline', _imgs='both', clip='skin', opacity=0.52,
      points=[[832.0,1693.0],[833.0,1704.0],[834.4,1716.0],[836.4,1728.0],[839.6,1739.0],[843.6,1749.0]],
      widths=[0.1,0.587,0.864,1.095,1.299,1.45,1.45,1.45,1.299,1.095,0.864,0.587,0.1]),
 # --- lower leg ---
 line('calf_lateral_groove', [[777,1800],[775,1860],[773,1920],[769,1985]], 0.95, pa=0.45, tin=50, tout=50, sag=0.1, opacity=0.47),
 line('gastrocnemius_edge', [[698,1994],[715,1978],[732,1968]], 0.95, pa=0.4, tin=12, tout=16, opacity=0.45),
 dict(type='shade', name='achilles_hollow_HL', curve='spline', _imgs='both', clip='skin',
      points=[[735.0,2196.0],[733.5,2218.0],[732.0,2240.0],[730.0,2262.0],[728.0,2282.0]],
      widths=[1.0,5.0,7.0,7.0,5.5,3.0,0.8], strength=0.38, feather=3.5),
]

def build(kind):
    out=[]
    for it in ITEMS:
        if it['_imgs'] not in ('both',kind): continue
        d={k:v for k,v in it.items() if not k.startswith('_')}
        if d.get('clip','').startswith('{H}'):
            d['clip']=d['clip'].format(H=H,kind=kind)
        if d['type']=='line': d['color']=INK[kind]
        out.append(d)
    return {'view':f'herright_{kind}','items':out}

if __name__=='__main__':
    for kind in ['bare','clothed']:
        json.dump(build(kind),open(f'{H}/{kind}_strokes.json','w'),indent=1)
    for it in ITEMS:
        if it['type']=='line': print(it['name'], max(it['widths']), it.get('opacity'))
