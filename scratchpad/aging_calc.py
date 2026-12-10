def ss(a,b,P):
    if P<=a: return 0.0
    if P>=b: return 1.0
    x=(P-a)/(b-a); return 3*x*x-2*x**3
ages=[25,28,30,35,40]
rows={
 'midface (1.6 at 45)':(22,45,1.6,None),
 'chin (1.2 at 45)':(22,45,1.2,None),
 'lowerFace':(35,55,None,0.2),
 'forehead':(27,50,None,0.18),
 'crows':(28,50,None,0.15),
 'nasolabial':(26,50,None,0.14),
 'underEye':(25,50,None,0.18),
 'lowerLid':(35,60,None,0.03),
 'noseTip (1.5 at 70)':(30,70,1.5,None),
 'lip':(30,70,None,3.0),
 'texture':(22,60,None,0.18),
 'hairline':(22,29,6,None),
}
for k,(a,b,top,at40) in rows.items():
    if top is None: top=at40/ss(a,b,40)
    vals=[top*ss(a,b,p) for p in ages]
    slope=1.5*top/(b-a)
    print(f"{k:22s} top={top:.4g} ", ' / '.join(f"{v:.3g}" for v in vals), f" maxslope/yr={slope:.4g} perday={slope/365.2425:.3g} per30={slope*30/365.2425:.3g}")
mid=[1.6*ss(22,45,p) for p in ages]; print('jaw 0.06*mid/mid40', [round(0.06*m/mid[-1],3) for m in mid], 'k=',0.06/mid[-1])
print('ear perday', 0.22/365.2425, 'px1x', 0.22/365.2425*1.6)
